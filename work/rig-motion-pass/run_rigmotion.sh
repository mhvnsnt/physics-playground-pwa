#!/bin/bash
# Rig-motion pass runner — ONE Blender job at a time, in character order.
# Waits for any other Blender process to finish first (up to 60 min, like
# the video143 render script). If another Blender is still running after
# that, it ABORTS rather than risk an OOM kill of either job.
# Usage: bash ~/workspace/rig-motion-pass/run_rigmotion.sh [char ...]
# Default order: adri kiriko qhala jessy daldri pond kasumi
# Staged only: nothing here pushes, lands, or bumps a cache.
set -u
BASE=~/workspace/rig-motion-pass
BLENDER=~/workspace/blender/blender-5.2.0-linux-x64/blender
CHARS="${*:-adri kiriko qhala jessy daldri pond kasumi}"
echo "=== run_rigmotion started $(date) ==="
for i in $(seq 1 120); do
  if ! pgrep -x blender >/dev/null 2>&1; then echo "no competing blender after ${i} checks"; break; fi
  echo "waiting for competing blender (check ${i})..."
  sleep 30
done
if pgrep -x blender >/dev/null 2>&1; then
  echo "ABORT: competing blender still running after 60 min; not starting a parallel job (OOM rule)"
  exit 3
fi
for CHAR in $CHARS; do
  DIR="$BASE/$CHAR"
  OUT="$DIR/${CHAR}_rigmotion.blend"
  MP4="$DIR/motion.mp4"
  if [ -f "$MP4" ] && ffprobe -v error -show_entries format=duration -of csv=p=0 "$MP4" >/dev/null 2>&1; then
    echo "SKIP $CHAR: motion.mp4 already verified"
    continue
  fi
  echo "=== $CHAR $(date) ==="
  "$BLENDER" -b -t 2 "$DIR/working_copy.blend" --python "$BASE/pose_idle.py" -- \
    --char "$CHAR" --out "$OUT" --outdir "$DIR" --res 384 --samples 24 \
    > "$DIR/blender.log" 2>&1
  echo "$CHAR blender exit $?"
  grep -E "RIGMOTION_|ARM_|RENDERED_FRAME" "$DIR/blender.log" | tail -5 || true
  if ls "$DIR/motion_frames"/f*.png >/dev/null 2>&1; then
    ffmpeg -y -framerate 24 -pattern_type glob -i "$DIR/motion_frames/f*.png" \
      -c:v libx264 -pix_fmt yuv420p "$MP4" >> "$DIR/blender.log" 2>&1
    echo "$CHAR ffmpeg exit $?"
    ffprobe -v error -show_entries format=size,duration \
      -show_entries stream=width,height,nb_frames,r_frame_rate,codec_name \
      -of default=noprint_wrappers=1 "$MP4" | tee "$DIR/ffprobe.txt"
  else
    echo "$CHAR: NO MOTION FRAMES - see $DIR/blender.log and rigmotion_log.json"
  fi
done
echo "=== run_rigmotion done $(date) ==="
