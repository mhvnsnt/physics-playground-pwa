#!/bin/bash
# Kiriko belly poke v4, version B full video: frames 1,3,...,61 (31 frames),
# one Blender process per frame. The blend carries a baked cloth cache,
# so each process reads its frame's true state instead of re-simulating.
cd /home/hatch/workspace/deformation-work/kiriko/v4 || exit 1
mkdir -p frames_b4
export V4_SAMPLES=32
BL=~/workspace/blender/blender-5.2.0-linux-x64/blender
for f in $(seq 1 2 61); do
  out=$(printf "frames_b4/frame_%04d.png" "$f")
  if [ -s "$out" ]; then echo "skip existing $out"; continue; fi
  echo "=== frame $f ==="
  "$BL" -b --python render_one.py -- kiriko_belly_v4b.blend Cam_BellyV4B "$f" "/home/hatch/workspace/deformation-work/kiriko/v4/$out" > "frames_b4/log_$f.txt" 2>&1
  grep -E "FRAME_DONE|Error" "frames_b4/log_$f.txt" || echo "NO FRAME_DONE for $f"
done
echo "=== assembling (12 fps, v2 pacing) ==="
ffmpeg -y -framerate 12 -pattern_type glob -i "frames_b4/frame_*.png" -c:v libx264 -pix_fmt yuv420p kiriko_belly_poke_v4.mp4 2>&1 | tail -3
ls -lh kiriko_belly_poke_v4.mp4
ffprobe -v error -show_entries format=duration,size -show_entries stream=nb_frames -of default=nw=1 kiriko_belly_poke_v4.mp4
