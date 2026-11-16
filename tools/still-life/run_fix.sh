#!/bin/bash
# Still-life FIX run: waits for competing Blender jobs, then runs the
# arm/background/framing fix + full front/back re-render, assembles videos.
set -u
BASE=~/workspace/still-life-work
OUT=$BASE/qhala_standin
LOG=$BASE/run_fix.log
BLENDER=~/workspace/blender/blender-5.2.0-linux-x64/blender
exec >>"$LOG" 2>&1
echo "=== fix started $(date) ==="
for i in $(seq 1 480); do
  others=$(pgrep -f "blender -b" | wc -l)
  if [ "$others" -eq 0 ]; then echo "no competing blender after $i checks"; break; fi
  echo "waiting: $others blender procs (check $i)"; sleep 60
done
if pgrep -f "blender -b" >/dev/null; then
  echo "WARNING: competing blender still running after 480 min; aborting"; exit 3
fi
free -m
LD_LIBRARY_PATH=~/workspace/video-mocap/lib:~/workspace/blender/blender-5.2.0-linux-x64/lib \
  "$BLENDER" -b "$OUT/qhala_stilllife.blend" --python "$BASE/fix_render.py"
echo "blender exit $?"
ls "$OUT/front_frames2" 2>/dev/null | wc -l
ls "$OUT/back_frames2" 2>/dev/null | wc -l
ffmpeg -y -v error -framerate 24 -i "$OUT/front_frames2/f%04d.png" -c:v libx264 -pix_fmt yuv420p "$OUT/stilllife_front.mp4" && echo "front video ok"
ffmpeg -y -v error -framerate 24 -i "$OUT/back_frames2/f%04d.png" -c:v libx264 -pix_fmt yuv420p "$OUT/stilllife_back.mp4" && echo "back video ok"
ffprobe -v error -show_entries format=size,duration -show_entries stream=width,height,nb_frames -of default=noprint_wrappers=1 "$OUT/stilllife_front.mp4" 2>/dev/null
ffprobe -v error -show_entries format=size,duration -show_entries stream=width,height,nb_frames -of default=noprint_wrappers=1 "$OUT/stilllife_back.mp4" 2>/dev/null
echo "=== fix done $(date) ==="
