#!/bin/bash
# Kiriko belly poke v3, version B full video: frames 1,3,...,59 (30 frames),
# one Blender process per frame (RAM safety), Cycles 32 samples + denoise.
cd /home/hatch/workspace/deformation-work/kiriko/v3 || exit 1
mkdir -p frames_b
export V3_SAMPLES=32
BL=~/workspace/blender/blender-5.2.0-linux-x64/blender
for f in $(seq 1 2 59); do
  out=$(printf "frames_b/frame_%04d.png" "$f")
  if [ -s "$out" ]; then echo "skip existing $out"; continue; fi
  echo "=== frame $f ==="
  "$BL" -b --python render_one.py -- kiriko_belly_v3b.blend Cam_BellyV3B "$f" "/home/hatch/workspace/deformation-work/kiriko/v3/$out" > "frames_b/log_$f.txt" 2>&1
  grep -E "FRAME_DONE|Error" "frames_b/log_$f.txt" || echo "NO FRAME_DONE for $f"
done
echo "=== assembling ==="
ffmpeg -y -framerate 24 -pattern_type glob -i "frames_b/frame_*.png" -c:v libx264 -pix_fmt yuv420p kiriko_belly_poke_v3.mp4 2>&1 | tail -3
ls -lh kiriko_belly_poke_v3.mp4
ffprobe -v error -show_entries format=duration,size -of default=nw=1 kiriko_belly_poke_v3.mp4
