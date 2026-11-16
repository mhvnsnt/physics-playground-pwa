#!/bin/bash
# Qhala lane 153 chunk driver — resume by frame existence.
# Run under ~/workspace/BLENDER-LOCK (claimed by the lane agent).
# If the VM restarts mid-chunk, re-run this script: finished frames are
# skipped by render_seq_qhala.py, so a killed chunk loses ~1 frame.
# Usage: ./render_153_chunks.sh   (logs to v153_chunks.log)
cd /home/hatch/workspace/models-do-top15/qhala-lane || exit 1
LOG=v153_chunks.log
BL=/home/hatch/workspace/blender/blender-5.2.0-linux-x64/blender
[ -d /home/hatch/workspace/BLENDER-LOCK ] || { echo "NO LOCK — refusing to start" | tee -a "$LOG"; exit 1; }
for chunk in "1 200" "201 400" "401 600" "601 800" "801 1000" "1001 1200" "1201 1400" "1401 1600" "1601 1800" "1801 1917"; do
  set -- $chunk; s=$1; e=$2
  # skip the chunk if every frame already exists
  missing=0
  for ((f=s; f<=e; f++)); do
    [ -f "v153_frames/frame_$(printf %04d $f).png" ] || { missing=1; break; }
  done
  if [ "$missing" = 0 ]; then echo "CHUNK $s..$e already done $(date)" | tee -a "$LOG"; continue; fi
  # never run against a foreign Blender: wait while one is up.
  # BUGFIX 2026-11-05 (333 lane, verified 14:35): the old check
  # `pgrep -af blender | grep -v v153_qhala | grep -q blender` matched
  # ANY process whose cmdline merely contains the word "blender" —
  # including other lanes' waiter shells and the grep in the check
  # itself — so it reported "foreign blender up" forever (30 x 60 s
  # burned before chunk 1, with no Blender running). Match the process
  # NAME instead: only the real Blender binary is named "blender";
  # waiter shells, grep and this shell never match.
  for _ in $(seq 1 30); do
    if pgrep -x blender >/dev/null; then
      echo "foreign blender up, waiting 60s $(date)" | tee -a "$LOG"; sleep 60
    else break; fi
  done
  # FALL-THROUGH GUARD 2026-11-05 (Adri 454 walk job / coordinator):
  # the wait loop above falls through after 30 iterations even if a
  # foreign Blender is still up, and the lock was only checked once at
  # the top of the script. At chunk start no own Blender runs, so any
  # `blender` process is foreign — abort the chunk instead of launching
  # a second Blender. Re-run the driver later; resume is by frame
  # existence, so nothing is lost.
  [ -d /home/hatch/workspace/BLENDER-LOCK ] || { echo "NO LOCK — aborting chunk, re-run driver later" | tee -a "$LOG"; exit 1; }
  if pgrep -x blender >/dev/null; then echo "foreign Blender still up after wait — aborting chunk, re-run driver later" | tee -a "$LOG"; exit 1; fi
  echo "CHUNK $s..$e start $(date)" | tee -a "$LOG"
  "$BL" -b -t 4 --python render_seq_qhala.py -- v153_qhala.blend v153_frames "$s" "$e" >> "$LOG" 2>&1
  rc=$?
  echo "CHUNK $s..$e done $(date) rc=$rc" | tee -a "$LOG"
  [ "$rc" != 0 ] && { echo "CHUNK $s..$e FAILED rc=$rc — stopping driver" | tee -a "$LOG"; exit "$rc"; }
done
echo "ALL_CHUNKS_DONE $(date)" | tee -a "$LOG"
