#!/usr/bin/env python3
"""Fetch YouTube transcripts for every video named in SOURCES.md and the research notes.

Usage:
    python tools/fetch_transcripts.py [FILE_OR_URL ...] [--force] [--jobs N] [--playlist-cap N]
                                      [--cookies PATH_OUTSIDE_THE_REPO] [--proxy URL]
    python tools/fetch_transcripts.py --selftest

Default inputs: SOURCES.md, then research/*.md (each only when present).
Output: transcripts/<video-id>.md, transcripts/index.md, transcripts/failures.md.
Transcripts are copyrighted: transcripts/ is gitignored and must never be committed.
Needs: tools/requirements.txt (youtube-transcript-api and yt-dlp, in the repo .venv).
"""
import argparse
import copy
import datetime as dt
import html
import json
import os
import random
import re
import subprocess
import sys
import threading
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from http.cookiejar import MozillaCookieJar
from pathlib import Path

try:
    from requests import Session
except ImportError:  # no venv: --help and the pure selftests still work
    Session = object

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "transcripts"

VIDEO_RE = re.compile(
    r"(?:youtube\.com/(?:watch\?(?:[^\s)>\]\"']*?[&;])?v=|shorts/|embed/|live/)|youtu\.be/)"
    r"([A-Za-z0-9_-]{11})(?![A-Za-z0-9_-])"
)
PLAYLIST_RE = re.compile(
    r"youtube\.com/playlist\?(?:[^\s)>\]\"']*?[&;])?list=([A-Za-z0-9_-]+)"
)
STAMP_EVERY = 60  # seconds between [mm:ss] markers
BLOCK_LIMIT = 5  # consecutive block errors before we stop
MAX_ATTEMPTS = 3  # per video, with exponential backoff on blocks
HTTP_TIMEOUT = (10, 30)  # connect, read seconds: a stalled connection must not hang a worker for good
# Set from --cookies / --proxy. The cookies file is read once: "text" for yt-dlp (each call gets its own temp copy,
# because yt-dlp rewrites the file it is given), "jar" for the requests sessions.
NET = {"text": None, "jar": None, "proxy": None}


def extract(text):
    """Return (video_ids, playlist_ids) in order of first appearance, deduplicated."""
    vids, pls = [], []
    for m in VIDEO_RE.finditer(text):
        if m.group(1) not in vids:
            vids.append(m.group(1))
    for m in PLAYLIST_RE.finditer(text):
        if m.group(1) not in pls:
            pls.append(m.group(1))
    return vids, pls


def fmt_ts(sec):
    sec = int(sec)
    return f"{sec // 60:02d}:{sec % 60:02d}"


def fmt_dur(sec):
    if not sec:
        return "unknown"
    sec = int(sec)
    h, rem = divmod(sec, 3600)
    return f"{h}:{rem // 60:02d}:{rem % 60:02d}" if h else f"{rem // 60}:{rem % 60:02d}"


def format_body(snippets):
    """Paragraphs with a [mm:ss] stamp roughly every STAMP_EVERY seconds."""
    paras, cur, next_stamp = [], [], 0
    for s in snippets:
        text = " ".join(html.unescape(s.text).split())
        if not text:
            continue
        if s.start >= next_stamp and cur:
            paras.append(" ".join(cur))
            cur = []
        if not cur:
            cur.append(f"[{fmt_ts(s.start)}]")
            next_stamp = s.start + STAMP_EVERY
        cur.append(text)
    if cur:
        paras.append(" ".join(cur))
    return "\n\n".join(paras)


class TimeoutSession(Session):
    """A requests.Session whose every request has a timeout (the transcript library sets none)."""

    def request(self, method, url, **kwargs):
        kwargs.setdefault("timeout", HTTP_TIMEOUT)
        return super().request(method, url, **kwargs)


def inside_repo(path):
    """True when the path is in this repository: a cookies file there would be one `git add -A` from being published."""
    try:
        Path(path).resolve().relative_to(ROOT)
        return True
    except ValueError:
        return False


