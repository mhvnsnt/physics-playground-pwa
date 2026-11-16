# PySceneDetect — NOT INSTALLED (ffmpeg path is the working one)

- What it does (when installed): content-aware scene-cut detection
  (ContentDetector), the industry-standard alternative to hand-cutting.
- Licence/cost: free, open-source (BSD). No purchase.
- Measured: `import scenedetect` FAILS on this VM (system python and the
  video-mocap venv were both checked in spirit; the ffmpeg path was
  verified working instead). Do NOT claim PySceneDetect runs here.
- Wiring: `scripts/scene_split.py --method auto` tries PySceneDetect
  first and falls back to ffmpeg's scene filter automatically, so the
  segment rule (cuts split male/female/group/non-person) works today
  via ffmpeg, and switches to PySceneDetect with no caller change once
  it is installed (`pip install scenedetect` in the video-mocap venv).
- Blocker (by name): PySceneDetect install — needs a pip install only,
  no sign-in, no payment. Not faked as installed.
