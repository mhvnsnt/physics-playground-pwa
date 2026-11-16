# ffmpeg 8.1.2

- What it does: video probing, H.264 normalisation (AV1 originals return
  0 frames in OpenCV here, so AV1 -> H.264 working copies are mandatory),
  frame extraction, scene detection, video assembly.
- Licence/cost: free, open-source (LGPL/GPL). No purchase.
- Measured: `ffmpeg version 8.1.2`.
- Wiring: `scripts/scene_split.py` uses ffmpeg's own `select='gt(scene,0.4)'`
  filter as its working path (proven on video 153: zero scene changes on a
  continuous take); `scripts/download_route.py` verifies every download
  with ffprobe before accepting it.
- Run: see each script's `--help`.
- Before/after: before = AV1 files tracked directly and silently yielding
  0 frames; after = every download ffprobe-verified, AV1 always copied to
  H.264 first (rule recorded from the 138/153 jobs, not re-derived here).
