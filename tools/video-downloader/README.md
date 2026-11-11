# Physique Lab Video Downloader

**Clear name: Physique Lab Video Downloader.** Use that name everywhere
(CLI help, docs, lab UI label). It is our own original tool — not FDown,
not any downloader site, and it does not use any downloader site's
service or code.

## What it is

The public pattern, implemented originally on industry-standard tools:

1. Paste a link (Facebook, TikTok, YouTube — only links Jay sends).
2. Resolve the canonical page.
3. List HD / SD video formats.
4. Download an MP4 (HD best, SD fallback).
5. Probe it with ffprobe (duration, size, fps, resolution).
6. Optionally write motion notes in `physique-lab.physics-notes/1` format
   (timing scaffold from real ffmpeg scene changes; pose landmarks are
   NOT invented — they stay pending until a pose tracker runs).

Facebook reels go through `fb_download.py` in this same directory — the
fixed downloader (see below). It resolves the share link, tries all four
URL forms with hardened yt-dlp, verifies with ffprobe + SHA-256, and
writes a sidecar JSON on success or a FAILED.md on failure.

## Fixed route — Facebook reels (2026-11-08, Jay's order)

Only this downloader from now on. No GetFVid browser-task workaround,
no downloader-site fallback, no session export, no cookies from any
browser.

- Command (run with the mocap venv python — yt-dlp 2026.10.26 +
  curl_cffi): `python3 fb_download.py download <share link> --out DIR
  --name STEM` (also `resolve` and `probe`).
- What was wrong, measured: yt-dlp 2026.10.26 is the latest release and
  master has the identical facebook.py; gallery-dl says "Unsupported
  URL" on reels; Facebook serves no video data for gated reels to any
  logged-out client (login-shell page, no video markers; Tahoe endpoint
  errors 1357005); --impersonate chrome changes nothing; Playwright
  cannot run on this box (Chromium cannot tunnel through the egress
  proxy). Public reels download first try (2508, 2515, 2516).
- A gated reel fails honestly with FAILED.md (reel ID + exact error +
  cause). The only ways to get one are a signed-in session (Jay's
  explicit say) or Jay sending the file.
- Re-check for a new yt-dlp release whenever a new failure pattern
  appears (`pip install -U yt-dlp` in the venv); record the version in
  the sidecar JSON.

## What it is NOT

- Not a copy of FDown or any site's code.
- Not a login / paywall / DRM / private-content bypass. Public only.
  Gated or private links stop with a structured error, not a workaround.
- Not a repo for media: downloaded video files are kept OUT of the repo
  (local work directory only, e.g. `~/workspace/video-mocap/`).

## Requirements

- Python 3, yt-dlp 2026.10.26 (module, e.g.
  `~/.local/lib/python3.12/site-packages`, or `yt-dlp` on PATH)
- curl_cffi (for `--impersonate chrome`; the venv already has 0.17.0)
- ffmpeg / ffprobe 8.x on PATH

## Usage

```sh
python3 tools/video-downloader/download.py info <url>
python3 tools/video-downloader/download.py download <url> --out work --name my-video
python3 tools/video-downloader/download.py probe work/my-video.mp4
python3 tools/video-downloader/download.py notes work/my-video.mp4 --out work/my-video.notes.json
# Facebook reels — the fixed downloader (2026-11-08, only route):
python3 tools/video-downloader/fb_download.py resolve <share link>
python3 tools/video-downloader/fb_download.py download <share link> --out work --name my-video
python3 tools/video-downloader/fb_download.py probe work/my-video.mp4
```

## Honest status (2026-11-03)

Yesterday's video downloader / motion watcher was research / design /
plan only: audit found the watcher 0% wired, no watcher code written to
a repo, only a proposed `tools/video-watcher/` design. This tool finishes
that job as `tools/video-downloader/` (checked first: no
`tools/video-watcher/` or `tools/video-downloader/` existed in the repo,
so nothing is duplicated).

Tested end-to-end on the 5 Facebook reels Jay sent 2026-11-03 — see
`docs/video-downloader.md` for per-video results. All 5 downloaded
publicly with yt-dlp; no browser download control was needed.
