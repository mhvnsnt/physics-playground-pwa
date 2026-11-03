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

## What it is NOT

- Not a copy of FDown or any site's code.
- Not a login / paywall / DRM / private-content bypass. Public only.
  Gated or private links stop with a structured error, not a workaround.
- Not a repo for media: downloaded video files are kept OUT of the repo
  (local work directory only, e.g. `~/workspace/video-mocap/`).

## Requirements

- Python 3, yt-dlp 2026.10.26 (module, e.g.
  `~/.local/lib/python3.12/site-packages`, or `yt-dlp` on PATH)
- ffmpeg / ffprobe 8.x on PATH

## Usage

```sh
python3 tools/video-downloader/download.py info <url>
python3 tools/video-downloader/download.py download <url> --out work --name my-video
python3 tools/video-downloader/download.py probe work/my-video.mp4
python3 tools/video-downloader/download.py notes work/my-video.mp4 --out work/my-video.notes.json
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
