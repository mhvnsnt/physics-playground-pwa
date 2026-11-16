#!/bin/bash
# One face close-up still (frame 400) from the saved adri_motion.blend.
# Validates face_axis 1 / face_scale 0.35. Quick (~2-5 min). Guarded claim.
set -u
WS=~/workspace
FSF=$WS/favorites-source-fix
LOCKDIR=$WS/BLENDER-LOCK
LOG=$FSF/hold2.log
BLENDER="env -u LD_LIBRARY_PATH $WS/blender/blender-5.2.0-linux-x64/blender"
ME="favorites-source-fix.hold2"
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
log "PHASE_START face-closeup-400"
claim || { log "BLOCKED claim not held (face-closeup-400)"; exit 1; }
$BLENDER --background --python "$FSF/tools/face_closeup_400.py" >>"$LOG" 2>&1
RC=$?
release
log "PHASE_END face-closeup-400 rc=$RC"
ls -l "$FSF/proof/adri301/face_closeup_400.png" 2>&1 | tee -a "$LOG"
exit $RC
