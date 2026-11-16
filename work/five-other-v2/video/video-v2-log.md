# Video pipeline — v2 log (2026-11-02, this job)
Rebuilt from scratch in a fresh venv, same inputs, same outputs as v1 — so the pipeline is reproducible, not a one-off run.

- ffmpeg 8.1.2: synthetic video verified again — 60 fps, 2 s, 120 frames extracted (frames/frame001.png … frame120.png).
- yt-dlp 2026.10.26: version check only. No gated download attempted, no video downloaded here.
- MediaPipe: fresh venv at five-other-v2/video/venv, mediapipe 1.2.0 + opencv-python-headless + numpy. Needed one system library the VM was missing: libEGL.so.1 (installed via apt: libegl1, libgl1, libglib2.0-0). After that, pose_pipeline.py ran clean.
- v2 output (five-other-v2/video/physics-notes.json, schema physique-lab.physics-notes/1):
  - frames = 120, frames_with_pose = 0, motion_max = 1.827, motion_first = 0.0
  - still check (real-model-demo/still_14.png, a clay Astra render): landmark_count = 0
  - These numbers MATCH v1 exactly (120 / 0 / 1.827 / still 0). The pipeline works; it finds no person because there is no person in a synthetic test pattern or a clay model render. That is NOT a pose failure to hide — it is the expected result on those inputs.
- What is DONE: ffmpeg ingest, frame extraction in order, per-frame motion signal, MediaPipe Pose Landmarker (lite task file, on-device, no upload), physics-notes/1 export, yt-dlp version check.
- What is BLOCKED, plainly: a real-person pose has NEVER been verified. It needs a real video or photo of a real person from Jay. Synthetic video and Astra stills both give 0 poses, and that will stay 0 until a real-person input exists. No gated download will be used to get one.

## Exactly what Jay needs to send (one of these)
1. A video file of a real person moving (his own phone recording is fine) — sent as a file, not a gated social link; OR
2. A clear photo of a real person, full body, facing the camera; OR
3. A public, non-gated video link (no login, no share-password, no "cannot parse data" gate).
Once one of those arrives, the same pipeline runs unchanged: frames in order -> pose landmarks (33 points) -> physics-notes/1 -> reaction timing. Until then, do NOT claim pose tracking works on a person.
