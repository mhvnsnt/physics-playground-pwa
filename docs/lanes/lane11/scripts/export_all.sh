#!/bin/bash
# Lane 11: export phone GLB (NLA-stashed clips) + verify, one character at a time.
# Usage: export_all.sh <char_dir>   (char_dir contains <name>_work.blend + config.json)
# Must be run with only one Blender job at a time.
set -e
cd ~/workspace
BL=~/workspace/blender/blender-5.2.0-linux-x64/blender
D="$1"
CFG="$D/config.json"
WORK=$(ls "$D"/*_work.blend | head -1)
echo "EXPORT $D work=$WORK"
$BL -b -t 1 --factory-startup -noaudio --python lane11-work/scripts/build_set.py -- \
  "$WORK" "$WORK" "$D" "$CFG" export 2>&1 | grep -E 'EXPORT_DONE|Error|Traceback' || true
GLB="$D/$(python3 -c "import json;print(json.load(open('$CFG'))['glb_name'])")"
python3 lane11-work/scripts/verify_glb.py "$GLB" "$D/glb_verify.json"
ls -la "$GLB"
