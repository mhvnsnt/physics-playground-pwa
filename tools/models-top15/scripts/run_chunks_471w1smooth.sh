#!/bin/bash
# Chunked Cycles render driver for Pond 471 W1 SMOOTH + YAW45 (v5smooth bake,
# armature yaw -45 deg about world Z, feet toward camera / head away).
# Copy of run_chunks_471w2.sh with the W1 camera range (1868..2103) and
# render_clip_v2.py (fixed camera: --cam-start/--cam-end = full clip range,
# --frame-max-extent). Renders in 16-frame chunks, one Blender invocation
# per chunk, resuming by frame existence. A zero-frame chunk is retried
# once after 60 s. Caller must hold ~/workspace/BLENDER-LOCK.
# Usage:
#   ./run_chunks_471w1smooth.sh <baked.blend> <model> <frames-dir> <start> <end> <chunk> [tex-dir]
set -u
BLEND="${1:?baked blend}"; MODEL="${2:?model}"; FRAMES="${3:?frames dir}"
START="${4:?start}"; END="${5:?end}"; CHUNK="${6:?chunk}"
TEX="${7:-}"
BLENDER=~/workspace/blender/blender-5.2.0-linux-x64/blender
RENDER=~/workspace/models-do-top15/scripts/render_clip_v2.py
mkdir -p "$FRAMES"
count() { ls "$FRAMES"/frame_*.png 2>/dev/null | wc -l; }
claim_guard() {
  [ -d /home/hatch/workspace/BLENDER-LOCK ] || { echo "NO LOCK — aborting, re-run driver later"; exit 1; }
  if pgrep -x blender >/dev/null; then echo "foreign Blender still up — aborting, re-run driver later"; exit 1; fi
}
S=$START
while [ "$S" -le "$END" ]; do
  E=$(( S + CHUNK - 1 )); [ "$E" -gt "$END" ] && E=$END
  MISSING=0
  for f in $(seq "$S" "$E"); do
    [ -f "$FRAMES/frame_$(printf %04d $f).png" ] || MISSING=$(( MISSING + 1 ))
  done
  if [ "$MISSING" -eq 0 ]; then echo "CHUNK $S..$E already done"; S=$(( E + 1 )); continue; fi
  for _ in $(seq 1 12); do
    OTHERS=$(ps aux | grep -i "[b]lender" | grep -v "$$" | wc -l)
    [ "$OTHERS" -eq 0 ] && break
    sleep 10
  done
  claim_guard
  BEFORE=$(count)
  echo "CHUNK $S..$E start $(date +%H:%M:%S) frames_before=$BEFORE"
  TEXARG=(); [ -n "$TEX" ] && TEXARG=(--tex-dir "$TEX")
  "$BLENDER" -t 4 --background "$BLEND" --python "$RENDER" -- \
    --model "$MODEL" --out-dir "$FRAMES" --start "$S" --end "$E" \
    --res 540x960 --samples 32 --cam-start 1868 --cam-end 2103 --frame-max-extent "${TEXARG[@]}" 2>&1 | \
    grep -E "RENDER_PROGRESS|RENDER_DONE|Error|Traceback" | tail -5
  AFTER=$(count)
  echo "CHUNK $S..$E done $(date +%H:%M:%S) new=$(( AFTER - BEFORE )) total=$AFTER"
  if [ "$(( AFTER - BEFORE ))" -eq 0 ]; then
    echo "CHUNK $S..$E produced ZERO frames (likely killed) — retry in 60 s"
    sleep 60
    claim_guard
    BEFORE2=$(count)
    "$BLENDER" -t 4 --background "$BLEND" --python "$RENDER" -- \
      --model "$MODEL" --out-dir "$FRAMES" --start "$S" --end "$E" \
      --res 540x960 --samples 32 --cam-start 1868 --cam-end 2103 --frame-max-extent "${TEXARG[@]}" 2>&1 | \
      grep -E "RENDER_PROGRESS|RENDER_DONE|Error|Traceback" | tail -5
    AFTER2=$(count)
    echo "CHUNK $S..$E retry done new=$(( AFTER2 - BEFORE2 )) total=$AFTER2"
    [ "$(( AFTER2 - BEFORE2 ))" -eq 0 ] && echo "CHUNK $S..$E FAILED twice — moving on, re-run driver later to fill gap"
  fi
  S=$(( E + 1 ))
done
echo "CHUNKS DONE total=$(count) / $(( END - START + 1 ))"
