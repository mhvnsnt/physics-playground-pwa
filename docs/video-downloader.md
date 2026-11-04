# Physique Lab Video Downloader — wired up, tested

**Clear name: Physique Lab Video Downloader.** That name is used in the
CLI help, this doc, the tool README, and the served lab title.

## Honest status first

No — it was NOT done yesterday. Yesterday's video downloader / motion
watcher was research / design / plan only: audit found the watcher 0%
wired, no watcher code written to a repo, only a proposed
`tools/video-watcher/` design with yt-dlp + ffmpeg and the
`physique-lab.physics-notes/1` schema. This job finishes it as
`tools/video-downloader/` (checked first: no `tools/video-watcher/` or
`tools/video-downloader/` existed in the repo, so nothing is duplicated).

## What it is (our own version, original code)

FDown's public pattern only — paste a link, resolve the canonical page,
list HD/SD formats, download an MP4 — studied as a pattern, NOT copied.
No FDown code, no FDown service. Implementation is original Python on
yt-dlp 2026.10.26 + ffmpeg/ffprobe 8.1.2.

- `tools/video-downloader/download.py` — CLI: `info`, `download`,
  `probe`, `notes`
- `tools/video-downloader/README.md` — usage, requirements, limits
- `lab/lab-videodownloader.js` — served lab, titled
  "Physique Lab Video Downloader", registered last in `Lab.order`
- `index.html` — loads the lab script after `lab-showcase.js`
- `sw.js` — cache `physics-playground-v26` → `v27`, lab file added

Limits, stated in the lab itself: a browser page cannot run yt-dlp, so
the served lab does NOT download Facebook directly. Real downloads run
with the CLI; the lab plays a locally downloaded MP4 and makes a notes
JSON scaffold. No login / paywall / DRM / private-content bypass.
Public links only; gated links stop with an error. Downloaded media
files are kept OUT of the repo (local work directory only).

Motion notes (`physique-lab.physics-notes/1`): duration, size, fps,
resolution, codec, frame count, and real ffmpeg scene-change times.
Pose landmarks are NOT invented — notes say `pose_tracking:
"pending-mediapipe"` until a pose tracker runs (MediaPipe is not
installed on this VM).

## Test results — 5 Facebook reels Jay sent 2026-11-03 (all PASS)

All 5 downloaded publicly with yt-dlp (the browser's "no Download
control" failure was the browser route, not the file). Files live
locally only in `~/workspace/video-mocap/` — NOT pushed.

| # | Study | Canonical reel | Owner | Duration | Size | Resolution / fps |
|---|-------|---------------|-------|----------|------|------------------|
| 1 | Spine stretch: forward bend + backward arch | facebook.com/reel/28926721340333884 | Tasha Philips | 28.77 s | 9,923,567 B (9.5 MiB) | 1080×1920, 30 fps |
| 2 | Hip / glute jiggle, front view | facebook.com/reel/28873707832282597 | makyia00 (Real M.) | 12.61 s | 5,043,757 B (4.9 MiB) | 1440×2560, 30 fps |
| 3 | Dance jiggle / mocap | facebook.com/reel/1771480213931507 | Calypsodreamsss | 8.64 s | 2,565,245 B (2.5 MiB) | 1080×1920, 30 fps |
| 4 | Group dance jiggle + glute | facebook.com/reel/1488115353190514 | Step From Anywhere | 20.00 s | 10,365,312 B (9.9 MiB) | 1080×1920, 30 fps |
| 5 | Hip opening exercise | facebook.com/reel/1011471464799521 | Aida Ortiz | 75.94 s | 17,908,234 B (18 MiB) | 1080×1920, ~30 fps (2997/100) |

Local files: `spine-stretch-tasha.mp4`, `hip-glute-front-makyia.mp4`,
`mocap-jiggle-calypso.mp4`, `group-dance-step.mp4`,
`hip-openers-aida.mp4`. CLI `probe` + `notes` were run on all 5;
`download` was proven end-to-end on reel 1 earlier (9.5 MB) and the
other 4 were downloaded with the same yt-dlp route.

## Still not done

- Pose landmarks / full mocap tracks for these 5 reels: pending a pose
  tracker (MediaPipe) — notes are a timing scaffold only, not a track.
- Retargeting these motions onto a specific model: not done in this job.
- Phone live test of the new lab: not done (deployable build first,
  per Jay's sequence).
- The served lab's download step is CLI-only by browser design — that
  is a limit of the web, not a missing file.

## mdown — the general successor (2026-11-04)

mdown lives in `tools/mdown/` (download.py, watch.py, track.py, README.md,
TEST-LOG.md). It is our own reverse-engineered-as-pattern successor to this
downloader: the same FDown-style user flow (one link or bulk list → resolve →
list qualities → download MP4/audio → verify → log), generalised to YouTube,
TikTok, Facebook, Instagram, Twitter/X, Reddit and anywhere else yt-dlp
carries an extractor, with the 60 Hz video-viewing chain wired in
(download → frame extraction at min(source fps, 60) → MediaPipe pose/face/
hands/silhouette tracking → motion-notes JSON + CSVs). Pattern only: no
FDown code, HTML, assets, branding or service copied; public videos only,
no private-video route, no login/paywall/DRM bypass. Honest limits from
its TEST-LOG.md still stand: multi-site download-level proof and a true
60 fps end-to-end run await fresh public tests; a 30 fps source is never
claimed as 60 fps.
