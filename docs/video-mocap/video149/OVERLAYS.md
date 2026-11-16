# Video 149 — face overlay (JOB 1, private only, nothing pushed)

Source: `v149-h264.mp4` (H.264 working copy — OpenCV reads 0 frames from the
AV1 original `v149.mp4` on this VM; tracking also ran on the H.264 copy).
1080×1920, 30 fps, 231 frames. Overlay = original footage + 478-point face
mesh (cyan dots) + pose skeleton (green/red) + hand dots (magenta where a
hand is tracked) + label bar. Script: `~/workspace/video-mocap/make_overlays_job1.py`.
Stills are the exact same drawn frames as the video.

- Video (NEW): `overlays/v149_face_overlay.mp4` — 19,505,296 B, 231 frames,
  7.700 s, 1080×1920, mpeg4, 30 fps, label
  "VIDEO 149 - FACE - TALKING / SMILING".
- Picture set (in `overlays/`):
  - `v149_overlay_f0008.png` (2,268,823 B) — max brow raise: browInnerUp
    0.9087, the clip maximum, frame 8, early talking.
  - `v149_overlay_f0148.png` (2,216,871 B) — talking frame; mouthPucker
    0.2191, the clip maximum — low, confirming this is NOT a pout clip.
  - `v149_overlay_f0204.png` (2,188,901 B) — talking jaw peak: jawOpen 0.5982,
    the clip maximum, frame 204.
  - `v149_overlay_f0230.png` (2,174,036 B) — smile peak: mouthSmileLeft
    0.8868, the clip maximum, frame 230 (smileRight max 0.8881 at frame 223).
- Track counts (231 rows each): pose 231/231 flagged detected, face mesh
  231/231, face blendshapes 231/231, hands 74/231 (all single-hand, mostly
  near the chest).
- Limits: talking/smiling face clip, not a body clip. Below-shoulder pose
  landmarks are extrapolations on this close-up (hip/knee visibility 0/231
  at ≥0.5) — no body widths from this clip. No tongue channel in this tracker;
  the tongue is not drawn or tracked.
