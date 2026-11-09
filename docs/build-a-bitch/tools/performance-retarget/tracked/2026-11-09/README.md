# Tracked reels — 2026-11-09 batch

Raw MediaPipe tracking output for the two Facebook reels the owner sent on
2026-11-09 (share links `1FurLux3UQ` and `1Hm8KVaqsm`). Full acquisition
record: `tools/video-downloader/FB-DOWNLOADER-LOG.md` (2026-11-09 entry).
Source video files stay in the workspace, never in the repo:
`~/workspace/_fb-reels-2-20261109/videos/`.

Tracking shapes match the established pipeline output: per reel a
`*_pose.npz` (`image`/`world` 33-landmark arrays + `present` + `fps`),
`*_face.npz` (478 landmarks + 52 ARKit blendshapes + `present`), and
`*_hands.npz` (2×21 landmarks + `present`), plus a
`*_tracking_summary.json` with detection rates and range stats.

## Reel A — 1057776333934361 (ANN Contortion Art)

- Canonical: https://www.facebook.com/reel/1057776333934361 — posted 2026-10-31.
- Source file: `reelA_1057776333934361.mp4` — VP9, 1080×1920, 30 fps,
  11.435 s, 2,742,765 B, AAC audio. SHA-256
  `72f47b7a41eb5177506e5d7748569727967a772c6a3738ce1b16ed9b41ee7fba`.
- Content: full-body contortion — a standing one-hand / one-leg backbend
  balance on a mat, holding the raised foot overhead; head hangs down
  throughout (verified from extracted frames).
- Tracking (343 frames @ 30 fps): pose 343/343, hands 343/343,
  face 0/343 — honest zero, the face is down-turned and small in frame.
- Suits: BODY layer. An extreme-flexibility balance pose source for the
  body-gait / full-body performance library (flexibility reference, not a
  gait). Face channels are a named gap for this reel — nothing to retarget
  there.

## Reel B — 1103774702571620 (D'LAI reaction duet)

- Canonical: https://www.facebook.com/reel/1103774702571620 — posted 2026-11-08.
- Source file: `reelB_1103774702571620.mp4` — AV1, 1440×2560, 30 fps,
  48.467 s, 20,427,683 B, AAC audio. SHA-256
  `30d586c4fc992dc1dcc20d6008acce8d6ff3e8f6fd03982acb51c97884f683a0`.
  OpenCV cannot decode AV1 on this VM, so tracking ran on a 540×960 H.264
  working copy (`reelB_1103774702571620_h264.mp4`, 6,416,526 B, SHA-256
  `9787327f33afd524178f0443a21c95f92568b36653200f9fe0bb56993f4c6f1a`) —
  the tracker's internal downscale is ≤960 px high anyway; the full-res
  AV1 stays the archival file.
- Content: reaction duet. A woman with long braids ("CIAO" overlay)
  performs extreme mouth/jaw-opening close-up tricks; the reel cuts to
  D'LAI reacting (hand on cheek, pained-amused expressions, spoken
  commentary). Two subjects alternate — the tracker follows whoever is on
  screen, so pose/hands coverage is per-shot, not per-person.
- Tracking (1454 frames @ 30 fps): pose 99.8%, face 96.2%, hands 50.0%.
  Face is the payload: `jawOpen` blendshape max 0.658 / p95 0.397,
  `mouthSmileLeft/Right` max ~0.95 — real measured wide-jaw and grin data.
- Suits: FACE layer (face-hand pipeline). The jaw-open series is source
  data for the wide-opening / mouth-stretch work — the same family as the
  Katyana cheek-pull performance (examples/katyana-adri/), at larger jaw
  excursions than that reel reaches.
