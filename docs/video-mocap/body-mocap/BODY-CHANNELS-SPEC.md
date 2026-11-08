# Body-Region Mocap Channels — Spec v1.0

Standing order (Jay, 2026-11-05): map the body the way the face is mapped —
breasts, buttocks, mons pubis, cleavage, hips and shape, oscillations, everything
possible — on every video link. This spec defines the channels.

## Honesty rules (non-negotiable, inherited from the face pipeline)

- **2D video only.** All values are pixels or normalised 0–1 frame units. NEVER cm,
  NEVER litres/kg, NEVER 3D depth, NEVER true tissue displacement.
- **Silhouette proxies.** The channels measure the VISIBLE silhouette (clothed or
  bare, whatever the video shows), never bare anatomy underneath clothing.
  When the body is clothed, the channel is the clothed silhouette — stated, not hidden.
- **Not-visible is recorded, never invented.** Occluded by clothing, angle, camera,
  or another person = empty value + `*_visible = 0`. Gaps are never interpolated.
- **Oscillation = proxy only.** Same method as the library's existing jiggle proxies
  (`v006_jiggle_volume.json`, video132 motion notes): 15-frame rolling-median
  detrend, residual SD = amplitude, dominant FFT 0.5–12 Hz = frequency.
  Labelled "oscillation proxy", never "tissue movement" or physics.
- **Width oscillation is motion-dominated.** Per video132's own note, mask row-width
  SDs are dominated by stretch/pose transitions, not jiggle. The PRIMARY jiggle
  signal is CENTROID motion (position), not width. Width series are reported for
  shape; oscillation stats come from centroids.
- **Segment rule.** Each cut = its own series, labelled male/female/group +
  per-motion for group; short non-person bits kept + labelled. Peaks are per segment.
- **Lead subject only** for group videos (single-pose tracker), stated per video.

## View determination (per frame, from pose landmarks)

- `front`: nose visible (v ≥ 0.5) AND both shoulders visible AND shoulder width
  ≥ 0.6 × hip width (facing camera).
- `back`: nose NOT visible AND both shoulders visible (back to camera).
- `side`: exactly one shoulder visible, or shoulder width < 0.35 × hip width.
- `unknown`: pose not detected, or landmarks below visibility thresholds.
- Breast channels are claimed only when view = front or side.
- Buttock channels are claimed only when view = back or side-rear (side + hip
  centre behind shoulder centre in frame x — rear half of the side profile).
- Mons pubis channels are claimed only when view = front AND hips + at least one
  knee visible AND lower body in frame.

## Per-frame channels (`vNNN_body_regions.csv`)

All positions normalised 0–1 (x / frame width, y / frame height) unless `_px`.
Empty string = not visible that frame.

| Channel | Definition |
|---|---|
| `frame`, `t` | Frame index, seconds (same as pose CSV) |
| `segment` | Segment id from segments.json (0 = whole clip if unsegmented) |
| `view` | front / back / side / unknown |
| `pose_detected`, `seg_detected` | 1/0 (same meaning as body_params CSV) |
| `chest_cx`, `chest_cy` | Mask centroid of chest band |
| `breast_L_cx`, `breast_L_cy`, `breast_R_cx`, `breast_R_cy` | Mask-pixel centroids of left/right halves of chest band (split by torso midline). Visible only when view = front/side. |
| `breast_L_w_px`, `breast_R_w_px` | Width of each half in px |
| `cleavage_gap_px` | Gap between the two halves' inner edges when the chest band splits into 2+ intervals, else 0. `cleavage_visible` = 1 only when a real gap (>3 px) is measured in front view. |
| `breast_visible` | 1/0 |
| `buttock_L_cx`, `buttock_L_cy`, `buttock_R_cx`, `buttock_R_cy` | Mask-pixel centroids of left/right halves of hip band. Claimed ONLY when view = back/side-rear. |
| `buttock_L_w_px`, `buttock_R_w_px` | Width of each half in px |
| `buttock_visible` | 1/0 |
| `hip_L_cx`, `hip_L_cy`, `hip_R_cx`, `hip_R_cy` | Same hip-band halves, claimed when view = front/side (the hip halves, not buttocks). |
| `hip_visible` | 1/0 |
| `mons_cx`, `mons_cy`, `mons_w_px` | Centroid + width of mons band (hip row to hip + 0.25 × hip-to-knee). Front view only. |
| `mons_visible` | 1/0 |
| `hip_cx`, `hip_cy` | Hip centre from pose landmarks (copied from pose CSV for convenience) |
| `torso_lean_deg` | Shoulder–hip lean angle from pose CSV. KNOWN QUIRK: the tracker
  computes `atan2(sx−hx, sy−hy)` in image coordinates (y down), so an UPRIGHT
  torso reads ≈ ±180°, not 0° (video 333 note). Read it as deviation from
  180°, never as "leaning backward". Copied verbatim; do not "fix" it per video. |
| `shoulder_width_pose_norm`, `hip_width_pose_norm` | From pose CSV (shape) |

