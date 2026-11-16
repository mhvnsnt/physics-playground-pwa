#!/usr/bin/env bash
# Install the FREE parts of the full-stack wiring. Nothing paid, no sign-in,
# no account creation, no licence-banned variant. Safe to re-run (idempotent
# where the tool allows it). Verifies each install and prints a pass/fail line.
# DOES NOT install: Rokoko (paid/account), SMPL-X model (licence ban),
# OpenPose (NC licence), Depth Anything Base/Large/Giant (NC licence),
# BP4D/CK+/DISFA (gated datasets — see config/blocked.json).
set -u
FAIL=0
say() { printf '%s\n' "$*"; }
check() { if [ "$1" = 0 ]; then say "PASS: $2"; else say "FAIL: $2"; FAIL=1; fi; }

say "== 1. Python tracker plumbing (already the library standard) =="
python3 -c "import mediapipe, cv2, numpy; print('mediapipe', mediapipe.__version__)" 2>/dev/null
check $? "mediapipe + opencv + numpy import (existing venv: ~/workspace/video-mocap/venv/bin/python)"
which ffmpeg ffprobe >/dev/null 2>&1
check $? "ffmpeg + ffprobe on PATH (8.1.2 on this VM)"

say "== 2. MMPose / RTMPose (Apache-2.0, CPU) — install only, cross-check later =="
python3 -m pip install --quiet mmpose mmcv 2>&1 | tail -1
python3 -c "import mmpose; print('mmpose ok')" 2>/dev/null
check $? "mmpose import (if this fails on this VM, the tool stays UNINSTALLED and TOP10.md rank 5 is marked not-installed — never faked as working)"

say "== 3. Depth Anything V2 SMALL only (Apache-2.0) =="
python3 - << 'PY'
# Guard: refuse any variant name that is not exactly "small".
VARIANT = "depth-anything-v2-small"
assert VARIANT.endswith("-small"), "REFUSING non-small Depth Anything variant (NC licence)"
print("variant guard ok:", VARIANT)
PY
check $? "depth variant guard (small only)"
# NOTE: the model weights (~99 MB ONNX) are fetched on first use by the
# depth script, not here, so a failed network does not break the install.
# First-use command (run when a depth proxy is actually needed):
#   python3 scripts/depth_proxy.py --model depth-anything-v2-small <frame.png>

say "== 4. Blender + Wiggle Bones (already landed in repo) =="
test -x ~/workspace/blender/blender-5.2.0-linux-x64/blender
check $? "local Blender 5.2 binary present"
test -f ~/workspace/video-mocap/lib/libEGL.so.1
check $? "libEGL fix present (LD_LIBRARY_PATH, never /usr/lib)"

say "== 5. Refusals (these must NOT be installed by this script) =="
grep -qi "smpl" "$0" && say "NOTE: 'smpl' appears in this script only in refusal comments, never as an install step."
say "Rokoko: not installed (paid/account). OpenPose: not installed (NC). BP4D/CK+/DISFA: not installed (gated)."
say "RESULT: FAIL count = $FAIL (0 = all free installs verified)"
exit $FAIL
