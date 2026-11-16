# Video 147 — face overlay (JOB 1, private only, nothing pushed)

Source: `v147-h264.mp4` (H.264 working copy — OpenCV reads 0 frames from the
AV1 original `v147.mp4` on this VM; tracking also ran on the H.264 copy).
720×1280, 30 fps, 173 frames. Overlay = original footage + 478-point face mesh
(cyan dots) + pose skeleton (green/red) + hand dots (magenta where a hand is
tracked) + label bar. Script: `~/workspace/video-mocap/make_overlays_job1.py`.
Stills are the exact same drawn frames as the video.

- Video (NEW): `overlays/v147_face_overlay.mp4` — 12,199,551 B, 173 frames,
  5.767 s, 720×1280, mpeg4, 30 fps, label
  "VIDEO 147 - FACE - HELD CLOSED-MOUTH POUT".
- Picture set (in `overlays/`):
  - `v147_overlay_f0030.png` (1,350,491 B) — early held pout.
  - `v147_overlay_f0062.png` (1,284,233 B) — hand briefly in frame (hand
    frames 62–69); the held pout continues.
  - `v147_overlay_f0108.png` (1,051,828 B) — max pucker: mouthPucker 0.7651,
    the clip maximum, frame 108.
  - `v147_overlay_f0150.png` (969,359 B) — max brow raise: browInnerUp 0.9071,
    the clip maximum, frame 150, pout still held.
- Track counts (173 rows each): pose 173/173 flagged detected, face mesh
  173/173, face blendshapes 173/173, hands 16/173 (all single-hand frames).
- Limits: held CLOSED-mouth pout — jawOpen median 0.0167, max only 0.0539
  (frame 136), so this is not a jaw-open clip. The tongue is visible/out in
  the footage but there is NO tongue channel in this tracker, so the tongue
  is not drawn or tracked. Below-shoulder pose landmarks on this close-up are
  extrapolations, not body measurements; hands are out of frame except
  16 frames.
