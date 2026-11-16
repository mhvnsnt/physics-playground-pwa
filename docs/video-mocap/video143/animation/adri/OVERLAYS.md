# Video 143 — Adri face clip — picture set note (JOB 1, item 6)

Rule for this item: do NOT render `adri_face_test.mp4` (a separate job owns
that render). Only add a picture set if not already present, and add the
max-pucker still (~frame 443) only if it can be rendered as a single still
cheaply without disturbing the running video render.

## What already exists — no new stills added for neutral / jaw-open
- `test2/f0001.png` (924,252 B) — neutral, frame 1. Also present in `test/`.
- `test2/f0368.png` (924,252 B) — jaw-open, frame 368 (source jawOpen maximum
  is 0.8706 at frame 367, so frame 368 is the jaw-open still). Also in `test/`.
- Source-track maxima for reference (v143 blendshapes, 457 frames): jawOpen
  max 0.8706 at frame 367; mouthPucker max 0.9842 at frame 442 (frames 440–446
  all ≥0.9835 — the end-of-clip pout).

## Max-pucker still (~frame 442–443) — SKIPPED, with reason
- When this job checked, the separate Adri video render was NOT running any
  more: its Blender run aborted (exit 134, `libEGL.so.1` missing) at
  22:54 UTC, produced 0 frames in `video_frames/`, and its ffmpeg assembly
  failed (exit 234) — so no `adri_face_test.mp4` exists. That failure belongs
  to the separate render job, not this job, and this job did not re-render it.
- A single Blender still would go through the same failing path (same blend,
  same low-memory script, same missing libEGL), and another Blender job
  (Qhala proof stills) was running on the same machine at check time. So the
  max-pucker still was skipped rather than fighting the running job or
  repeating a known-failing render.
- Next step for the parent job: fix the libEGL Blender failure in the render
  job, then frame ~442 (mouthPucker 0.9842) can be taken from its frames.
  Nothing was faked in the meantime: no pucker still is claimed here.
