#!/bin/bash
# W1 feet-end COMBINED re-render (v10 full-body life + pelvic closed) — full
# 236-frame clip, orbit camera, dist x 2/3. Pond full-body life build 2026-11-08.
# Run ONLY while holding ~/workspace/BLENDER-LOCK, and ONLY after the build
# order below is complete. Chunks of 16 frames (Blender source numbers
# 1868-2103); each chunk is a separate Blender invocation with a FIXED
# camera (--cam-start 1868 --cam-end 2103 --frame-max-extent).
#
# BUILD ORDER (one combined clip — never two competing renders):
#   1. probe_fullbody_v10.py on the v7 bake (+ probe_pond_pelvis.py) — SHARE
#      ONE lock hold for both probes; both are read-only, minutes each.
#   2. retarget_top15_v10.py (fresh-retarget order) OR curve surgery in
#      life_layers_v10.py (layers-on-v8closed order) — parent decides.
#      Set --situp-share / --hip-z-scale ONLY from the probe numbers.
#   3. build_pond_pelvic.py on the v10 bake (re-run; its --probe/--out args
#      support it — re-measure the thigh dead-zone angle from the v10 bake
#      first) OR reuse the v8closed blend if the layers order was chosen.
#   4. life_layers_v10.py on the pelvic-built blend -> v471-pond-v10life.blend
#   5. THIS script renders v471-pond-v10life.blend -> frames-w1-feetend-v10/
#   6. Verify by watching end to end (all 236 frames, consecutive sheets,
#      overlay in motion) against the pass bars in the build report.
#
# FIRST-CHUNK GATE: run with START=1868 END=1883 first, inspect f1868
# (closed at rest? back on the step? feet on the floor? elbow right?)
# before running the rest.
# Render script: the pelvic agent's render_clip_orbit_zoom_closed.py — it
# already keys pelvic props closed + life on per frame, and is blend-agnostic.
# The floor/step props live IN the v10life blend (built by life_layers_v10.py),
# so no render-script change is needed for them.
set -u
BLENDER=~/workspace/blender/blender-5.2.0-linux-x64/blender
BLEND=${BLEND:-~/workspace/pond-boots-work/w1-smoothing/v471-pond-v10life.blend}
SCRIPT=~/workspace/pond-boots-work/labia-realism/build/render_clip_orbit_zoom_closed.py
OUT=~/workspace/pond-boots-work/w1-smoothing/frames-w1-feetend-v10
TEX=~/workspace/pond-boots-work/wh-source/intake/textures
LOG=~/workspace/pond-boots-work/w1-smoothing/render_v10.log
[ -f "$BLEND" ] || { echo "BLEND MISSING: $BLEND — build it first (steps 1-4 above)"; exit 1; }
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
# encode (same settings as the v7 feet-end clip)
ffmpeg -y -loglevel error -framerate 30 -i "$OUT/frame_%04d.png" \
  -c:v libx264 -pix_fmt yuv420p ~/workspace/models-do-top15/out/v471-pond-thrusts-v10-feetend.mp4 \
  && echo "ENCODED v471-pond-thrusts-v10-feetend.mp4"
exit 0