def load_cookies(path):
    """Read a Netscape cookies.txt once; returns (text, jar). Raises on a file that does not load."""
    text = Path(path).read_text(encoding="utf-8")
    jar = MozillaCookieJar(str(path))
    jar.load(ignore_discard=True, ignore_expires=True)
    return text, jar


def ytdlp_net_args(tmpdir=None):
    """yt-dlp network flags. With cookies, `tmpdir` receives a private copy: yt-dlp dumps its cookie jar back into the file."""
    args = ["--socket-timeout", str(HTTP_TIMEOUT[1])]
    if NET["text"] is not None:
        copy_path = Path(tmpdir) / "cookies.txt"
        copy_path.write_text(NET["text"], encoding="utf-8")
        args += ["--cookies", str(copy_path)]
    if NET["proxy"]:
        args += ["--proxy", NET["proxy"]]
    return args


def make_api():
    """A YouTubeTranscriptApi with a timeout, the --cookies jar and the --proxy URL, when given.

    One instance per fetch: the library's requests.Session is not thread-safe.
    """
    from youtube_transcript_api import YouTubeTranscriptApi
    from youtube_transcript_api.proxies import GenericProxyConfig

    session = TimeoutSession()
    if NET["jar"] is not None:
        for cookie in NET["jar"]:
            session.cookies.set_cookie(copy.copy(cookie))
    proxy = GenericProxyConfig(http_url=NET["proxy"], https_url=NET["proxy"]) if NET["proxy"] else None
    return YouTubeTranscriptApi(proxy_config=proxy, http_client=session)


def write_atomic(path, text):
    """Write <name>.tmp, then rename: an interrupted run never leaves a half file that a rerun would skip."""
    tmp = path.with_name(path.name + ".tmp")
    try:
        tmp.write_text(text, encoding="utf-8")
        os.replace(tmp, path)
    finally:
        if tmp.exists():
            tmp.unlink()


def run_ytdlp(args, timeout=120):
    with tempfile.TemporaryDirectory() as tmp:  # holds this call's private cookies copy, deleted on exit
        r = subprocess.run(
            [sys.executable, "-m", "yt_dlp", *ytdlp_net_args(tmp), *args],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout,
        )
    return r.stdout if r.returncode == 0 else None


def metadata(vid):
    try:
        out = run_ytdlp(["--dump-json", "--skip-download", "--no-warnings", "--no-playlist",
                         f"https://www.youtube.com/watch?v={vid}"])
        return json.loads(out) if out else {}
    except Exception:
        return {}


def expand_playlist(pid, cap):
    try:
        out = run_ytdlp(["--flat-playlist", "--dump-json", "--no-warnings", "--playlist-end", str(cap),
                         f"https://www.youtube.com/playlist?list={pid}"], timeout=180)
    except Exception:
        out = None
    ids = []
    for line in (out or "").splitlines():
        try:
            i = json.loads(line).get("id", "")
        except ValueError:
            continue
        if re.fullmatch(r"[A-Za-z0-9_-]{11}", i):
            ids.append(i)
    return ids[:cap]


def pick_transcript(api, vid):
    """Manual EN, auto EN, any translated to EN, then the original language."""
    tl = api.list(vid)
    en = ["en", "en-US", "en-GB"]
    try:
        return tl.find_manually_created_transcript(en), "manual en"
    except Exception:
        pass
    try:
        return tl.find_generated_transcript(en), "auto en"
    except Exception:
        pass
    all_t = list(tl)
    if not all_t:
        raise LookupError("no transcripts listed")
    manual = [t for t in all_t if not t.is_generated] or all_t
    for t in manual + [t for t in all_t if t not in manual]:
        if t.is_translatable and any(l.language_code == "en" for l in t.translation_languages):
            return t.translate("en"), f"{'auto' if t.is_generated else 'manual'} {t.language_code} translated to en"
    t = manual[0]
    return t, f"{'auto' if t.is_generated else 'manual'} {t.language_code} (original, no en translation)"


