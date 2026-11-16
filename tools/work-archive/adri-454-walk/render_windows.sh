#!/bin/bash
# Adri 454 walk — window renders + encodes. Runs detached under the lock held
# by wait_bake.sh (owner + adri-454-walk marker in ~/workspace/BLENDER-LOCK).
# Windows (Blender frames = source frame + 1):
#   A: 361-480 (source f360-479, 120f) — approach + face lock + blinks
#   B: 481-547 (source f480-546, 67f) — close-up + pout peak @f503
#   Rest: 1-360 (source f0-359, 360f) — completes the full 547f clip
# Then encode window videos + the full clip, release the lock, write RENDER-DONE.
# Resumable: run_chunks.sh skips existing frames; re-run this script to fill gaps.
set -u
W=/home/hatch/workspace/adri-454-walk
LOG="$W/render_windows.log"
LOCK=/home/hatch/workspace/BLENDER-LOCK
OUT=/home/hatch/workspace/models-do-top15/out
BLEND="$OUT/v454-adri.blend"
FRAMES="$OUT/v454-adri/frames"
CHUNKS=/home/hatch/workspace/models-do-top15/scripts/run_chunks.sh
log() { echo "$(date '+%F %T') $*" >> "$LOG"; }
log "RENDER-WINDOWS START blend=$BLEND"
[ -f "$BLEND" ] || { log "FATAL: baked blend missing"; exit 1; }

encode_range() { # $1=start $2=end $3=outfile $4=frames_expected
  local S=$1 E=$2 MP4=$3 N=$4
  local HAVE=$(for f in $(seq "$S" "$E"); do [ -f "$FRAMES/frame_$(printf %04d $f).png" ] && echo 1; done | wc -l)
  log "ENCODE $MP4 frames present $HAVE/$N"
  if [ "$HAVE" -ge "$N" ]; then
    ffmpeg -v error -y -framerate 30 -start_number "$S" -i "$FRAMES/frame_%04d.png" \
      -frames:v "$N" -c:v libx264 -pix_fmt yuv420p -crf 20 "$MP4" \
      && log "ENCODED $MP4 $(ffprobe -v error -show_entries format=duration,size -of csv=p=0 "$MP4" 2>/dev/null)" \
      || log "ENCODE FAILED $MP4"
  else
    log "ENCODE SKIP $MP4 (only $HAVE/$N frames)"
  fi
}

# --- Window A: 361-480 ---
log "WINDOW A 361-480 start"
"$CHUNKS" "$BLEND" adri "$FRAMES" 361 480 16 >> "$LOG" 2>&1
log "WINDOW A chunks done"
encode_range 361 480 "$W/v454-adri-walk-A.mp4" 120
echo "WINDOW-A-DONE $(date '+%F %T')" > "$W/WINDOW-A-DONE"
log "WINDOW-A-DONE written"

# --- Window B: 481-547 ---
log "WINDOW B 481-547 start"
"$CHUNKS" "$BLEND" adri "$FRAMES" 481 547 16 >> "$LOG" 2>&1
log "WINDOW B chunks done"
encode_range 481 547 "$W/v454-adri-walk-B.mp4" 67
echo "WINDOW-B-DONE $(date '+%F %T')" > "$W/WINDOW-B-DONE"
log "WINDOW-B-DONE written"

# --- Remainder: 1-360 (completes full clip) ---
log "REMAINDER 1-360 start"
"$CHUNKS" "$BLEND" adri "$FRAMES" 1 360 16 >> "$LOG" 2>&1
log "REMAINDER chunks done"
TOTAL=$(ls "$FRAMES"/frame_*.png 2>/dev/null | wc -l)
log "TOTAL frames present: $TOTAL / 547"
if [ "$TOTAL" -ge 547 ]; then
  ffmpeg -v error -y -framerate 30 -i "$FRAMES/frame_%04d.png" \
    -c:v libx264 -pix_fmt yuv420p -crf 20 "$OUT/v454-adri.mp4" \
    && log "FULL ENCODED $OUT/v454-adri.mp4 $(ffprobe -v error -show_entries format=duration,size -of csv=p=0 "$OUT/v454-adri.mp4" 2>/dev/null)" \
    || log "FULL ENCODE FAILED"
  cp "$OUT/v454-adri.mp4" "$W/v454-adri-full.mp4" 2>/dev/null
fi
rm -f "$LOCK/owner" "$LOCK/adri-454-walk"
log "LOCK released"
echo "RENDER-DONE $(date '+%F %T')" > "$W/RENDER-DONE"
log "RENDER-DONE"
exit 0
