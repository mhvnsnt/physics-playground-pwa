#!/bin/bash
# Adri does the 454 walk — wait for a genuinely free Blender slot, claim it,
# bone-check + bake the v454 retarget, render one face test still, then wait
# for the agent's GO file before launching the window renders.
# Mirrors the Qhala run_life.sh design (lock = owner file + marker in
# ~/workspace/BLENDER-LOCK; never force-kill another render; never run
# alongside another Blender). Deadline: 3 h of waiting.
# Usage: nohup ./wait_bake.sh > wait_bake.out 2>&1 &
set -u
W=/home/hatch/workspace/adri-454-walk
LOG="$W/wait_bake.log"
LOCK=/home/hatch/workspace/BLENDER-LOCK
BLENDER=/home/hatch/workspace/blender/blender-5.2.0-linux-x64/blender
SCRIPT=/home/hatch/workspace/models-do-top15/scripts/retarget_top15.py
RENDER=/home/hatch/workspace/models-do-top15/scripts/render_clip.py
MAP=/home/hatch/workspace/face-tongue-wiring/mappings/adri.json
SRC=/home/hatch/workspace/real-model-demo-v2/_adri/Adrii_v5.2.blend
VM=/home/hatch/workspace/video-mocap/video454
OUT=/home/hatch/workspace/models-do-top15/out
HIDE="Bottom,Bottom.001,Bra,Dress,Top,Pantie,Pastie,Necklace,Plane"
log() { echo "$(date '+%F %T') $*" >> "$LOG"; }
log "WAIT-BAKE START deadline +3h (Adri 454 walk)"
START=$(date +%s)

claim() {
  echo "adri-454-walk pid=$$ started=$(date '+%F %T')" > "$LOCK/owner"
  echo "adri-454-walk pid=$$ started=$(date '+%F %T')" > "$LOCK/adri-454-walk"
  log "SLOT CLAIMED — lock owner+marker written"
}
release() {
  rm -f "$LOCK/owner" "$LOCK/adri-454-walk"
  log "LOCK released"
}

# --- wait loop: 36 x 300 s ---
for i in $(seq 1 36); do
  B=$(pgrep -x blender | tr '\n' ' ')
  # NOTE: match "scripts/run_chunks.sh", NOT bare "run_chunks.sh" — inline
  # poll commands from other agents contain the bare string in their own
  # command lines and would read as phantom drivers (this blocked the
  # queue after v151 finished at 14:10 UTC). The real driver always runs
  # as ./scripts/run_chunks.sh, so the longer pattern is exact.
  D=$(pgrep -f "scripts/run_chunks.sh" | tr '\n' ' ')
  MARKERS=$(ls "$LOCK" 2>/dev/null | grep -v "^\s*$" | tr '\n' ' ')
  HOLD1_DONE=0; [ -f /home/hatch/workspace/favorites-source-fix/HOLD1-DONE ] && HOLD1_DONE=1
  WATCHER=$(pgrep -f "watcher1.sh" | tr '\n' ' ')
  MEM=$(free -m | awk '/^Mem:/ {print $7}')
  if [ -z "$B" ] && [ -z "$D" ] && [ -z "$MARKERS" ] && [ "$MEM" -ge 2000 ]; then
    if [ "$HOLD1_DONE" -eq 1 ]; then
      log "check $i: FREE + HOLD1-DONE + mem ${MEM}MB — claiming"
      claim; break
    elif [ -z "$WATCHER" ]; then
      log "check $i: FREE + watcher1 gone (no HOLD1-DONE; hold1 may have failed/timed out) + mem ${MEM}MB — claiming"
      claim; break
    else
      log "check $i: FREE but watcher1 holds first claim (hold1 not done) — waiting"
    fi
  else
    [ $((i % 3)) -eq 0 ] && log "check $i: BUSY blender=[$B] driver=[$D] lock_markers=[$MARKERS] hold1_done=$HOLD1_DONE watcher=[$WATCHER] mem_avail=${MEM}MB"
  fi
  if [ $(( $(date +%s) - START )) -gt 10800 ]; then
    log "TIMEOUT after 3h — blender=[$B] driver=[$D] lock_markers=[$MARKERS] hold1_done=$HOLD1_DONE"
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

# --- Step 0: bone-check (Adri already passed once: all 18 map bones TRUE) ---
log "BONE-CHECK start"
"$BLENDER" -t 4 --background "$SRC" --python "$SCRIPT" -- --bone-check --model adri --mapping "$MAP" > "$W/bonecheck.log" 2>&1
log "BONE-CHECK exit=$? (see bonecheck.log)"
tail -5 "$W/bonecheck.log" >> "$LOG"
if python3 -c "
import json, sys
for line in open('$W/bonecheck.log'):
    line = line.strip()
    if line.startswith('{') and 'body_map' in line:
        d = json.loads(line)
        print('bone-check armature:', d.get('armature'), 'all_map_bones_present:', all(d['body_map'].values()))
        sys.exit(0 if all(d['body_map'].values()) else 1)
sys.exit(2)
" >> "$LOG" 2>&1; then
  log "BONE-CHECK confirmed all body-map bones present"
else
  log "BONE-CHECK did not confirm all bones — releasing"
  echo "BONECHECK-FAIL" > "$W/BAKE-FAIL"
  release; exit 2
fi

# --- Step 1: bake full 547f action ---
log "BAKE start (RETARGETED_TOP15_v454_adri, 547f)"
"$BLENDER" -t 4 --background "$SRC" --python "$SCRIPT" -- \
  --model adri --pose "$VM/v454_pose.csv" --face "$VM/v454_face_blendshapes.csv" \
  --hands "$VM/v454_hands.csv" --mapping "$MAP" --hide "$HIDE" \
  --action RETARGETED_TOP15_v454_adri \
  --out-blend "$OUT/v454-adri.blend" --out-json "$OUT/v454-adri.json" > "$W/bake.log" 2>&1
log "BAKE exit=$? (see bake.log)"
tail -5 "$W/bake.log" >> "$LOG"
if [ ! -f "$OUT/v454-adri.blend" ]; then
  log "BAKE FAILED — no out-blend — releasing"
  echo "BAKE-FAIL" > "$W/BAKE-FAIL"
  release; exit 3
fi
log "BAKE OK bytes=$(stat -c%s "$OUT/v454-adri.blend")"

# --- Step 2: face test still, Blender frame 504 (= source f503, pucker 0.969) ---
mkdir -p "$W/test-stills"
log "FACE-TEST still frame 504 start"
"$BLENDER" -t 4 --background "$OUT/v454-adri.blend" --python "$RENDER" -- \
  --model adri --out-dir "$W/test-stills" --start 504 --end 504 \
  --res 540x960 --samples 32 > "$W/facetest.log" 2>&1
log "FACE-TEST exit=$? (see facestest.log)"
if [ -f "$W/test-stills/frame_0504.png" ]; then
  log "FACE-TEST still OK"
else
  log "FACE-TEST still MISSING — releasing"
  echo "FACETEST-FAIL" > "$W/BAKE-FAIL"
  release; exit 4
fi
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
log "RENDER driver pid $! — wait_bake exiting, lock held by render driver"
echo "RENDER-STARTED $(date '+%F %T')" > "$W/RENDER-STARTED"
exit 0
