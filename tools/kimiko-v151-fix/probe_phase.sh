#!/bin/bash
# Phase 0 — probe both blends (runs under BLENDER-LOCK via wait_free.sh).
set -u
BL=~/workspace/blender/blender-5.2.0-linux-x64/blender
W=~/workspace/kimiko-v151-fix
echo "PROBE v151 blend..."
"$BL" --background ~/workspace/models-do-top15/out/v151-kiriko.blend \
  --python "$W/probe_v151.py" -- --out "$W/probe_v151_blend.json" 2>&1 | tail -2
echo "PROBE original blend..."
"$BL" --background "/home/hatch/workspace/real-model-demo-v2/_kiriko/Kiriko blacked/Kiriko Blacked.blend" \
  --python "$W/probe_v151.py" -- --out "$W/probe_original.json" 2>&1 | tail -2
echo "PROBE_PHASE_DONE"
ls -la "$W"/probe_*.json
