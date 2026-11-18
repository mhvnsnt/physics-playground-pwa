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
fallback chain v2 (see below). It resolves the share link, runs the
automatic chain (facebook-cli metadata, 8 hardened yt-dlp forms,
cookies-from-browser, clean-room page parser, cross-platform candidates,
direct-URL finish), verifies with ffprobe + SHA-256, and writes a sidecar
JSON on success or a FAILED.md (+ BROWSER-CAPTURE-BRIEF.md when
login-gated) on failure.

## Fixed route — Facebook reels: fallback chain v2 (2026-11-18, owner order)

The 2026-11-08 fixed downloader is now the fallback chain v2 (FB VIDEO
FALLBACK LAW, owner order 2026-11-18 ~08:57 EST): it runs automatically
when yt-dlp's first path fails — no manual steps for the owner, no
giving up on a video. That order supersedes the 2026-11-08 "no session
export, no cookies pulled from any browser" restriction: browser-session
cookies are now an explicit automatic chain stage. The "no downloader-site
service or code, ever" rule still stands.

Chain, in order (every failure records its exact error; the next stage
starts immediately):
- S0 resolve — share link -> canonical reel URL + reel id.
- S1 facebook-cli metadata — the user's own linked Facebook account
  reads the post (real owner_id / username / post_id / transcript /
  visibility). Feeds the poster /videos/ forms.
- S2 yt-dlp hardened (2026.10.26 + --impersonate chrome +
  --no-check-certificates) on 8 URL forms: share, reel, m-watch,
  www-watch, legacy video.php?v=, legacy video/video.php?v=, poster
  /videos/<id>/ (numeric owner_id + vanity username).
- S3 cookies-from-browser — auto-detected local Chromium / Chrome /
  Firefox profiles; yt-dlp retries with --cookies-from-browser.
- S4 clean-room page parser — fetches each form's page with a cookie
  jar (the `sb` cookie Facebook sets on the redirect is what makes the
  page carry video data — measured) and parses VideoConfig videoData,
  dash_manifest_xml_string (MPD BaseURL mp4s), browser_native_hd/sd_url
  and escaped fbcdn mp4 URLs. A page with no video data reports exactly
  that.
- S5 cross-platform candidates — --candidate-urls (TikTok / IG / YT
  repost URLs for the same video) tried with yt-dlp.
- S6 direct-URL finish — --manifest-url / --video-url (a DASH manifest
  or fbcdn mp4 captured from the browser Network panel) downloaded and
  ffprobe-verified.
- On total failure: FAILED.md (every stage + exact error + cause) and,
  when login-gated, BROWSER-CAPTURE-BRIEF.md — the exact browser-task
  brief for the parent's browser lane (a lane step, never an owner
  manual step).

Why the chain exists (measured 2026-11-18, reel 1481081410582657,
Júss Jåyy): Page reels parse fine; personal-profile reels do NOT —
Facebook serves anonymous requests a logged-out page (empty DTSG token,
tahoe -> login redirect, video.php -> "only available for registered
users") with ZERO video data (0 mp4, 0 dash_manifest, 0 playable_url).
The live browser page source has no video URL either (blob/MSE stream).
The one remaining route for such a reel is an authenticated session:
browser cookies, or a manifest/mp4 URL from the browser Network panel —
the chain finishes it automatically once the URL lands.

- Command (run with the mocap venv python — yt-dlp 2026.10.26 +
  curl_cffi): `python3 fb_download.py download <share link> --out DIR
  --name STEM [--candidate-urls <u1,u2>] [--manifest-url <url>]
  [--video-url <url>]` (also `resolve` and `probe`).
- Verified 2026-11-18: working reel 1618044182841402 re-downloaded
  byte-identical (sha256 7f1903bddc…, 4,520,080 B, 1440x2560, 30 fps,
  347f); S6 finish proven with a captured fbcdn mp4 URL; target reel
  fails honestly with FAILED.md + BROWSER-CAPTURE-BRIEF.md (cause
  LOGIN_GATE).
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
python3 tools/video-downloader/fb_download.py download <share link> --out work --name my-video [--candidate-urls <u1,u2>] [--manifest-url <url>] [--video-url <url>]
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
