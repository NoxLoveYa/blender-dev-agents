#!/usr/bin/env python3
"""Fetch YouTube transcripts for every video named in SOURCES.md and the research notes.

Usage:
    python tools/fetch_transcripts.py [FILE_OR_URL ...] [--force] [--jobs N] [--playlist-cap N]
                                      [--cookies cookies.txt] [--proxy URL]
    python tools/fetch_transcripts.py --selftest

Default inputs: SOURCES.md, then research/*.md (each only when present).
Output: transcripts/<video-id>.md, transcripts/index.md, transcripts/failures.md.
Transcripts are copyrighted: transcripts/ is gitignored and must never be committed.
Needs: tools/requirements.txt (youtube-transcript-api and yt-dlp, in the repo .venv).
"""
import argparse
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
from pathlib import Path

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
NET = {"cookies": None, "proxy": None}  # set from --cookies / --proxy; used by every request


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


def ytdlp_net_args():
    args = []
    if NET["cookies"]:
        args += ["--cookies", str(NET["cookies"])]
    if NET["proxy"]:
        args += ["--proxy", NET["proxy"]]
    return args


def make_api():
    """A YouTubeTranscriptApi that uses the --cookies file and --proxy URL, when given.

    One instance per fetch: the library's requests.Session is not thread-safe.
    """
    from http.cookiejar import MozillaCookieJar

    from requests import Session
    from youtube_transcript_api import YouTubeTranscriptApi
    from youtube_transcript_api.proxies import GenericProxyConfig

    session = None
    if NET["cookies"]:
        session = Session()
        jar = MozillaCookieJar(str(NET["cookies"]))
        jar.load(ignore_discard=True, ignore_expires=True)
        session.cookies = jar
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
    r = subprocess.run(
        [sys.executable, "-m", "yt_dlp", *ytdlp_net_args(), *args],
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


def fetch_one(vid, source, state, force):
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
        reason = f"{type(err).__name__}: {' '.join(str(err).split())[:160]}"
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
        f"title: {' '.join(str(md.get('title') or 'unknown').split())}",
        f"channel: {md.get('channel') or md.get('uploader') or 'unknown'}",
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
        t = r.get("title", "").replace("|", "/")
        lines.append(f"| {r['id']} | {t} | {r.get('channel', '')} | {r.get('duration', '')} | {r.get('chars', '')} | {r.get('source', '')} |")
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


def default_inputs():
    files = [ROOT / "SOURCES.md"] if (ROOT / "SOURCES.md").exists() else []
    files += sorted((ROOT / "research").glob("*.md"))
    return [str(f) for f in files]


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

        cookies = d / "cookies.txt"
        cookies.write_text(
            "# Netscape HTTP Cookie File\n.youtube.com\tTRUE\t/\tTRUE\t2000000000\tSID\tvalue\n", encoding="utf-8")
        saved = dict(NET)
        try:
            NET["cookies"], NET["proxy"] = cookies, "http://127.0.0.1:9"
            assert ytdlp_net_args() == ["--cookies", str(cookies), "--proxy", "http://127.0.0.1:9"]
            session = make_api()._fetcher._http_client  # builds the client; no network
            assert [c.name for c in session.cookies] == ["SID"], list(session.cookies)
            assert session.proxies.get("https") == "http://127.0.0.1:9", session.proxies
            NET["cookies"], NET["proxy"] = None, None
            assert ytdlp_net_args() == [] and make_api() is not None
        finally:
            NET.update(saved)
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
    ap.add_argument("--cookies", type=Path, help="Netscape cookies.txt from a logged-in browser (also given to yt-dlp)")
    ap.add_argument("--proxy", help="proxy URL, e.g. http://host:port (used for transcripts and yt-dlp)")
    ap.add_argument("--playlist-cap", type=int, default=40)
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()

    if a.cookies and not a.cookies.is_file():
        ap.error(f"--cookies file not found: {a.cookies}")
    NET["cookies"], NET["proxy"] = a.cookies, a.proxy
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
    not_tried = [v for v in sources if not (OUT / f"{v}.md").exists() and v not in st.failed]
    for v in not_tried:
        st.failed[v] = "not attempted: stopped after repeated block errors"
    write_failures(st.failed)
    rows = write_index()
    print(f"fetched {len(st.fetched)}, skipped {len(st.skipped)}, failed {len(st.failed)}; index has {len(rows)} rows")
    if st.stop.is_set():
        print(f"STOPPED: {BLOCK_LIMIT} consecutive block errors; re-run later or from another network")
    for v, r in st.failed.items():
        print(f"  FAIL {v}: {r}")
    return 1 if st.stop.is_set() else 0


if __name__ == "__main__":
    sys.exit(main())
