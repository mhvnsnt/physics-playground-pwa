#!/bin/bash
# W1 feet-end CLOSED re-render — full 236-frame clip, orbit camera,
# dist x 2/3. Pond labia-realism build 2026-11-08. Run ONLY while holding
# ~/workspace/BLENDER-LOCK. Chunks of 16 frames (Blender source numbers
# 1868-2103); each chunk is a separate Blender invocation with a FIXED
# camera (--cam-start 1868 --cam-end 2103 --frame-max-extent).
# Output: NEW dir frames-w1-feetend-closed/ (never the old zoom dir).
# FIRST-CHUNK GATE: run with START=1868 END=1883 first, inspect f1868
# (closed at rest?) before running the rest — see build/README.
set -u
BLENDER=~/workspace/blender/blender-5.2.0-linux-x64/blender
BLEND=~/workspace/pond-boots-work/labia-realism/build/v471-pond-v8closed.blend
SCRIPT=~/workspace/pond-boots-work/labia-realism/build/render_clip_orbit_zoom_closed.py
OUT=~/workspace/pond-boots-work/w1-smoothing/frames-w1-feetend-closed
TEX=~/workspace/pond-boots-work/wh-source/intake/textures
LOG=~/workspace/pond-boots-work/labia-realism/build/render_pond_closed.log
mkdir -p "$OUT"
df -h /home/hatch | tee -a "$LOG"
START=${START:-1868}; END=${END:-2103}; CHUNK=16
missing_in_range() {
  local s=$1 e=$2 n=0 f
  for ((f=s; f<=e; f++)); do
    [ -f "$OUT/frame_$(printf '%04d' $f).png" ] || n=$((n+1))
  done
  echo $n
}
s=$START
while [ $s -le $END ]; do
  e=$((s + CHUNK - 1)); [ $e -gt $END ] && e=$END
  attempt=1
  while true; do
    echo "CHUNK $s..$e attempt $attempt start $(date +%H:%M:%S)" | tee -a "$LOG"
    "$BLENDER" -b "$BLEND" --python "$SCRIPT" -- \
      --model pond --out-dir "$OUT" --start $s --end $e \
      --res 540x960 --samples 32 --tex-dir "$TEX" \
      --cam-start $START --cam-end $END --frame-max-extent \
      --dist-scale 0.667 >> "$LOG" 2>&1
    rc=$?
    miss=$(missing_in_range $s $e)
    echo "CHUNK $s..$e attempt $attempt done $(date +%H:%M:%S) rc=$rc missing=$miss" | tee -a "$LOG"
    if [ "$miss" -eq 0 ]; then break; fi
    if [ $attempt -ge 3 ]; then
      echo "CHUNK $s..$e FAILED after 3 attempts (rc=$rc missing=$miss) — stopping" | tee -a "$LOG"
      echo "CHUNK FAILED" | tee -a "$LOG"
      df -h /home/hatch | tee -a "$LOG"
      exit 1
    fi
    echo "CHUNK $s..$e missing $miss frames — retrying in 60s (disk quota may clear)" | tee -a "$LOG"
    sleep 60
    attempt=$((attempt+1))
  done
  s=$((e + 1))
done
total=$(ls "$OUT"/frame_*.png | wc -l)
echo "ALL CHUNKS DONE $(date +%H:%M:%S) frames=$total" | tee -a "$LOG"
[ "$total" -ne 236 ] && { echo "FRAME COUNT WRONG: $total != 236" | tee -a "$LOG"; exit 1; }
exit 0
