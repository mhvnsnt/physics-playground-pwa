#!/bin/bash
# Wait for a free Blender slot (sibling job running at launch), then run
# ONE Adri smoke frame (scene frame 1) in the sibling-proven style:
# existing camera, Cycles CPU, 480x480, 24 samples, denoise, no world/light
# creation, plain environment (no EGL shim). Never starts Blender while
# another Blender runs: the pgrep check gates the launch.
set -u
BASE=~/workspace/video-mocap/video143/animation/adri
BLEND=~/workspace/video-mocap/video143/animation/adri/adri_face.blend
SCRIPT=~/workspace/video-mocap/video143/animation/adri_seq.py
OUTDIR=$BASE/video_frames
LOG=$BASE/wait_and_smoke.log
BLENDER=~/workspace/blender/blender-5.2.0-linux-x64/blender
exec >>"$LOG" 2>&1
echo "=== waiter started $(date) ==="
for i in $(seq 1 180); do
  if ! pgrep -x blender >/dev/null; then echo "slot free after ${i} checks"; break; fi
  echo "waiting for slot (${i}/180): $(pgrep -x blender | tr '\n' ' ')"
  sleep 60
done
if pgrep -x blender >/dev/null; then echo "ABORT: slot never freed"; exit 3; fi
mkdir -p "$OUTDIR"
echo "=== smoke frame 1 $(date) ==="
"$BLENDER" -b -t 2 -noaudio "$BLEND" --python "$SCRIPT" -- "$OUTDIR" 1 1 1 480 24
echo "smoke exit $?"
ls -lh "$OUTDIR/f0001.png" 2>&1
echo "=== waiter done $(date) ==="
