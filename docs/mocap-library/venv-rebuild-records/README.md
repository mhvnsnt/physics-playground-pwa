# Venv rebuild records (video-mocap)

The three venvs in ~/workspace/video-mocap were deleted during the 2026-11-15
land job because they are fully rebuildable from public PyPI packages — no
local wheels, no git installs, no private data (checked: `pip freeze` shows
only `==` pins; the only non-PyPI-looking pin is `torch==2.15.0+cpu` in
yolo-venv, the PyTorch CPU build — install it from the PyTorch CPU index if
plain pip fails).

Rebuild (from ~/workspace/video-mocap):
  python3 -m venv venv            # python 3.12.3, /usr/bin/python3.12
  venv/bin/pip install -r <this dir>/venv-requirements.txt
  python3 -m venv yolo-venv
  yolo-venv/bin/pip install -r <this dir>/yolo-venv-requirements.txt
  # if torch==2.15.0+cpu fails from PyPI:
  # yolo-venv/bin/pip install torch==2.15.0+cpu torchvision==0.29.2+cpu \
  #   --index-url https://download.pytorch.org/whl/cpu
  python3 -m venv .tracker-venv
  .tracker-venv/bin/pip install -r <this dir>/.tracker-venv-requirements.txt

Packages: venv 63 (general tracker env), yolo-venv 46 (ultralytics 8.4.203 +
torch 2.15.0+cpu + opencv), .tracker-venv 20 (mediapipe 1.2.2 +
opencv-headless 4.11).

Deleted: 2026-11-15, land job. Sizes freed: venv 894M, yolo-venv 1.5G,
.tracker-venv 527M (total ~2.9G).
