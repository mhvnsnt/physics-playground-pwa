#!/bin/bash
# Adri 454 walk — STAGE 1c waiter (Worker B, 2026-11-06 ~03:15 UTC).
# Stage 1a (noegl): abort 134, "Couldn't open libEGL.so.1".
# Stage 1b: V1 stub EGL -> EGL_BAD_PARAMETER x4 then SEGFAULT 139 (crash.txt
#   written, raw addresses, no symbols); V2 ANGLE EGL -> abort 134
#   (undefined symbol eglGetCurrentDisplay); V3 probe (OPENIMAGEDENOISE +
#   compositor off) -> same segfault 139 as V1. So the crash is NOT the
#   denoiser or compositor. But v151 Kiriko rendered 160/160 via the SAME
#   script/binary with ZERO EGL lines — so either the trigger is in the
#   v454-adri blend or in the driver-session env. This stage decides:
#   1. Cube probe: trivial Cycles CPU render with stub EGL. If the cube
#      renders, Cycles works in this env -> trigger is blend-specific.
#      If the cube crashes, the breakage is environment-wide.
#   2. Workbench still: frame 504 via render_still_workbench.py (no Cycles,
#      no EGL). The face gate is geometry (pucker/twist/arms) — a Workbench
#      still answers it. If it renders -> TEST-READY (Workbench still;
#      Cycles window renders stay blocked, reported separately).
#   3. If both fail -> FACETEST-FAIL, release, exit 2.
# Same slot discipline as 1a/1b (2 free checks, mem > 3 GB, claim+verify).
set -u
W=/home/hatch/workspace/adri-454-walk
LOG="$W/wait_deform_still3.log"
LOCK=/home/hatch/workspace/BLENDER-LOCK
BLENDER=/home/hatch/workspace/blender/blender-5.2.0-linux-x64/blender
RENDER=/home/hatch/workspace/models-do-top15/scripts/render_clip.py
WB="$W/render_still_workbench.py"
BLEND=/home/hatch/workspace/models-do-top15/out/v454-adri.blend
STUB_LIB=/home/hatch/workspace/video-mocap/lib
START=$(date +%s)
DEADLINE_S=$((START + 7200))
log() { echo "$(date '+%F %T') $*" >> "$LOG"; }
log "STAGE1c START deadline_slot=$(date -d @$DEADLINE_S '+%F %T')Z"
[ -f "$BLEND" ] || { log "FATAL baked blend missing"; echo "NO-BLEND" > "$W/RENDER-FAIL"; exit 1; }
rm -f "$W/RENDER-FAIL"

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

echo "adri-454-walk pid=$$ started=$(date -u '+%F %T')Z" > "$LOCK/owner"
echo "adri-454-walk pid=$$ started=$(date -u '+%F %T')Z" > "$LOCK/adri-454-walk"
if ! grep -q "pid=$$" "$LOCK/adri-454-walk" 2>/dev/null; then
  log "CLAIM FAILED read-back mismatch — aborting, no Blender launch"
  exit 3
fi
log "SLOT CLAIMED pid=$$"
[ -f "$LOCK/adri-454-walk" ] || { log "GUARD no claim marker — exiting"; exit 3; }

# --- 1. Cube probe: trivial Cycles CPU render, stub EGL ---
rm -f /tmp/cube_test.png
log "CUBE probe start (Cycles CPU, stub EGL)"
LD_LIBRARY_PATH="$STUB_LIB" "$BLENDER" -b --factory-startup -noaudio -t 2 \
  --python-expr "import bpy; s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.samples=16; s.render.resolution_x=320; s.render.resolution_y=320; s.render.filepath='/tmp/cube_test.png'; bpy.ops.render.render(write_still=True)" \
  > "$W/cube_probe.log" 2>&1
CUBE_RC=$?
if [ -f /tmp/cube_test.png ]; then
  log "CUBE probe OK rc=$CUBE_RC (Cycles CPU works in this env -> trigger is blend-specific)"
else
  log "CUBE probe FAILED rc=$CUBE_RC (no /tmp/cube_test.png -> breakage is environment-wide)"
fi

# --- 2. Workbench face-test still, frame 504 ---
mkdir -p "$W/test-stills"
rm -f "$W/test-stills/frame_0504.png"
log "WORKBENCH still frame 504 start"
LD_LIBRARY_PATH="$STUB_LIB" "$BLENDER" -t 4 --background "$BLEND" --python "$WB" -- \
  --model adri --out-dir "$W/test-stills" --start 504 --end 504 \
  --res 540x960 --samples 32 > "$W/facetest_WB.log" 2>&1
WB_RC=$?
log "WORKBENCH still exit=$WB_RC still=$([ -f "$W/test-stills/frame_0504.png" ] && echo YES || echo NO)"
if [ -f "$W/test-stills/frame_0504.png" ]; then
  echo "TEST-READY $(date '+%F %T')Z WORKBENCH" > "$W/TEST-READY"
  rm -f "$LOCK/owner" "$LOCK/adri-454-walk"
  log "TEST-READY (Workbench still) written, lock released, stage1c done"
  exit 0
fi
log "WORKBENCH still failed too — releasing"
echo "FACETEST-FAIL $(date '+%F %T')Z" > "$W/RENDER-FAIL"
rm -f "$LOCK/owner" "$LOCK/adri-454-walk"
exit 2