Bands (all y in px, from pose landmark rows):
- Chest band: shoulder_y + 0.35×(hip_y − shoulder_y) → shoulder_y + 0.65×(hip_y − shoulder_y).
- Hip band: hip_y − 0.08×torso_len → hip_y + 0.08×torso_len, torso_len = hip_y − shoulder_y.
- Mons band: hip_y → hip_y + 0.25×(knee_y − hip_y).
- Torso midline x at a band = midpoint of the shoulder midpoint and hip midpoint,
  interpolated by band centre y. Left/right = frame-left/right of the midline
  (subject's left/right is NOT claimed — frame left/right only, no mirror claim).

## Per-segment summary (added to `videoNNN_motion_notes.json` under `body_regions`)

For each region centroid series (breast L/R, buttock L/R, hip L/R, mons, hip centre,
chest centre), per segment:
- `n_visible`, `coverage` (visible / segment frames)
- `amp_norm`: residual SD after 15-frame rolling-median detrend (normalised units)
- `freq_hz`: dominant FFT frequency 0.5–12 Hz on the detrended series (runs ≥30 frames)
- `bursts`: count of oscillation bursts (detrended amplitude > 2× amp_norm sustained ≥8 frames), with peak frame + amplitude each
- `peak_disp_frame`, `peak_disp_norm`: largest detrended displacement and its frame
- `mean_cx`, `mean_cy`, `mean_w_px`: shape means over visible frames

If a channel has <30 visible frames in a segment, no `freq_hz` is reported
("insufficient visible frames", never a guessed frequency).

## First-second lock-on rule (live catch: video 454, 2026-11-05)

Video 454's opening is glitchy — pose detected only 23/30 in frames 0–29 and
face 0/30, while the rest of the clip is clean (535/547 pose). On screen that
reads as the skeleton flickering on/off and the face mesh popping in late.

Rule for EVERY video backfilled:
- Compare pose + face detection in frames 0–29 against the clip average:
  expected opening = clip detection rate × 30; drop = expected − actual.
- A drop of MORE THAN 3 frames in the opening = re-track the opening with a
  warm start: seed from the first stable frame (first frame where pose is
  detected AND the next 10 frames are all detected) and run a BACKWARD
  VIDEO-mode pass — feed frames to the landmarker in reverse order (seed
  frame first, then seed−1 … 0) with increasing timestamps, so the tracker
  seeds on a frame where it already works and follows the subject backward
  into the opening. Proven on video 454 (2026-11-05): backward VIDEO
  recovered 61/61 pose frames in 0–60, vs 53/61 forward-with-low-threshold
  and 46/61 IMAGE mode. IMAGE mode is the fallback ONLY when no stable frame
  exists in the first 120 frames.
- Rows merge ADD-ONLY: a re-tracked row replaces an original only where the
  original was not-detected and the re-track detected. A good detection is
  never overwritten. The sibling lockfix run (video454/lockfix/,
  track454_opening_fix.py + splice_opening.py) is the reference
  implementation: three variants compared, variant B spliced, f29→f30 seam
  verified (nose jump 0.0005).
- Record it: `vNNN_lockon_report.json` + `*.pre-lockon` backups of the
  replaced CSV rows. The check itself is `lockon_check.py`; the fix is
  `retrack_opening.py` (pose + face mesh + blendshapes + eyes/lips + hands).
  A video whose check reads FLAG-RETRACKED (re-track ran, no further gain)
  is DONE — do not re-track it again.
- NEVER fill in frames where the subject genuinely is not visible — if the
  re-track does not find the subject in a frame, that row stays
  not-detected. A re-track that finds nothing proves the opening really is
  empty; it does not get filled.

## Method note (what this is NOT)

- No MediaPipe pose landmark exists on the breast, buttock, or mons. These regions
  come from the selfie-segmentation mask split by pose-landmark geometry. They are
  region proxies, not landmark tracks.
- No cheek-puff-style blendshape exists for the body. The face pipeline's
  blendshape idea does not transfer; the transfer is the DISCIPLINE (named
  channels, per-frame values, peaks, coverage, visibility) — not the sensor.
- Nothing here estimates cup size, arousal, or any state beyond position/shape/
  oscillation of the visible silhouette.

## Files per video

- `vNNN_body_regions.csv` — per-frame channels above.
- `videoNNN_motion_notes.json` — gains a `body_regions` key (per-segment summaries).
- `vNNN_body_regions_overlay.mp4` — sample overlay (band boxes + centroids +
  view label) for verification; full overlays only where the batch already makes them.
- `vNNN_body_regions_summary.json` — machine-readable per-video summary (peaks, coverage).

## Backfill order

1. Top-100 pool first (strongest clips), then the rest of TRACKED with mp4 on disk.
2. TRACKED without mp4 on disk (82 at inventory) CANNOT be backfilled — owed:
   re-locate the video file or re-download (no guessed URLs, no dead-form retries).
3. FAILED stay FAILED (reel ID + exact error); route stays FDown browser / Jay upload.
