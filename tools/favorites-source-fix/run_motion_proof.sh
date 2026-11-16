#!/bin/bash
# Motion proof runner under the guarded claim.
# Usage: run_motion_proof.sh <adri|kiriko> <win_start> <win_end> <render_start> <render_end> <still_frame>
set -u
WS=~/workspace
FSF=$WS/favorites-source-fix
LOCKDIR=$WS/BLENDER-LOCK
LOG=$FSF/hold2.log
BLENDER="env -u LD_LIBRARY_PATH $WS/blender/blender-5.2.0-linux-x64/blender"
ME="favorites-source-fix.hold2"
MODEL="$1"; WS_START="$2"; WS_END="$3"; RS="$4"; RE="$5"; STILL="$6"
case "$MODEL" in
  adri)
    WORK="$FSF/exports/adri_work.blend"; MOTION="$WS/models-do-top15/out/v301-adri.blend"
    ARM="Adri Rig"; ACT="RETARGETED_TOP15_v301_adri"
    HIDE="Bottom,Bottom.001,Bra,Dress,Top,Pantie,Pastie,Necklace,Plane"
    GLB="$FSF/exports/Adri_motion.glb"; OUT="$FSF/proof/adri301" ;;
  kiriko)
    WORK="$FSF/exports/kiriko_work.blend"; MOTION="$WS/models-do-top15/out/v151-kiriko.blend"
    ARM="Kiriko"; ACT="RETARGETED_TOP15_v151_kiriko"
    HIDE="PS Panty Mesh,Mask"
    GLB="$FSF/exports/Kiriko_motion.glb"; OUT="$FSF/proof/kiriko151" ;;
  *) echo "unknown model $MODEL"; exit 2 ;;
esac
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
log "PHASE_START motion-proof-$MODEL win $WS_START-$WS_END render $RS-$RE still $STILL"
claim || { log "BLOCKED claim not held (motion-proof-$MODEL)"; echo "BLOCKED motion-proof-$MODEL" > "$FSF/HOLD2-BLOCKED"; exit 1; }
$BLENDER --background --python "$FSF/exports/motion_proof.py" -- \
  --model "$MODEL" --work-blend "$WORK" --motion-blend "$MOTION" \
  --armature "$ARM" --action "$ACT" \
  --win-start "$WS_START" --win-end "$WS_END" \
  --render-start "$RS" --render-end "$RE" --still-frame "$STILL" \
  --hide-meshes "$HIDE" --outdir "$OUT" --glb-out "$GLB" >>"$LOG" 2>&1
RC=$?
release
log "PHASE_END motion-proof-$MODEL rc=$RC"
ls -l "$OUT" 2>&1 | tee -a "$LOG"
exit $RC