def is_block(exc):
    n = type(exc).__name__
    return n in ("RequestBlocked", "IpBlocked", "YouTubeRequestFailed", "PoTokenRequired") or "429" in str(exc)


class State:
    def __init__(self):
        self.lock = threading.Lock()
        self.blocks = 0
        self.stop = threading.Event()
        self.fetched, self.skipped, self.failed = [], [], {}


def one_line(value):
    return " ".join(str(value).split())


def fetch_one(vid, source, state, force):
    """Fetch one video. Any error (bad cookies, a locked file, ...) is recorded as that video's failure, never raised."""
    try:
        _fetch_one(vid, source, state, force)
    except Exception as e:  # noqa: BLE001 - one video must not end the run
        with state.lock:
            state.failed[vid] = f"{type(e).__name__}: {one_line(e)[:160]}"


def _fetch_one(vid, source, state, force):
    path = OUT / f"{vid}.md"
    if path.exists() and not force:
        state.skipped.append(vid)
        return
    if state.stop.is_set():
        return
    time.sleep(random.uniform(1, 2))
    api = make_api()
    err = None
    for attempt in range(MAX_ATTEMPTS):
        if state.stop.is_set():
            return
        try:
            tr, how = pick_transcript(api, vid)
            fetched = tr.fetch()
            body = format_body(fetched.snippets)
            if not body:
                raise LookupError("empty transcript")
            err = None
            break
        except Exception as e:  # noqa: BLE001 - classify below
            err = e
            if is_block(e) and attempt < MAX_ATTEMPTS - 1:
                time.sleep(5 * 2 ** attempt + random.uniform(0, 2))
                continue
            break
    if err is not None:
        reason = f"{type(err).__name__}: {one_line(err)[:160]}"
        with state.lock:
            state.failed[vid] = reason
            if is_block(err):
                state.blocks += 1
                if state.blocks >= BLOCK_LIMIT:
                    state.stop.set()
            else:
                state.blocks = 0
        return
    with state.lock:
        state.blocks = 0
    md = metadata(vid)
    d = md.get("upload_date", "")
    date = f"{d[:4]}-{d[4:6]}-{d[6:]}" if len(d) == 8 else "unknown"
    head = [
        "---",
        f"id: {vid}",
        f"title: {one_line(md.get('title') or 'unknown')}",
        f"channel: {one_line(md.get('channel') or md.get('uploader') or 'unknown')}",
        f"duration: {fmt_dur(md.get('duration'))}",
        f"upload_date: {date}",
        f"url: https://www.youtube.com/watch?v={vid}",
        f"language: {fetched.language_code}",
        f"kind: {how}",
        f"fetched: {dt.date.today().isoformat()}",
        f"source: {source}",
        f"chars: {len(body)}",
        "---",
        "",
    ]
    write_atomic(path, "\n".join(head) + body + "\n")
    state.fetched.append(vid)


def read_header(path):
    meta = {}
    lines = path.read_text(encoding="utf-8").splitlines()
    if lines and lines[0] == "---":
        for ln in lines[1:]:
            if ln == "---":
                break
            k, _, v = ln.partition(": ")
            meta[k] = v
    return meta


