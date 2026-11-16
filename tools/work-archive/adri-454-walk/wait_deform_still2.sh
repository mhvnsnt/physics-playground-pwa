#!/bin/bash
# Adri 454 walk — STAGE 1b waiter (Worker B, 2026-11-06 ~02:45 UTC).
# Stage 1a FAILED: frame-504 still aborted twice, exit 134 (SIGABRT),
# "Couldn't open libEGL.so.1" — the task's noegl env (env -u
# LD_LIBRARY_PATH) is what breaks THIS render path: Blender 5.2 dlopens
# libEGL.so.1 at render start even for Cycles CPU, and with no EGL findable
# it aborts. (Qhala v153 rendered 1917 frames with ZERO EGL lines via
# run_chunks.sh default env — noegl is NOT retried here.)
# This waiter: DEFORM-DONE already exists, so it goes straight to Phase S
# (free slot, 2 consecutive free checks, mem > 3 GB), claims, then tries
# the still with EGL variants in order:
#   V1 LD_LIBRARY_PATH=video-mocap/lib (72 KB stub — attempt-1 env:
#      EGL_BAD_MATCH errors but the render proceeded 40 s until OOM-kill)
#   V2 LD_LIBRARY_PATH=masturhub-109026-adri-video/libegl (ANGLE 321 KB)
#   V3 V1 env + render_still_probe.py (force OPENIMAGEDENOISE + compositor off)
# One Blender attempt per variant; first still produced wins -> TEST-READY.
# All fail -> FACETEST-FAIL, release, exit 2. Same slot discipline as 1a.
set -u
W=/home/hatch/workspace/adri-454-walk
LOG="$W/wait_deform_still2.log"
LOCK=/home/hatch/workspace/BLENDER-LOCK
BLENDER=/home/hatch/workspace/blender/blender-5.2.0-linux-x64/blender
RENDER=/home/hatch/workspace/models-do-top15/scripts/render_clip.py
PROBE="$W/render_still_probe.py"
BLEND=/home/hatch/workspace/models-do-top15/out/v454-adri.blend
START=$(date +%s)
DEADLINE_S=$((START + 7200))   # 2h to get a slot + render the still
log() { echo "$(date '+%F %T') $*" >> "$LOG"; }
log "STAGE1b START deadline_slot=$(date -d @$DEADLINE_S '+%F %T')Z"
[ -f "$BLEND" ] || { log "FATAL baked blend missing"; echo "NO-BLEND" > "$W/RENDER-FAIL"; exit 1; }
rm -f "$W/RENDER-FAIL"

# --- Phase S: wait for free slot, 2 consecutive free checks ---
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
[ -f "$LOCK/adri-454-walk" ] || { log "GUARD no claim marker — exiting"; exit 3; }

# --- Face test still, Blender frame 504, EGL variants in order ---
mkdir -p "$W/test-stills"
rm -f "$W/test-stills/frame_0504.png"
V1_LIB=/home/hatch/workspace/video-mocap/lib
V2_LIB=/home/hatch/workspace/masturhub-109026-adri-video/libegl
try_variant() { # $1=label $2=libpath-or-empty $3=script
  local LABEL="$1" LIB="$2" SCRIPT="$3"
  log "FACETEST $LABEL start lib=[$LIB] script=$SCRIPT"
  if [ -n "$LIB" ]; then
    LD_LIBRARY_PATH="$LIB" "$BLENDER" -t 4 --background "$BLEND" --python "$SCRIPT" -- \
      --model adri --out-dir "$W/test-stills" --start 504 --end 504 \
      --res 540x960 --samples 32 > "$W/facetest_$LABEL.log" 2>&1
  else
    "$BLENDER" -t 4 --background "$BLEND" --python "$SCRIPT" -- \
      --model adri --out-dir "$W/test-stills" --start 504 --end 504 \
      --res 540x960 --samples 32 > "$W/facetest_$LABEL.log" 2>&1
  fi
  local RC=$?
  log "FACETEST $LABEL exit=$RC still=$([ -f "$W/test-stills/frame_0504.png" ] && echo YES || echo NO)"
  [ -f "$W/test-stills/frame_0504.png" ]
}
if try_variant V1-stub "$V1_LIB" "$RENDER"; then
  log "FACETEST OK via V1 stub EGL"
elif try_variant V2-angle "$V2_LIB" "$RENDER"; then
  log "FACETEST OK via V2 ANGLE EGL"
elif try_variant V3-probe "$V1_LIB" "$PROBE"; then
  log "FACETEST OK via V3 probe (denoiser+compositor patch)"
else
  log "ALL 3 EGL variants failed — releasing"
  echo "FACETEST-FAIL $(date '+%F %T')Z" > "$W/RENDER-FAIL"
  rm -f "$LOCK/owner" "$LOCK/adri-454-walk"
  exit 2
fi
echo "TEST-READY $(date '+%F %T')Z" > "$W/TEST-READY"
rm -f "$LOCK/owner" "$LOCK/adri-454-walk"
log "TEST-READY written, lock released, stage1b done"
exit 0
