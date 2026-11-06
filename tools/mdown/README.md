# mdown — our own general video downloader + 60 Hz eyes

mdown is our own general video downloader, successor to the Physique Lab
Video Downloader v2. Same FDown-style user flow, general sites, and now
with the video-viewing chain wired in.

CORRECTION 2026-11-04 (Jay): "FDown code can be copied, it's free" — the
pattern-only restriction is lifted for FDown's resolver flow. mdown now
adapts FDown's public method in our own code (see "FDown-style resolver"
below). Still NOT copied or used: FDown's branding, logos, page design,
articles, or service endpoints; and its private-video page-source route
is still NOT built. The landed repo copy (tools/mdown/, commits e7838f7
+ aad9108) is still the older pattern-only version until this
enhancement is verified and re-landed.

## Name and flow

- **Name: mdown.** One link or a bulk list → resolve → list qualities →
  download the chosen MP4 (or audio-only MP3) → verify size/hash/duration
  → log share/canonical URL + quality + hash for reruns.
- **Sites:** YouTube, TikTok, Facebook, Instagram, Twitter/X, Reddit, and
  anywhere else yt-dlp carries an extractor for. Site support comes from
  yt-dlp itself — run `python3 download.py sites` for the live list on
  this machine (1,754 extractors at last check, 2026-11-04, including
  `youtube`, `tiktok`, `facebook` + `facebook:reel`, `instagram`,
  `twitter`, `reddit`). A few yt-dlp sub-extractors are marked BROKEN
  upstream (some TikTok sound/tag and Instagram user extractors) — those
  limits belong to yt-dlp, not to mdown, and are reported, not hidden.
- **Private videos:** NOT supported, by design. FDown's private-video
  page-source route is explicitly excluded: public videos only, no login,
  no paywall, no DRM, no private-content gate bypass.