def write_index():
    rows = [read_header(p) for p in sorted(OUT.glob("*.md")) if p.name not in ("index.md", "failures.md")]
    rows = [r for r in rows if r.get("id")]
    lines = ["# Transcript index", "", "| id | title | channel | duration | chars | source |", "|---|---|---|---|---|---|"]
    for r in rows:
        cell = lambda key: one_line(r.get(key, "")).replace("|", "/")  # a | would add a column
        lines.append(f"| {r['id']} | {cell('title')} | {cell('channel')} | {cell('duration')} | {cell('chars')} | {cell('source')} |")
    (OUT / "index.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return rows


def write_failures(new):
    fp = OUT / "failures.md"
    old = {}
    if fp.exists():
        for ln in fp.read_text(encoding="utf-8").splitlines():
            m = re.match(r"\| ([A-Za-z0-9_-]{11}) \| (.*) \|$", ln)
            if m and not (OUT / f"{m.group(1)}.md").exists():
                old[m.group(1)] = m.group(2)
    old.update(new)
    old = {k: v for k, v in old.items() if not (OUT / f"{k}.md").exists()}
    lines = ["# Transcript failures", "", "| id | reason |", "|---|---|"]
    lines += [f"| {k} | {v.replace('|', '/')} |" for k, v in old.items()]
    fp.write_text("\n".join(lines) + "\n", encoding="utf-8")


def finish(sources, state):
    """After the run: mark the videos a stop left untried, then write failures.md and index.md."""
    for v in sources:
        if not (OUT / f"{v}.md").exists() and v not in state.failed:
            state.failed[v] = "not attempted: stopped after repeated block errors"
    write_failures(state.failed)
    return write_index()


def default_inputs():
    files = [ROOT / "SOURCES.md"] if (ROOT / "SOURCES.md").exists() else []
    files += sorted((ROOT / "research").glob("*.md"))
    return [str(f) for f in files]


class patched:
    """Context manager: set module globals (stubs, OUT) and restore them on exit."""

    def __init__(self, **names):
        self.names, self.saved = names, {}

    def __enter__(self):
        g = globals()
        for k, v in self.names.items():
            self.saved[k] = g[k]
            g[k] = v

    def __exit__(self, *exc):
        globals().update(self.saved)


def selftest_network(d):
    """Cookies, proxy, timeout and the repo guard. No network."""
    import requests

    cookies = d / "cookies.txt"
    original = "# Netscape HTTP Cookie File\n.youtube.com\tTRUE\t/\tTRUE\t2000000000\tSID\tvalue\n"
    cookies.write_text(original, encoding="utf-8")
    assert not inside_repo(cookies) and inside_repo(ROOT / "cookies.txt") and inside_repo(ROOT / "tools" / ".." / "x.txt")
    bad = d / "bad-cookies.txt"
    bad.write_text("not a netscape file\n", encoding="utf-8")
    try:
        load_cookies(bad)
        raise AssertionError("a file without the Netscape header must not load")
    except Exception as e:  # noqa: BLE001
        assert not isinstance(e, AssertionError), e
    saved = dict(NET)
    try:
        NET["text"], NET["jar"] = load_cookies(cookies)
        NET["proxy"] = "http://127.0.0.1:9"
        with tempfile.TemporaryDirectory() as tmp:
            args = ytdlp_net_args(tmp)
            copy_path = Path(args[args.index("--cookies") + 1])
            assert copy_path != cookies and copy_path.parent == Path(tmp), copy_path
            assert copy_path.read_text(encoding="utf-8") == original  # a private copy, not the original
            copy_path.write_text("yt-dlp rewrote this", encoding="utf-8")
        assert cookies.read_text(encoding="utf-8") == original  # the user's file is never touched
        assert "--proxy" in args and args[args.index("--proxy") + 1] == "http://127.0.0.1:9"
        # run_ytdlp: its cookies copy exists during the call and is gone after it
        seen = {}

        def fake_run(cmd, **kw):
            p = Path(cmd[cmd.index("--cookies") + 1])
            seen["path"], seen["during"] = p, p.exists()
            return subprocess.CompletedProcess(cmd, 0, stdout="{}", stderr="")

        with patched(subprocess=type("M", (), {"run": staticmethod(fake_run), "CompletedProcess": subprocess.CompletedProcess})):
            assert run_ytdlp(["--version"]) == "{}"
        assert seen["during"] and not seen["path"].exists() and seen["path"] != cookies, seen
        session = make_api()._fetcher._http_client  # builds the client; no network
        assert isinstance(session, TimeoutSession)
        assert [c.name for c in session.cookies] == ["SID"], list(session.cookies)
        assert session.proxies.get("https") == "http://127.0.0.1:9", session.proxies
        NET["jar"], NET["text"], NET["proxy"] = None, None, None
        assert ytdlp_net_args()[0] == "--socket-timeout" and "--cookies" not in ytdlp_net_args()
        assert isinstance(make_api()._fetcher._http_client, TimeoutSession)  # a timeout with or without cookies
    finally:
        NET.update(saved)
    # TimeoutSession sets a default timeout and keeps an explicit one
    calls = []
    real = requests.Session.request
    requests.Session.request = lambda self, method, url, **kw: calls.append(kw) or "ok"
    try:
        s = TimeoutSession()
        assert s.get("http://x.invalid") == "ok" and calls[-1]["timeout"] == HTTP_TIMEOUT, calls
        s.get("http://x.invalid", timeout=3)
        assert calls[-1]["timeout"] == 3, calls
    finally:
        requests.Session.request = real


def selftest_run(d):
    """fetch_one with a stubbed API, metadata and clock: retries, the block stop, failures.md, index.md."""

    class RequestBlocked(Exception):  # is_block() matches on the class name
        pass

    class Snip:
        def __init__(self, start, text):
            self.start, self.text = start, text

    class Fetched:
        language_code = "en"
        snippets = [Snip(0, "hello"), Snip(70, "world")]

    class Transcript:
        def fetch(self):
            return Fetched()

    sleeps = []
    out = d / "run"
    out.mkdir()
    ids = [f"vid{i:08d}" for i in range(7)]
    attempts = []

    def always_blocked(api, vid):
        attempts.append(vid)
        raise RequestBlocked("YouTube is blocking requests from your IP")

    def meta(vid):
        return {"title": "A | B\nC: D", "channel": "Chan | X\nY", "duration": 95, "upload_date": "20240102"}

    class FakeTime:  # no real sleeping; records the backoff
        sleep = staticmethod(sleeps.append)

    # 1. five videos in a row blocked: 3 attempts each with backoff, then stop; the other two are "not attempted"
    with patched(OUT=out, make_api=lambda: None, pick_transcript=always_blocked, metadata=meta, time=FakeTime):
        st = State()
        for v in ids:
            fetch_one(v, "test", st, False)
        assert st.stop.is_set() and len(st.failed) == BLOCK_LIMIT, st.failed
        assert len(attempts) == BLOCK_LIMIT * MAX_ATTEMPTS and attempts[-1] == ids[BLOCK_LIMIT - 1], len(attempts)
        waits = [s for s in sleeps if s >= 5]
        assert len([s for s in waits if s < 8]) == BLOCK_LIMIT and len([s for s in waits if s >= 10]) == BLOCK_LIMIT, waits
        assert all("RequestBlocked" in r for r in st.failed.values())
        rows = finish({v: "test" for v in ids}, st)
        assert rows == [] and len(st.failed) == len(ids)
        failures = (out / "failures.md").read_text(encoding="utf-8")
        assert sum("RequestBlocked" in ln for ln in failures.splitlines()) == BLOCK_LIMIT, failures
        assert failures.count("not attempted") == 2 and all(v in failures for v in ids), failures
        assert (out / "index.md").read_text(encoding="utf-8").count("\n") == 4  # header only

    # 2. blocked twice, then fine: the third attempt wins, the block counter resets, the header survives | and line breaks
    tries = []

    def flaky(api, vid):
        tries.append(vid)
        if len(tries) < 3:
            raise RequestBlocked("429 too many requests")
        return Transcript(), "manual en"

    sleeps.clear()
    with patched(OUT=out, make_api=lambda: None, pick_transcript=flaky, metadata=meta, time=FakeTime):
        st = State()
        st.blocks = 2
        fetch_one("goodvideo01", "SOURCES.md", st, False)
        assert len(tries) == 3 and st.fetched == ["goodvideo01"] and st.blocks == 0 and not st.failed, (tries, st.failed)
        head = read_header(out / "goodvideo01.md")
        assert head["title"] == "A | B C: D" and head["channel"] == "Chan | X Y", head
        rows = write_index()
        line = [ln for ln in (out / "index.md").read_text(encoding="utf-8").splitlines() if "goodvideo01" in ln][0]
        assert len(rows) == 1 and line.count(" | ") == 5, line  # 6 columns: a | or a line break did not split a cell
        assert "A / B C: D" in line and "Chan / X Y" in line, line

    # 3. failures.md merges old and new rows; a video that has a transcript now drops out
    (out / "failures.md").write_text(
        "# Transcript failures\n\n| id | reason |\n|---|---|\n| oldfailure1 | Old: still failing |\n"
        "| goodvideo01 | Old: now fetched |\n| samevideo01 | Old: before |\n", encoding="utf-8")
    with patched(OUT=out):
        write_failures({"newfailure1": "New: a | b", "samevideo01": "New: after"})
        rows = (out / "failures.md").read_text(encoding="utf-8").splitlines()
        assert "| oldfailure1 | Old: still failing |" in rows and "| newfailure1 | New: a / b |" in rows, rows
        assert "| samevideo01 | New: after |" in rows and not any("goodvideo01" in r for r in rows), rows

    # 4. an error outside the transcript call (cookies, a locked file) is that video's failure, not a crash
    def locked(path, text):
        raise PermissionError("[WinError 32] file in use")

    def bad_cookies():
        raise ValueError("bad cookies file")

    with patched(OUT=out, make_api=lambda: None, pick_transcript=lambda api, vid: (Transcript(), "manual en"),
                 metadata=meta, write_atomic=locked, time=FakeTime):
        st = State()
        fetch_one("lockedvideo1", "test", st, False)
        assert "PermissionError" in st.failed["lockedvideo1"] and not st.stop.is_set(), st.failed
    with patched(OUT=out, make_api=bad_cookies, time=FakeTime):
        st = State()
        fetch_one("cookievideo1", "test", st, False)
        assert "ValueError" in st.failed["cookievideo1"], st.failed


def selftest():
    cases = {
        "https://www.youtube.com/watch?v=t--Y6R2ba3E": ["t--Y6R2ba3E"],
        "http://youtube.com/watch?v=qwz9aPdVoFg&t=120s": ["qwz9aPdVoFg"],
        "https://www.youtube.com/watch?list=PLabc&v=iZBx1I7vmQ0": ["iZBx1I7vmQ0"],
        "https://www.youtube.com/watch?v=SLh3hUIxv1s&list=PLxyz&t=5": ["SLh3hUIxv1s"],
        "https://youtu.be/INK__p3CWUw?t=30": ["INK__p3CWUw"],
        "[x](https://youtu.be/INK__p3CWUw)": ["INK__p3CWUw"],
        "https://www.youtube.com/shorts/abcDEF12345": ["abcDEF12345"],
        "https://m.youtube.com/watch?v=YQumHInUDJo": ["YQumHInUDJo"],
        "no video here https://example.com/watch?v=zzzzzzzzzzz": [],
        "https://www.youtube.com/watch?v=tooShort": [],
    }
    for text, want in cases.items():
        got, pls = extract(text)
        assert got == want, (text, got, want)
        assert pls == [], (text, pls)
    v, p = extract("https://www.youtube.com/playlist?list=PLdcL5aF8ZcJvCyqWeCBYVGKbQgrQngen3")
    assert v == [] and p == ["PLdcL5aF8ZcJvCyqWeCBYVGKbQgrQngen3"], (v, p)
    v, p = extract("a https://youtu.be/AAAAAAAAAAA b https://youtu.be/AAAAAAAAAAA c https://youtu.be/BBBBBBBBBBB")
    assert v == ["AAAAAAAAAAA", "BBBBBBBBBBB"], v

    class S:  # snippet stand-in
        def __init__(self, start, text):
            self.start, self.text = start, text

    body = format_body([S(0, "hello"), S(30, "a &amp; b"), S(61, "next\nline"), S(130, "later")])
    assert body == "[00:00] hello a & b\n\n[01:01] next line\n\n[02:10] later", body
    assert fmt_dur(3749) == "1:02:29" and fmt_dur(95) == "1:35" and fmt_dur(None) == "unknown"

    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        target = d / "abc.md"
        write_atomic(target, "one")
        write_atomic(target, "two")  # replaces an existing file
        assert target.read_text(encoding="utf-8") == "two" and not (d / "abc.md.tmp").exists()
        (d / "bad.md.tmp").write_text("half", encoding="utf-8")  # a killed run's leftover is never a transcript
        assert [f.name for f in d.glob("*.md")] == ["abc.md"]

        selftest_network(d)
        selftest_run(d)
    names = [Path(f).name for f in default_inputs()]
    assert ("SOURCES.md" in names) == (ROOT / "SOURCES.md").exists(), names
    assert "SOURCES.md" not in names or names[0] == "SOURCES.md", names  # SOURCES.md is read first
    print("selftest ok")


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("inputs", nargs="*", help="files or URLs (default: SOURCES.md, research/*.md)")
    ap.add_argument("--force", action="store_true", help="refetch videos already in transcripts/")
    ap.add_argument("--jobs", type=int, default=1, help="parallel fetches; more than 1 invites IP blocks")
    ap.add_argument("--cookies", type=Path,
                    help="Netscape cookies.txt from a logged-in browser, kept outside the repo (read once; yt-dlp gets a temp copy)")
    ap.add_argument("--proxy", help="proxy URL, e.g. http://host:port (used for transcripts and yt-dlp)")
    ap.add_argument("--playlist-cap", type=int, default=40)
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()

    if a.cookies:
        if not a.cookies.is_file():
            ap.error(f"--cookies file not found: {a.cookies}")
        if inside_repo(a.cookies):
            ap.error(f"--cookies file is inside the repository ({a.cookies}): move it outside, "
                     "or one `git add -A` publishes a logged-in YouTube session")
        try:
            NET["text"], NET["jar"] = load_cookies(a.cookies)
        except Exception as e:  # noqa: BLE001 - LoadError, decoding errors: stop before any request
            ap.error(f"--cookies file does not load as a Netscape cookies.txt: {type(e).__name__}: {one_line(e)[:160]}")
    NET["proxy"] = a.proxy
    OUT.mkdir(exist_ok=True)
    sources = {}  # video id -> first source label
    playlists = []  # (playlist id, source label)
    for item in a.inputs or default_inputs():
        if item.startswith("http"):
            text, label = item, "arg"
        else:
            p = Path(item)
            text, label = p.read_text(encoding="utf-8", errors="replace"), p.name
        vids, pls = extract(text)
        for v in vids:
            sources.setdefault(v, label)
        playlists += [(pl, label) for pl in pls]
    for pl, label in playlists:
        ids = expand_playlist(pl, a.playlist_cap)
        print(f"playlist {pl}: {len(ids)} videos (cap {a.playlist_cap})")
        for v in ids:
            sources.setdefault(v, f"{label} (playlist)")

    print(f"{len(sources)} videos found")
    st = State()
    with ThreadPoolExecutor(max_workers=max(1, a.jobs)) as ex:
        futs = [ex.submit(fetch_one, v, s, st, a.force) for v, s in sources.items()]
        for f in futs:
            f.result()
    rows = finish(sources, st)
    print(f"fetched {len(st.fetched)}, skipped {len(st.skipped)}, failed {len(st.failed)}; index has {len(rows)} rows")
    if st.stop.is_set():
        print(f"STOPPED: {BLOCK_LIMIT} consecutive block errors; re-run later or from another network")
    for v, r in st.failed.items():
        print(f"  FAIL {v}: {r}")
    return 1 if st.stop.is_set() else 0


if __name__ == "__main__":
    sys.exit(main())
