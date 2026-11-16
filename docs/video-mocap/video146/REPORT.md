# Video 146 — deeper mocap report (RECOVERED via FDown browser download)

- Share link (verbatim, as sent): https://www.facebook.com/share/r/1CdChVfCMq/
- Canonical reel: https://www.facebook.com/reel/1071891122560675
- Owner/caption: **unknown** — FDown gave duration/quality only; no metadata was
  returned, and none is invented.
- File: `v146.mp4` — 4,719,430 B, H.264, 720×1280, 30 fps, 40.767 s, 1,223 frames,
  SHA-256 `73927c9b93b8dfec2cb4abd2b7f25ea47a9e4168de798917149c2c44b9a4a2ef`
  (verified with ffprobe + sha256sum before tracking; no H.264 working copy
  needed, the file is already H.264).
- History: yt-dlp failed on share + reel + mobile-watch forms with
  `[facebook] 1071891122560675: Cannot parse data` (see RECOVERED.md, which
  keeps the original failure text). Recovered 2026-11-04 via FDown.vn's public
  link box in the live browser (no login, no private-video tool, nothing
  shared). This file was NOT re-downloaded for tracking.
- Tracker: `track146.py`, adapted from track142.py (MediaPipe Tasks API,
  video-mocap venv, `LD_LIBRARY_PATH=video-mocap/lib`). Every frame at 30 fps.

## Content (frame checks: frames 0, 300, 600, 900, 1222)

**Group video — pose/face tracks are lead-subject-only, as with group video 4;
no second-subject track is claimed.** Two women standing side by side against
a bright red wall on a wood-look floor, in strapless tops and briefs, posing
and swaying for the camera (frame 0: both full-body, frontal). The video then
cuts to a rear view of one woman (frame 300: back view, hands at the waist,
top clasp visible), and the later portion is dominated by extreme eye/skin
close-ups (frames 600, 900, 1222: single eye or skin filling the frame, out
of focus in places). That cut structure explains the detection counts below:
full-body segments track well; close-up segments cannot carry a body pose.
Clothed throughout. No poke, press, or contact appears anywhere in the
checked frames — **this video teaches no dent or press timing and must not
be used for belly-poke parameters.**

## Tracks (1,223 rows each, header included in the counts below as rows)

| Track | Detected | Notes |
|---|---|---|
| Pose, 33 landmarks (`v146_pose.csv`) | 667/1,223 | Gaps are the close-up segments, not errors |
| Face mesh, 478 landmarks (`v146_face_mesh.csv`) | 25/1,223 | Clustered frames 176–191, 200, 218–219, 277, 288, 291, 299, 421, 618; nothing filled in elsewhere |
| Face blendshapes, 52 categories (`v146_face_blendshapes.csv`) | 25/1,223 | Same frames as face mesh |
| Eyes/lips derived table (`v146_eyes_lips.csv`) | 25/1,223 | Blink/gaze values only on those 25 frames |
| Hands, 2×21 (`v146_hands.csv`) | 274/1,223 | 209 frames with 2 hands, 65 with 1 hand |
| Silhouette + body parameters (`v146_body_params.csv`) | 1,223 rows | See below; mask rows only where segmentation passed |

Face detail (25 frames only — do not generalise to the whole clip):
eye-open median L 0.3128 / R 0.2029, mouth-pucker median 0.1875 / max 0.738
(a single expressive moment, not a sustained pucker), jaw-open median 0.0041 /
max 0.3993, blink events L 3 / R 2 (blendshape threshold 0.5, on a 25-frame
sample — a count of events in the sample, not a blink rate for the clip).
Gaze is a 2D iris-geometry estimate only, on those frames.

## Body parameters — honesty rules apply

All widths are normalised (pose) or pixel (silhouette) units. **No cm, no
tape measurements, no 3D depth.** Circumferences are π × silhouette row
width, pixels only, ESTIMATES FROM 2D SILHOUETTE.

- Upright filter (visibility ≥0.5 both shoulders + hips, coords 0–1,
  shoulder–hip centre distance ≥0.15, shoulder width ≥0.08, hip width ≥0.05):
  **363/1,223 pass.** Medians on the passing subset: shoulder width 0.5468
  normalised (range 0.0858–0.7712 — wide because the subset mixes frontal
  full-body, rear-view, and partial frames; extremes are framing/mis-assigned
  frames, not measurements), hip width 0.2629 (range 0.0562–0.4525),
  hip centre cx 0.5412 / cy 0.8141 (ranges span the frame — the subset is
  not one stable pose). Torso-lean median −172.4° is a **formula artefact**:
  the lean formula assumes a frontal upright subject, and rear-view frames
  invert it — it is NOT INTERPRETABLE here and must not be quoted as a lean.
- Horizontal-adapted filter (same visibility + centre distance, no upright
  orientation assumption): 440/1,223 pass.
- Silhouette row-width medians (pixels, 720 px wide frame; row widths at
  landmark rows, NOT anatomical widths — the subject is diagonal to the
  frame in places and the mask spans the lead subject only where it is
  segmented): shoulder 664.5 px, hip 524.0 px, waist 514.5 px, chest 592.0 px,
  thigh 577.0 px, calf 440.5 px. Circumference estimates (π × row width,
  pixels only): shoulder ≈2,087 px, hip ≈1,646 px, waist ≈1,616 px,
  chest ≈1,860 px.
- Knees: left knee ≥0.5 visible on 169/1,223 frames, right knee on 112/1,223
  (legs leave frame in the close-up segments).
- Thigh gap: **NOT MEASURABLE as a single person's frontal thigh gap.**
  109 mask rows carry a gap value (median 141 px), but they come from mixed
  frontal/rear/partial segments of a group video, not a stable frontal
  two-leg view of one person — do not quote 141 px as a thigh gap.
- Buttocks: visible in rear view, clothed (frame 300 segment); lobe forms
  visible, but no 3D depth is claimed and no separation measurement is made
  from a clothed rear view.
- Jiggle PROXIES only (15-frame rolling-median detrend, upright subset):
  hip-width SD 0.0388, shoulder-width SD 0.0469, hip-centre y SD 0.0352.
  These are **motion/cut-dominated** (full-body ↔ close-up cuts and
  mis-assigned frames inflate them) — do NOT use them as tissue jiggle.
  Tissue displacement was NOT MEASURED.

## Blender / gameplay lesson (only what is visible)

- A two-person posing/sway reference: frontal full-body posing, a rear-view
  posing segment, and hand-at-waist placement — usable as posing reference
  for a standing idle/posing layer (lead subject only).
- The close-up segment teaches nothing for body motion; its only usable
  output is the 25-frame face sample above.
- **Not** a walk, dance, stretch, or sway reference for locomotion, and
  **not** a poke/contact reference. Any clip from this video must be
  labelled LEAD-SUBJECT-ONLY / GROUP, and its face layer is limited to the
  25 detected frames.

## Files

- `v146.mp4`, `track146.py`, `v146_pose.csv`, `v146_face_mesh.csv`,
  `v146_face_blendshapes.csv`, `v146_eyes_lips.csv`, `v146_hands.csv`,
  `v146_body_params.csv`, `video146_motion_notes.json`, `frames/check_1–5.jpg`,
  `RECOVERED.md` (replaces FAILED.md; original failure text preserved inside).
- Model task files (`face_landmarker.task`, `hand_landmarker.task`,
  `selfie_segmenter.tflite`) are tracker inputs copied from video 142's folder.
- No retarget claimed: tracking CSVs are not playable clips. No cm
  measurements, no ARKit/Rokoko claims, nothing pushed to any repo.
