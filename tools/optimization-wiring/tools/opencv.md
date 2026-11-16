# OpenCV 5.0.0

- What it does: frame reading for the MediaPipe tracker; frame checks.
- Licence/cost: free, open-source (Apache 2.0). No purchase.
- Measured: 5.0.0 on system python3; 4.11.0 in the video-mocap venv
  (the venv is what the tracker actually runs under — the 5.0.0 system
  figure is not the tracker version).
- Known limit: reads 0 frames from AV1 originals on this VM (hence the
  mandatory H.264 working copies) and reads VP9 directly.
- Wiring: no change — the H.264-copy rule in ffmpeg.md and the
  ffprobe verification in download_route.py are the fix, applied at the
  pipeline level rather than inside OpenCV.
