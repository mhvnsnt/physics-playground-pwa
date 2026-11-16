#!/bin/bash
# One-off single-model re-export under the guarded claim.
# Usage: ./hold2_once_export.sh <model>  (model = kiriko | adri; jobs-<model>.json)
set -u
WS=~/workspace
FSF=$WS/favorites-source-fix
LOCKDIR=$WS/BLENDER-LOCK
LOG=$FSF/hold2.log
BLENDER="env -u LD_LIBRARY_PATH $WS/blender/blender-5.2.0-linux-x64/blender"
ME="favorites-source-fix.hold2"
MODEL="$1"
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
rm -f "$FSF/exports/${MODEL}_export.json"
log "PHASE_START export-$MODEL-retry"
claim || { log "BLOCKED claim not held (export-$MODEL-retry)"; echo "BLOCKED export-$MODEL-retry" > "$FSF/HOLD2-BLOCKED"; exit 1; }
$BLENDER --background --python "$FSF/exports/export_all.py" -- --jobs "$FSF/jobs-$MODEL.json" --outdir "$FSF/exports" >>"$LOG" 2>&1
RC=$?
release
log "PHASE_END export-$MODEL-retry rc=$RC"
ls -l --time-style=full-iso "$FSF/exports/"*"$MODEL"* 2>&1 | tee -a "$LOG"
exit $RC
