# Video 899 — Index Update

## Source
- Share: https://www.facebook.com/share/r/1DXxssbZDc/
- Canonical: https://www.facebook.com/reel/1412515050357148
- Reel ID: 1412515050357148
- Uploader: Yeahimtyeshae (profile 61574856196124)
- File: v899.mp4 — 3,981,151 B, SHA256 482b7df281040fc50f428e830b05bca31a9bb94f05632dadfbc718f250a87f88
- Format: H.264, 720×1280 portrait, 30 fps, AAC, 450 frames, 15.000 s
- Duplicate check: clean (share code + reel ID, 0 hits in MASTER-INDEX + INDEX-UPDATE/FAILED files)
- Download: RECOVERED 2026-11-08 ~04:51 UTC via GetFVid (HD 720p MP4) — the reel
  had FAILED every yt-dlp form + gallery-dl + the Yeahimtyeshae grid pull
  (not in the partial 10-reel grid). See FAILED.md for the full failure history.

## Content (watched)
One woman (Yeahimtyeshae), long dark hair, pink/white checkered outfit, dancing
alone indoors against a white door, "Yeahimtyeshae" watermark. One take, no cuts.
She holds a one-leg-braced-high pose (leg up against the door) for most of the
clip with hip sway, turns back to camera near the end, arms up, twerking.
This is a mocap clip — a hip/leg dance move.

## Mocap (v3 pipeline, 2026-11-08)
- Frames: 450, one segment [0, 449]
- Pose 364/450, face 0/450, hands 159/450
- Gate: FAIL — pose ok-rate 0.357 < 0.60 (only fail reason)
- Viewer (60 Hz, 450/450 decoded): PASS — but vacuous (almost nothing drawn)
- Overlay: v899_overlay_v2.mp4 — 14,160,079 B, SHA256 88ff618dccb04ec384a8024480ca594f976c52042bfd67b6916b0765a60fe5a5, 450f, 30 fps, 720×1280, 15.000 s
- Verdict: FAIL / PASS — honestly THIN. NOT a retarget source as-is. RTMW candidate
  (same family as 902/2111/890/894/895/507).
- Face: 0/450 in the main run; face-crop recovery died twice under VM load —
  background retry waiter running (recover_waiter.sh / recover_retry.log);
  if faces are recovered, overlay + gate + viewer refresh automatically and the
  ROLLOUT file gets an appended section.
- Full numbers: ROLLOUT-899-2026-11-07.md
