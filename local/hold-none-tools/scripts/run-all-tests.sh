#!/bin/sh
# run-all-tests.sh — run every test in this folder that can run on this VM.
# Blender and Unreal steps are NOT in here: they need Blender 5.2 / Unreal
# Editor 5.8, neither of which is on this VM (see test-log.md).
# Rapier test needs: npm install @dimforge/rapier3d-compat  (once, anywhere
# on NODE_PATH). Without it, that one test skips itself and the rest pass.
set -e
cd "$(dirname "$0")"
node --check glb-inspect.js
node --check shrink-glbs.js
node --check prototype-spring-jiggle.js
node --check prototype-touch-claim.js
node --check prototype-mocap-validate.js
node --check prototype-pipeline.js
node --check yarn-runner.js
node --check smart-objects.js
node --check mediapipe-pose-map.js
node --test prototypes.test.js yarn-smart-mediapipe.test.js rapier-drop.test.js
python3 blender/rigify-jiggle-setup.py --selftest
python3 blender/mhx-rig-check.py --selftest
python3 -m py_compile blender/*.py
echo "ALL LOCAL TESTS DONE (Blender/Unreal steps excluded — see test-log.md)"
