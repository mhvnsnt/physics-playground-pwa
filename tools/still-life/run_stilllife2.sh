#!/bin/bash
# Still-life render: waits for competing Blender jobs (one-at-a-time rule),
# then runs the Qhala stand-in animation + front/back renders, assembles videos.
set -u
BASE=~/workspace/still-life-work
OUT=$BASE/qhala_standin
LOG=$BASE/run_stilllife2.log
BLENDER=~/workspace/blender/blender-5.2.0-linux-x64/blender
exec >>"$LOG" 2>&1
echo "=== stilllife started $(date) ==="
cp ~/workspace/video-mocap/video143/animation/qhala/qhala_face.blend "$OUT/qhala_stilllife_src.blend" 2>/dev/null || mkdir -p "$OUT"
mkdir -p "$OUT"
cp ~/workspace/video-mocap/video143/animation/qhala/qhala_face.blend "$OUT/qhala_stilllife_work.blend"
# Wait for OTHER blender processes to exit (up to 90 min), not our own.
for i in $(seq 1 480); do
  others=$(pgrep -f "blender" | grep -v $$ | wc -l)
  # pgrep counts this script's own blender only once started; before start, any hit is a competitor.
  if [ "$others" -eq 0 ]; then echo "no competing blender after $i checks"; break; fi
  echo "waiting: $others blender procs (check $i)"; sleep 60
done
if pgrep -f "blender" | grep -v $$ >/dev/null; then
  echo "WARNING: competing blender still running after 90 min; aborting rather than risk OOM"; exit 3
fi
free -m
LD_LIBRARY_PATH=~/workspace/video-mocap/lib:~/workspace/blender/blender-5.2.0-linux-x64/lib \
  "$BLENDER" -b "$OUT/qhala_stilllife_work.blend" --python "$BASE/animate_stilllife.py"
echo "blender exit $?"
ls "$OUT/front_frames" 2>/dev/null | wc -l
ls "$OUT/back_frames" 2>/dev/null | wc -l
ffmpeg -y -v error -framerate 24 -i "$OUT/front_frames/f%04d.png" -c:v libx264 -pix_fmt yuv420p "$OUT/stilllife_front.mp4" && echo "front video ok"
ffmpeg -y -v error -framerate 24 -i "$OUT/back_frames/f%04d.png" -c:v libx264 -pix_fmt yuv420p "$OUT/stilllife_back.mp4" && echo "back video ok"
ffprobe -v error -show_entries format=size,duration -show_entries stream=width,height,nb_frames -of default=noprint_wrappers=1 "$OUT/stilllife_front.mp4" 2>/dev/null
ffprobe -v error -show_entries format=size,duration -show_entries stream=width,height,nb_frames -of default=noprint_wrappers=1 "$OUT/stilllife_back.mp4" 2>/dev/null
echo "=== stilllife done $(date) ==="
