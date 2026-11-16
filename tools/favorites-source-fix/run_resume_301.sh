#!/bin/bash
# Resume the Adri 301 motion proof after the 03:46 UTC OOM kill (rc=137).
# Renders only the missing motion frames from the saved adri_motion.blend,
# then encodes front/back mp4s and ffprobe-verifies them.
# Usage: bash run_resume_301.sh   (guarded claim; solo Blender only)
set -u
WS=~/workspace
FSF=$WS/favorites-source-fix
LOCKDIR=$WS/BLENDER-LOCK
LOG=$FSF/hold2.log
BLENDER="env -u LD_LIBRARY_PATH $WS/blender/blender-5.2.0-linux-x64/blender"
ME="favorites-source-fix.hold2"
OUT=$FSF/proof/adri301
log() { echo "$(date -u '+%Y-%m-%d %H:%M:%S') $*" | tee -a "$LOG"; }
others_markers() {
  local f content out=""
  for f in "$LOCKDIR"/*; do
    [ -e "$f" ] || continue
    content=$(cat "$f" 2>/dev/null || true)
    case "$content" in
      "$$ "*) ;;
      *) out="$out $(basename "$f")" ;;
    esac
  done
  echo "$out"
}
claim() {
  if pgrep -x blender >/dev/null; then log "CLAIM-REFUSED blender running"; return 1; fi
  local others
  others=$(others_markers)
  if [ -n "$others" ]; then log "CLAIM-REFUSED markers present:$others"; return 1; fi
  mkdir -p "$LOCKDIR"
  echo "$$ $(date -u +%H:%M)" > "$LOCKDIR/$ME"
  echo "$$ $(date -u +%H:%M)" > "$LOCKDIR/owner"
  if ! grep -q "^$$ " "$LOCKDIR/$ME" || ! grep -q "^$$ " "$LOCKDIR/owner"; then
    log "CLAIM-REFUSED read-back mismatch"; return 1; fi
  log "CLAIM $ME"
  return 0
}
release() { rm -f "$LOCKDIR/$ME" "$LOCKDIR/owner"; log "RELEASE"; }
log "PHASE_START resume-adri301 render 398-421 front+back"
claim || { log "BLOCKED claim not held (resume-adri301)"; echo "BLOCKED resume-adri301" > "$FSF/HOLD2-BLOCKED"; exit 1; }
$BLENDER --background --python "$FSF/tools/resume_adri301.py" >>"$LOG" 2>&1
RC=$?
release
log "PHASE_END resume-adri301 rc=$RC"
if [ "$RC" -ne 0 ]; then log "RESUME FAILED rc=$RC (frames kept; re-runnable)"; exit $RC; fi
# encode front + back mp4s (30 fps, H.264) and verify
for view in front back; do
  ffmpeg -y -v error -framerate 30 -i "$OUT/motion_$view/frame_%04d.png" \
    -c:v libx264 -pix_fmt yuv420p -crf 20 "$OUT/adri301_$view.mp4"
  ffprobe -v error -show_entries format=duration,size \
    -show_entries stream=width,height,r_frame_rate,codec_name \
    -of default=noprint_wrappers=1 "$OUT/adri301_$view.mp4" | tee -a "$LOG"
done
log "RESUME_ENCODE_DONE"
ls -l "$OUT" | tee -a "$LOG"
exit 0
