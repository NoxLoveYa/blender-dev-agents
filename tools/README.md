# tools

## fetch_transcripts.py

Fetches YouTube transcripts for every video URL in `SOURCES.md` and `research/*.md` (each when present) into `transcripts/<video-id>.md`, plus `transcripts/index.md` and `transcripts/failures.md`. `transcripts/` is gitignored: transcripts are copyrighted, never commit them. `install.ps1` copies the folder to `~/.config/opencode/blender-transcripts/`.

Setup (once):

```
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r tools\requirements.txt
```

Run:

```
.venv\Scripts\python.exe tools\fetch_transcripts.py            # SOURCES.md + research/*.md, skips videos already fetched
.venv\Scripts\python.exe tools\fetch_transcripts.py FILE_OR_URL ...
.venv\Scripts\python.exe tools\fetch_transcripts.py --force --playlist-cap 40
.venv\Scripts\python.exe tools\fetch_transcripts.py --cookies cookies.txt --proxy http://host:port
.venv\Scripts\python.exe tools\fetch_transcripts.py --selftest
```

- Language order: manual English, auto English, any language translated to English, original language (recorded in the `kind` header field).
- One request at a time by default (`--jobs 1`), 1 to 2 s between videos, 3 attempts with backoff on blocks. Stops after 5 consecutive block errors; re-run later, it resumes.
- Each file is written to `<id>.md.tmp`, then renamed, so an interrupted run leaves no half file that a rerun would skip. A leftover `.md.tmp` is ignored and overwritten.
- `--cookies <cookies.txt>`: a Netscape-format export from a logged-in browser. Goes to `youtube-transcript-api` as a requests session and to `yt-dlp --cookies`. Treat the file as a password; keep it out of the repo. `youtube-transcript-api` 1.2.6 has its own cookie option disabled upstream, so a session with cookies is the only route, and whether YouTube accepts it for a blocked IP is not guaranteed.
- `--proxy <url>`: one proxy for transcripts (`GenericProxyConfig`) and `yt-dlp --proxy`.
