#!/bin/bash
# Adri 454 walk — STAGE 1 waiter (Worker B, 2026-11-06 ~00:40 UTC).
# Phase D: wait for DEFORM-DONE (Worker A) — deadline 6h from launch.
# Phase S: wait for a FREE slot (2 consecutive free checks, 60 s apart),
#   claim it, render the frame-504 face test still, write TEST-READY,
#   release the lock, exit 0 so the agent can VIEW the still and decide GO.
# Slot discipline: NEVER run alongside another Blender (the 14:32 still
# was SIGKILLed by exactly that). Free = ALL hold:
#   pgrep -x blender empty AND no markers in BLENDER-LOCK AND
#   no qhala-lane driver (pgrep -f render_153_chunks.sh) AND
#   no top15 driver (pgrep -f scripts/run_chunks.sh) AND MemAvailable > 3 GB.
# Fall-through guard: no Blender launches unless the claim marker exists
# and reads back as this pid. Tiny output: one short line per check.
set -u
W=/home/hatch/workspace/adri-454-walk
LOG="$W/wait_deform_still.log"
LOCK=/home/hatch/workspace/BLENDER-LOCK
DEFORM=/home/hatch/workspace/adri-deform-work/DEFORM-DONE
BLENDER=/home/hatch/workspace/blender/blender-5.2.0-linux-x64/blender
RENDER=/home/hatch/workspace/models-do-top15/scripts/render_clip.py
BLEND=/home/hatch/workspace/models-do-top15/out/v454-adri.blend
START=$(date +%s)
DEADLINE_D=${WAIT_DEADLINE_D:-$((START + 21600))}   # 6h for DEFORM-DONE (or inherited deadline on relaunch)
log() { echo "$(date '+%F %T') $*" >> "$LOG"; }
log "STAGE1 START deadline_deform=$(date -d @$DEADLINE_D '+%F %T')Z"
[ -f "$BLEND" ] || { log "FATAL baked blend missing"; echo "NO-BLEND" > "$W/RENDER-FAIL"; exit 1; }

# --- Phase D: wait for DEFORM-DONE ---
DCHECKS=0
while [ $(date +%s) -lt $DEADLINE_D ]; do
  if [ -f "$DEFORM" ]; then log "DEFORM-DONE seen"; break; fi
  DCHECKS=$((DCHECKS + 1))
  [ $((DCHECKS % 30)) -eq 0 ] && log "still waiting for DEFORM-DONE checks=$DCHECKS"
  sleep 60
done
if [ ! -f "$DEFORM" ]; then
  log "TIMEOUT 6h no DEFORM-DONE"
  echo "TIMEOUT-DEFORM $(date '+%F %T')Z" > "$W/WAIT-TIMEOUT-DEFORM"
  exit 1
fi
log "DEFORM-DONE present, waiting for free slot (phase S deadline +2h)"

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
echo "adri-454-walk pid=$$ started=$(date -u '+%F %T')Z" > "$LOCK/owner"
echo "adri-454-walk pid=$$ started=$(date -u '+%F %T')Z" > "$LOCK/adri-454-walk"
if ! grep -q "pid=$$" "$LOCK/adri-454-walk" 2>/dev/null; then
  log "CLAIM FAILED read-back mismatch — aborting, no Blender launch"
  exit 3
fi
log "SLOT CLAIMED pid=$$"
# GUARD: never render without the claim marker held
[ -f "$LOCK/adri-454-walk" ] || { log "GUARD no claim marker — exiting"; exit 3; }

# --- Face test still, Blender frame 504 (source f503, pucker 0.969) ---
mkdir -p "$W/test-stills"
rm -f "$W/test-stills/frame_0504.png"
OK=0
for ATTEMPT in 1 2; do
  log "FACETEST still frame 504 attempt $ATTEMPT start"
  env -u LD_LIBRARY_PATH "$BLENDER" -t 4 --background "$BLEND" --python "$RENDER" -- \
    --model adri --out-dir "$W/test-stills" --start 504 --end 504 \
    --res 540x960 --samples 32 > "$W/facetest2.log" 2>&1
  RC=$?
  log "FACETEST attempt $ATTEMPT exit=$RC"
  if [ -f "$W/test-stills/frame_0504.png" ]; then OK=1; log "FACETEST still OK"; break; fi
  log "FACETEST still MISSING after attempt $ATTEMPT"
  [ "$ATTEMPT" -eq 2 ] && { log "2 attempts failed — releasing"; echo "FACETEST-FAIL $(date '+%F %T')Z" > "$W/RENDER-FAIL"; rm -f "$LOCK/owner" "$LOCK/adri-454-walk"; exit 2; }
  sleep 60
done
[ "$OK" -eq 1 ] || { log "FACETEST failed unexpectedly — releasing"; rm -f "$LOCK/owner" "$LOCK/adri-454-walk"; exit 2; }
echo "TEST-READY $(date '+%F %T')Z" > "$W/TEST-READY"
rm -f "$LOCK/owner" "$LOCK/adri-454-walk"
log "TEST-READY written, lock released, stage1 done"
exit 0