- **Browser resolver (new, 2026-11-06):** when the server-side page
  read also fails — Facebook serves many reels as a JS shell / HTTP 400
  to a plain request — `download.py` loads the reel in a real headless
  Chromium (Playwright) and reads the direct video URL the page itself
  loads (video element + network responses). Same rules: public videos
  only, no login, no cookie, no paywall, no DRM. This VM's Chromium
  cannot reach the egress proxy directly (every proxy variant fails
  with ERR_TUNNEL_CONNECTION_FAILED while a plain socket's identical
  CONNECT gets HTTP 200), so the browser talks to a small localhost
  CONNECT relay (`_ConnectRelay` in `download.py`) that forwards to the
  proxy from the environment; the relay never sees plaintext (blind TCP
  splice after the proxy's 200). Needs `pip install playwright` plus a
  Chromium build — this workspace keeps a venv at `mdown/venv/` with
  both playwright and yt-dlp installed. `download.py browser-info
  <url>` runs this resolver listing only, with no download. Honest
  limit, measured 2026-11-06: reels Facebook flags 18+ show a login
  wall ("Log in to view this 18+ content") to a logged-out browser on
  every public form (reel, watch, m.watch, mbasic) — the resolver
  reports that as age-gated and stops.
- **Authenticated mode (new, 2026-11-06):** Jay's correction — "We
  literally have the login for my fb and we are 18+." The logged-out
  resolver hits the 18+ gate on most failed reels (15 of 22 in batches
  1–4), so `browser_resolve(..., auth=True)` runs the same resolver
  with HIS OWN signed-in session: a Playwright storage_state export
  from the live browser (see AUTH-EXPORT-BRIEF.md), kept at
  `~/workspace/mdown/.auth/facebook-storage-state.json` (or
  $MDOWN_AUTH_STATE). No password anywhere on this machine, none asked
  for, none typed — the session lives in the live browser, which runs
  in a leased browser VM whose profile store this VM cannot reach, so
  a profile copy is impossible and the export is the only route. Same
  public reels, same capture; Facebook just sees his 18+ account, so
  the gate passes. That is normal authenticated use of his account,
  not a bypass: public reels only, no private videos, no paywall, no
  DRM, no FDown. The state file holds session cookies: it NEVER goes
  in the repo, is never printed or logged (only counts, via
  `download.py auth-status`), and is used only for the reels on the
  run list. If it expires, the resolver says so and a re-export is
  needed. Commands: `download.py browser-info-auth <url>` (listing
  only) and `download.py download --auth <url>`. Logged-out stays the
  default.
- **Chain order:** yt-dlp first, then the FDown-style public-page
  resolver, then the browser resolver. A fix on the way: mdown's
  yt-dlp calls now pass `--no-check-certificates` (the pinned route —
  the VM's egress proxy presents a self-signed cert), and direct
  downloads use an unverified TLS context for the same reason; files
  are still verified after download (ffprobe + SHA-256).

## Files

- `download.py` — downloader: `sites`, `info`, `list`, `fdown-info`,
  `browser-info`, `browser-info-auth`, `auth-status`, `download`
  (add `--auth` for Jay's signed-in session), `bulk`, `probe`,
  `verify`. Every download appends a JSON line to
  `<out>/download-log.jsonl` (site, share URL, canonical URL, quality,
  file, bytes, SHA-256, duration, resolution). Run it with the venv
  python (`mdown/venv/bin/python download.py ...`) — the venv carries
  playwright + yt-dlp; the system python has neither playwright
  installed (browsers are already in `~/.cache/ms-playwright/`).
  AUTH-EXPORT-BRIEF.md (in this directory) is the exact brief for
  exporting the signed-in session from the live browser; the state
  file itself lives in `mdown/.auth/` and NEVER goes in the repo.
- `watch.py` — the eyes + 60 Hz viewing chain: probe source fps →
  extract frames at min(source fps, 60) → MediaPipe track (pose 33,
  face mesh 478 + 52 blendshapes, eyes/lips, hands 2×21, silhouette/body
  parameters) → motion-notes JSON + CSVs.
- `track.py` — the generic tracker used by `watch.py`
  (`track.py <input.mp4> <outdir> <stem>`).

## The 60 Hz honesty rule (enforced in watch.py)

- If source fps >= 60, extraction is true 60 fps and `fps60_claim: true`.
- If source fps < 60 (e.g. 30), extraction runs at source fps and
  `fps60_claim: false` — extracting at 60 would only DUPLICATE frames,
  and the notes say so. Never claim 60 fps viewing where the source is 30.
- Gaps are `detected=0` rows, never filled or interpolated.
- Units are normalised/pixel only, never cm; no 3D depth; no ARKit/Rokoko
  claims; group videos are lead-subject-only for pose.
- AV1 originals get an automatic H.264 working copy (OpenCV reads 0
  frames from AV1 on this VM); the copy is recorded in the output.
- Working combination on this VM: `LD_LIBRARY_PATH=<video-mocap>/lib`
  with the venv python carrying mediapipe (watch.py sets this itself
  when running the tracker).

## Usage

```
python3 download.py sites
python3 download.py info <url>
python3 download.py fdown-info <url>   # FDown-style resolver listing only, no download
python3 download.py browser-info <url> # browser resolver listing only, no download
python3 download.py browser-info-auth <url> # same, with Jay's signed-in session
python3 download.py auth-status        # session state check (counts only, never values)
python3 download.py download <url> [--quality 1080p|720p|540p|360p|best] [--audio] [--out DIR] [--name STEM] [--auth]
python3 download.py bulk <list.txt> [--quality ...] [--out DIR]
python3 download.py probe <file>
python3 download.py verify <file> <sha256>
python3 watch.py <file.mp4> --out DIR [--stem STEM]
python3 watch.py --reuse <file.mp4> --csvs <csv-dir> --out DIR
```

## Test evidence (2026-11-04, see also TEST-LOG.md in this directory)

- `download.py info` on video 138's reel: resolves, lists the quality
  actually offered ([1080p] only for that reel), no re-download.
- `probe` + `verify` on video 138's file: hash matches the Part A record.
- `bulk` error path on a bogus reel ID: FAILED logged, no crash, no file
  claimed. Bulk success shares the tested `do_download` path; first real
  bulk run should be observed and its log checked.
- `watch.py --reuse` on video 138's already-tracked files: 783 frames
  extracted at source 30 fps, `fps60_claim: false`, counts match the
  tracking run exactly (pose 783/783, face 0/783, hands 783/783,
  body_params 783/783). No re-download, no re-track for this test.
- `download.py sites`: 1,754 extractors; all six named families present.
- Not yet tested end-to-end on a fresh 60 fps source (no 60 fps source
  file on hand at test time): the fps>=60 branch records `fps60_claim:
  true` and extracts at 60, but that branch awaits a real 60 fps clip
  before it is claimed proven. The 300-frame synthetic 60 fps extraction
  proof from the deep-research job (5 s at 60 fps) is the supporting
  evidence for the extraction step itself.

## What mdown is not

- Not FDown, not affiliated with FDown or Meta. It adapts FDown's public
  resolver method in our own code (Jay's 2026-11-04 correction); it does
  not copy FDown's branding, design, articles, or service, and it does
  not call FDown's service.
- Not a private-video tool. Not a login/paywall/DRM bypass.
  Authenticated mode is Jay's OWN signed-in session on public reels his
  account can already see — it does not log in as anyone else, does not
  touch private videos, and stores no password.
- Not a claim that tracking CSVs are playable clips — clips are a
  separate retarget step, judged on a model before they count.
