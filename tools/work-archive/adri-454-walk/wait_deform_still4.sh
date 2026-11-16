#!/bin/bash
# Adri 454 walk — STAGE 1d waiter (Worker B, 2026-11-06 ~04:05 UTC).
# Stage 1c result: CUBE probe OK rc=0 (Cycles CPU renders a trivial scene
# with stub EGL, NO EGL lines in its log) -> breakage is BLEND-SPECIFIC.
# Workbench still ALSO segfaulted 139 (Workbench needs GL/EGL too).
# V1/V3 segfault, V2 abort, noegl abort — 6 failed still attempts total.
# This stage bisects (one claim, separate Blender per probe so a crash
# loses only that probe):
#   P1 inventory (no render): images + scene settings as JSON.
#   P2 plain: Cycles CPU, denoising OFF, persistent OFF, frame 504.
#      If it renders -> TEST-READY (plain Cycles still; the face gate is
#      geometry, the bright setup is cosmetic).
#   P3 frame1: full render_clip.py setup at frame 1 (frame-specificity).
#   P4 notex: plain + all image filepaths blanked, frame 504.
#      If it renders -> a texture file is the crasher.
# First frame-504 still produced wins -> TEST-READY, release, exit 0.
# All fail -> FACETEST-FAIL + probe summary, release, exit 2.
# Same slot discipline as before (2 free checks, mem > 3 GB, claim+verify).
set -u
W=/home/hatch/workspace/adri-454-walk
LOG="$W/wait_deform_still4.log"
LOCK=/home/hatch/workspace/BLENDER-LOCK
BLENDER=/home/hatch/workspace/blender/blender-5.2.0-linux-x64/blender
RENDER=/home/hatch/workspace/models-do-top15/scripts/render_clip.py
PROBE="$W/render_probe.py"
BLEND=/home/hatch/workspace/models-do-top15/out/v454-adri.blend
STUB_LIB=/home/hatch/workspace/video-mocap/lib
START=$(date +%s)
DEADLINE_S=${WAIT_DEADLINE_S:-$((START + 7200))}
log() { echo "$(date '+%F %T') $*" >> "$LOG"; }
log "STAGE1d START deadline_slot=$(date -d @$DEADLINE_S '+%F %T')Z"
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

mkdir -p "$W/test-stills"

# --- P1 inventory (no render) ---
log "P1 inventory start"
LD_LIBRARY_PATH="$STUB_LIB" "$BLENDER" -t 2 --background "$BLEND" --python "$PROBE" -- \
  --mode inventory > "$W/probe_inventory.log" 2>&1
log "P1 inventory exit=$?"
grep -m1 '"mode": "inventory"' "$W/probe_inventory.log" | head -c 2000 >> "$LOG"; echo >> "$LOG"

# --- P2 plain Cycles CPU denoise-off frame 504 ---
rm -f "$W/test-stills/frame_0504.png"
log "P2 plain start"
LD_LIBRARY_PATH="$STUB_LIB" "$BLENDER" -t 4 --background "$BLEND" --python "$PROBE" -- \
  --mode plain --out "$W/test-stills/frame_0504.png" > "$W/probe_plain.log" 2>&1
log "P2 plain exit=$? still=$([ -f "$W/test-stills/frame_0504.png" ] && echo YES || echo NO)"
if [ -f "$W/test-stills/frame_0504.png" ]; then
  echo "TEST-READY $(date '+%F %T')Z PLAIN-CYCLES" > "$W/TEST-READY"
  rm -f "$LOCK/owner" "$LOCK/adri-454-walk"
  log "TEST-READY (plain Cycles still) written, lock released, stage1d done"
  exit 0
fi

# --- P3 full setup at frame 1 (frame-specificity) ---
rm -f "$W/test-stills/frame_0001.png"
log "P3 frame1 start"
LD_LIBRARY_PATH="$STUB_LIB" "$BLENDER" -t 4 --background "$BLEND" --python "$RENDER" -- \
  --model adri --out-dir "$W/test-stills" --start 1 --end 1 \
  --res 540x960 --samples 32 > "$W/probe_frame1.log" 2>&1
log "P3 frame1 exit=$? still=$([ -f "$W/test-stills/frame_0001.png" ] && echo YES || echo NO)"

# --- P4 notex plain frame 504 ---
rm -f "$W/test-stills/frame_0504.png"
log "P4 notex start"
LD_LIBRARY_PATH="$STUB_LIB" "$BLENDER" -t 4 --background "$BLEND" --python "$PROBE" -- \
  --mode notex --out "$W/test-stills/frame_0504.png" > "$W/probe_notex.log" 2>&1
log "P4 notex exit=$? still=$([ -f "$W/test-stills/frame_0504.png" ] && echo YES || echo NO)"
if [ -f "$W/test-stills/frame_0504.png" ]; then
  echo "TEST-READY $(date '+%F %T')Z NOTEX" > "$W/TEST-READY"
  rm -f "$LOCK/owner" "$LOCK/adri-454-walk"
  log "TEST-READY (notex still) written, lock released, stage1d done"
  exit 0
fi

log "ALL probes failed — releasing"
echo "FACETEST-FAIL $(date '+%F %T')Z" > "$W/RENDER-FAIL"
rm -f "$LOCK/owner" "$LOCK/adri-454-walk"
exit 2
