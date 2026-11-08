#!/bin/bash
# Adri 454 walk — PHASE 2. The bake is DONE (v454-adri.blend, 355,854,847 B,
# 537 frames keyed, 47 face channels). This waiter only renders the frame-504
# face test still, waits for GO, then launches the window renders.
# Slot discipline (learned from the phase-1 SIGKILL at 14:32:20): require TWO
# consecutive free checks (10 min sustained free) before claiming, so a short
# direct Blender launch by a sibling cannot slip in alongside the render.
# Never force-kill another render; never run alongside another Blender.
# Deadline: 2.5 h of waiting.
# Usage: nohup ./wait_render.sh > wait_render.out 2>&1 &
set -u
W=/home/hatch/workspace/adri-454-walk
LOG="$W/wait_render.log"
LOCK=/home/hatch/workspace/BLENDER-LOCK
BLENDER=/home/hatch/workspace/blender/blender-5.2.0-linux-x64/blender
RENDER=/home/hatch/workspace/models-do-top15/scripts/render_clip.py
BLEND=/home/hatch/workspace/models-do-top15/out/v454-adri.blend
log() { echo "$(date '+%F %T') $*" >> "$LOG"; }
log "WAIT-RENDER START deadline +2.5h (Adri 454 walk, bake already done)"
START=$(date +%s)
[ -f "$BLEND" ] || { log "FATAL: baked blend missing ($BLEND)"; echo "NO-BLEND" > "$W/RENDER-FAIL"; exit 1; }
log "baked blend present bytes=$(stat -c%s "$BLEND")"

claim() {
  echo "adri-454-walk pid=$$ started=$(date '+%F %T')" > "$LOCK/owner"
  echo "adri-454-walk pid=$$ started=$(date '+%F %T')" > "$LOCK/adri-454-walk"
  log "SLOT CLAIMED — lock owner+marker written"
}
release() {
  rm -f "$LOCK/owner" "$LOCK/adri-454-walk"
  log "LOCK released"
}

# --- wait loop: 30 x 300 s, need 2 consecutive free checks ---
FREE_STREAK=0
for i in $(seq 1 30); do
  B=$(pgrep -x blender | tr '\n' ' ')
  D=$(pgrep -f "scripts/run_chunks.sh" | tr '\n' ' ')
  MARKERS=$(ls "$LOCK" 2>/dev/null | grep -v "^\s*$" | tr '\n' ' ')
  MEM=$(free -m | awk '/^Mem:/ {print $7}')
  if [ -z "$B" ] && [ -z "$D" ] && [ -z "$MARKERS" ] && [ "$MEM" -ge 2000 ]; then
    FREE_STREAK=$((FREE_STREAK + 1))
    log "check $i: FREE streak=$FREE_STREAK mem=${MEM}MB"
    if [ "$FREE_STREAK" -ge 2 ]; then
      log "2 consecutive free checks — claiming"
      claim; break
    fi
  else
    [ "$FREE_STREAK" -gt 0 ] && log "check $i: BUSY again — streak reset (was $FREE_STREAK)"
    FREE_STREAK=0
    [ $((i % 3)) -eq 0 ] && log "check $i: BUSY blender=[$B] driver=[$D] lock_markers=[$MARKERS] mem_avail=${MEM}MB"
  fi
  if [ $(( $(date +%s) - START )) -gt 9000 ]; then
    log "TIMEOUT after 2.5h — blender=[$B] driver=[$D] lock_markers=[$MARKERS]"
    echo "TIMEOUT" > "$W/WAIT-TIMEOUT"
    exit 1
  fi
  sleep 300
done

# GUARD (2026-11-05): if the loop ended without a claim, EXIT here.
# Without this the script falls through to the render with NO lock held.
if [ ! -f "$LOCK/adri-454-walk" ]; then
  log "wait loop ended without claim — exiting (no render without lock)"
  echo "TIMEOUT" > "$W/WAIT-TIMEOUT"
  exit 1
fi

# --- face test still, Blender frame 504 (= source f503, pucker 0.969) ---
# One retry on SIGKILL (exit 137); a second kill means sustained contention.
mkdir -p "$W/test-stills"
for ATTEMPT in 1 2; do
  log "FACE-TEST still frame 504 attempt $ATTEMPT start"
  "$BLENDER" -t 4 --background "$BLEND" --python "$RENDER" -- \
    --model adri --out-dir "$W/test-stills" --start 504 --end 504 \
    --res 540x960 --samples 32 > "$W/facetest.log" 2>&1
  RC=$?
  log "FACE-TEST attempt $ATTEMPT exit=$RC"
  if [ -f "$W/test-stills/frame_0504.png" ]; then
    log "FACE-TEST still OK"
    break
  fi
  log "FACE-TEST still MISSING after attempt $ATTEMPT"
  [ "$ATTEMPT" -eq 2 ] && { log "2 attempts failed — releasing"; echo "FACETEST-FAIL" > "$W/RENDER-FAIL"; release; exit 2; }
  sleep 60
done
echo "TEST-READY $(date '+%F %T')" > "$W/TEST-READY"
log "TEST-READY — waiting for GO file (60 min max, lock held)"

# --- wait for GO ---
for i in $(seq 1 12); do
  [ -f "$W/GO-RENDER" ] && break
  [ -f "$W/NOGO-RENDER" ] && { log "NOGO received — releasing"; release; echo "NOGO" > "$W/RENDER-NOGO"; exit 5; }
  sleep 300
done
if [ ! -f "$W/GO-RENDER" ]; then
  log "NO-GO after 60 min — releasing lock"
  release; echo "NO-GO" > "$W/RENDER-NOGO"; exit 6
fi
log "GO received — launching window renders (background, lock held)"
nohup "$W/render_windows.sh" > "$W/render_windows.out" 2>&1 &
log "RENDER driver pid $! — wait_render exiting, lock held by render driver"
echo "RENDER-STARTED $(date '+%F %T')" > "$W/RENDER-STARTED"
exit 0
