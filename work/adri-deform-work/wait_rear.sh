#!/bin/bash
# Adri deform REAR fix — Worker A2 waiter (2026-11-06 ~02:25 UTC).
# Phase W: wait for WALK-DONE (Worker B, Adri 454 walk) — deadline 6h.
# Phase S: wait for a FREE slot (2 consecutive free checks, 60 s apart),
#   claim it, write SLOT-CLAIMED, exit 0 so the agent can diagnose/fix.
# Free = ALL hold: pgrep -x blender empty AND no markers in BLENDER-LOCK
#   AND no qhala driver (pgrep -f render_153_chunks.sh) AND no top15
#   driver (pgrep -f scripts/run_chunks.sh) AND MemAvailable > 3 GB.
# Tiny output: one short line per check, to the log file only.
# Fall-through guard: no Blender launches in this script at all; the
# claim marker is verified by read-back, else abort with NO claim held.
set -u
W=/home/hatch/workspace/adri-deform-work
WALK=/home/hatch/workspace/adri-454-walk/WALK-DONE
LOG="$W/wait_rear.log"
LOCK=/home/hatch/workspace/BLENDER-LOCK
START=$(date +%s)
DEADLINE_W=${WAIT_DEADLINE_W:-$((START + 21600))}   # 6h for WALK-DONE (or inherited deadline on relaunch)
log() { echo "$(date '+%F %T') $*" >> "$LOG"; }
log "REAR-WAITER START deadline_walkdone=$(date -d @$DEADLINE_W '+%F %T')Z"

# --- Phase W: wait for WALK-DONE ---
WCHECKS=0
while [ $(date +%s) -lt $DEADLINE_W ]; do
  if [ -f "$WALK" ]; then log "WALK-DONE seen checks=$WCHECKS"; break; fi
  WCHECKS=$((WCHECKS + 1))
  log "W wait checks=$WCHECKS"
  sleep 60
done
if [ ! -f "$WALK" ]; then
  log "TIMEOUT 6h no WALK-DONE"
  echo "TIMEOUT-WALKDONE $(date '+%F %T')Z" > "$W/WAIT-TIMEOUT-WALKDONE"
  exit 1
fi

# --- Phase S: wait for free slot, 2 consecutive free checks ---
DEADLINE_S=$(( $(date +%s) + 7200 ))
FREE_STREAK=0
CLAIMED=0
while [ $(date +%s) -lt $DEADLINE_S ]; do
  B=$(pgrep -x blender | tr '\n' ' ')
  DQ=$(pgrep -f "render_153_chunks.sh" | tr '\n' ' ')
  DT=$(pgrep -f "scripts/run_chunks.sh" | tr '\n' ' ')
  MARKERS=$(ls "$LOCK" 2>/dev/null | tr '\n' ' ')
  MEM=$(free -m | awk '/^Mem:/ {print $7}')
  if [ -z "$B" ] && [ -z "$DQ" ] && [ -z "$DT" ] && [ -z "$MARKERS" ] && [ "$MEM" -ge 3000 ]; then
    FREE_STREAK=$((FREE_STREAK + 1))
    log "FREE streak=$FREE_STREAK mem=${MEM}MB"
    if [ "$FREE_STREAK" -ge 2 ]; then CLAIMED=1; break; fi
  else
    FREE_STREAK=0
    log "BUSY blender=[$B] qhala_drv=[$DQ] top15_drv=[$DT] lock=[$MARKERS] mem=${MEM}MB"
  fi
  sleep 60
done
if [ "$CLAIMED" -ne 1 ]; then
  log "TIMEOUT phase S no free slot"
  echo "TIMEOUT-SLOT $(date '+%F %T')Z" > "$W/WAIT-TIMEOUT-SLOT"
  exit 1
fi

# --- Claim (verify read-back) ---
echo "adri-deform-rear waiter-pid=$$ claimed=$(date -u '+%F %T')Z session=093a6ea8" > "$LOCK/adri-deform-rear"
echo "adri-deform-rear waiter-pid=$$ claimed=$(date -u '+%F %T')Z session=093a6ea8" > "$LOCK/owner"
if ! grep -q "waiter-pid=$$" "$LOCK/adri-deform-rear" 2>/dev/null; then
  log "CLAIM FAILED read-back mismatch — aborting, no Blender launch"
  rm -f "$LOCK/adri-deform-rear" "$LOCK/owner"
  exit 3
fi
log "SLOT CLAIMED waiter-pid=$$"
echo "SLOT-CLAIMED $(date '+%F %T')Z waiter-pid=$$" > "$W/SLOT-CLAIMED"
exit 0
