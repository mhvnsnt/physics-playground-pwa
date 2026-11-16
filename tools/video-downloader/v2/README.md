# Physique Lab Video Downloader v2 — our own tool, pattern only

## What this is

Our own original Facebook video downloader, v2, built on our own v1 tool
(repo: `tools/video-downloader/download.py`) using the industry-standard
tools yt-dlp + ffmpeg/ffprobe. It implements the same USER-FACING flow that
FDown.vn describes on its own public pages:

1. Copy the video link (Facebook Share → Copy link).
2. Paste the link into the tool.
3. See the available qualities (1080p / 720p / 540p / 360p, as offered by
   the source) and pick one, or pick MP3 audio-only.
4. Download the file, verified (size, hash, duration).
5. Bulk mode: paste many links and download them all.

FDown adds no watermark of its own; neither do we — we save the file as
published. FDown is free with no sign-up; our tool is likewise free and
needs no account. FDown offers a bulk downloader; so do we (`bulk`).

## What was studied, and what was NOT copied

Studied ONLY from FDown.vn's own public pages (how-to + FAQ text):
paste → resolve → quality list → direct MP4 file, no watermark added,
bulk mode available, private videos need a separate page-source tool.

NOT copied, NOT used, NOT built:
- No FDown code, HTML, assets, branding, or service.
- No scraping of FDown's backend.
- No private-video page-source route (FDown's private tool is explicitly
  excluded: public videos only, no login, no paywall, no DRM, no
  private-content gate bypass).
- No FDown name in the tool: it is named **Physique Lab Video Downloader v2**
  everywhere, exactly like v1.

## How it differs from v1

- Share → canonical reel resolution is built in (`info` shows both URLs).
- Quality listing + quality choice (v1 was HD-first only).
- Audio-only MP3 extraction (`--audio`).
- Bulk list mode with per-link success/failure and a JSONL run log.
- Verification: every download logs share URL + canonical URL + quality +
  file + bytes + SHA-256 + duration + resolution, so any video can be
  re-fetched and re-verified later. `probe` and `verify` commands check
  a file against its recorded hash.

## Usage

```
python3 download.py info <url>
python3 download.py list <url>
python3 download.py download <url> [--quality 1080p|720p|540p|360p|best] [--audio] [--out DIR] [--name STEM]
python3 download.py bulk <list.txt> [--quality ...] [--out DIR]
python3 download.py probe <file>
python3 download.py verify <file> <sha256>
```

Notes: bare `yt-dlp` is not on PATH on this VM; the tool runs
`python3 -m yt_dlp` first. AV1 originals need an H.264 working copy for
OpenCV-based tracking (OpenCV reads 0 frames from AV1 here) — that is a
tracking-pipeline step, not part of this downloader. Downloaded media files
are kept OUT of any repo; the log (URLs, hashes, sizes) is the archivable
part.

## Test log (see TEST-LOG.md)

- `info` on an already-tracked public reel (video 138's reel): resolves,
  lists the quality actually offered, no re-download.
- `probe` + `verify` on video 138's file: hash matches the recorded hash.
- `bulk` error path on a bogus reel ID: FAILED logged, no crash, no file
  claimed. Bulk success path shares the tested `do_download` code but was
  deliberately NOT run against an already-tracked video just to test it.
