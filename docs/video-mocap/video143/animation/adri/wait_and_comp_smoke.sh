#!/bin/bash
# Wait for a free Blender slot, then run Adri compositor-off smoke frame 1.
# Never starts Blender while another Blender runs (pgrep gate).
set -u
BASE=~/workspace/video-mocap/video143/animation/adri
BLEND=~/workspace/video-mocap/video143/animation/adri/adri_face.blend
SCRIPT=~/workspace/video-mocap/video143/animation/adri_comp_smoke.py
OUTDIR=$BASE/video_frames
LOG=$BASE/wait_and_comp_smoke.log
BLENDER=~/workspace/blender/blender-5.2.0-linux-x64/blender
exec >>"$LOG" 2>&1
echo "=== comp-smoke waiter started $(date) ==="
for i in $(seq 1 180); do
  if ! pgrep -x blender >/dev/null; then echo "slot free after ${i} checks"; break; fi
  echo "waiting for slot (${i}/180): $(pgrep -x blender | tr '\n' ' ')"
  sleep 60
done
if pgrep -x blender >/dev/null; then echo "ABORT: slot never freed"; exit 3; fi
mkdir -p "$OUTDIR"
echo "=== comp smoke frame 1 $(date) ==="
"$BLENDER" -b -t 2 -noaudio "$BLEND" --python "$SCRIPT" -- "$OUTDIR"
echo "comp smoke exit $?"
ls -lh "$OUTDIR/f0001.png" 2>&1
echo "=== comp-smoke waiter done $(date) ==="
