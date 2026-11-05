# Video 168 — face overlay (JOB 1, private only, nothing pushed)

Source: `v168.mp4` (VP9, 1080×1920, 30 fps, 431 frames). Overlay = original
footage + 478-point face mesh (cyan dots) + pose skeleton (green lines/red
dots, as in the video171 pattern) + hand dots (magenta, none here) + label bar.
Script: `~/workspace/video-mocap/make_overlays_job1.py`. Stills are the exact
same drawn frames as the video — stills are never presented as motion.

- Video (NEW): `overlays/v168_face_overlay.mp4` — 41,328,083 B, 431 frames,
  14.367 s, 1080×1920, mpeg4, 30 fps, label
  "VIDEO 168 - FACE - POUT + TONGUE-OUT (TONGUE NOT TRACKED)".
- Picture set (in `overlays/`):
  - `v168_overlay_f0035.png` (1,543,958 B) — early pout: mouthPucker 0.9794,
    the clip maximum, frame 35.
  - `v168_overlay_f0300.png` (1,836,286 B) — tongue-out segment mid-point
    (segment ~frames 257–336); tongue visible in footage, NOT drawn.
  - `v168_overlay_f0332.png` (1,874,045 B) — tongue-out peak: jawOpen 0.9088,
    the clip maximum, frame 332.
  - `v168_overlay_f0376.png` (1,834,521 B) — late smile: mouthSmileRight
    0.8914, the clip maximum, frame 376 (smileLeft max 0.7677 at frame 370).
- Track counts (431 rows each): pose 431/431 flagged detected, face mesh
  431/431, face blendshapes 431/431, hands 0/431 (hands out of frame — framing,
  not a tracking failure).
- Limits, stated plainly:
  - NO TONGUE CHANNEL exists in this tracker (verified: no `tongue*` blendshape
    category). The tongue is visible in the footage in the second half but is
    NOT drawn and NOT tracked — no tongue points were faked.
  - The pose skeleton on this head-and-shoulders close-up is NOT reliable
    below the head: below-shoulder landmarks are extrapolations (the shoulder
    line in the stills spans the cropped close-up, and hip visibility ≥0.5 is
    only 7/431 left, 5/431 right). Trust the face-mesh dots, not the pose
    lines below the head, on this clip. No body widths from this clip.
