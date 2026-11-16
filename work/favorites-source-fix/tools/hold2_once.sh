#!/bin/bash
# One-off single-probe runner: same claim protocol as hold2_run_adri_first.sh.
# Usage: ./hold2_once.sh <phase-name> <blend-path> [probe.py]
# Runs the probe under a guarded claim, sampling Blender RSS every 5 s.
set -u
WS=~/workspace
FSF=$WS/favorites-source-fix
LOCKDIR=$WS/BLENDER-LOCK
LOG=$FSF/hold2.log
BLENDER="env -u LD_LIBRARY_PATH $WS/blender/blender-5.2.0-linux-x64/blender"
ME="favorites-source-fix.hold2"
NAME="$1"; BLEND="$2"; PROBE="${3:-/tmp/hold2_probe_min.py}"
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
release() {
  rm -f "$LOCKDIR/$ME" "$LOCKDIR/owner"
  log "RELEASE"
}
log "PHASE_START $NAME"
claim || { log "BLOCKED claim not held ($NAME)"; echo "BLOCKED $NAME" > "$FSF/HOLD2-BLOCKED"; exit 1; }
$BLENDER --background --python "$PROBE" -- "$BLEND" >>"$LOG" 2>&1 &
BPID=$!
MAXRSS=0
while kill -0 $BPID 2>/dev/null; do
  RSS=$(ps -o rss= -p $BPID 2>/dev/null | tr -d ' ')
  [ -n "$RSS" ] && [ "$RSS" -gt "$MAXRSS" ] && MAXRSS=$RSS
  sleep 5
done
wait $BPID; RC=$?
release
log "PHASE_END $NAME rc=$RC maxrss_kb=$MAXRSS"
exit $RC
