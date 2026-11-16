#!/bin/bash
# run_fix_v2d_guarded.sh — hold the adri-deform claim, wait for the
# sibling export Blender to exit plus a 60 s quiet window (2 x 30 s
# checks: no blender AND MemAvailable > 3 GB), verify the claim is
# still mine, then run fix_v2d immediately. One short line per check.
# The claim marker is rewritten with THIS script's live pid so the
# marker never points at a dead shell.
LOG=~/workspace/adri-deform-work/run_fix_v2d_guarded.log
: > "$LOG"
MYPID=$$
echo "adri-deform pid=$MYPID started=$(date -u +%FT%TZ)" > ~/workspace/BLENDER-LOCK/adri-deform
if ! grep -q "pid=$MYPID" ~/workspace/BLENDER-LOCK/adri-deform; then
  echo "CLAIM_NOT_HELD" | tee -a "$LOG"; exit 1
fi
echo "$(date '+%H:%M:%S') CLAIM_HELD pid=$MYPID" | tee -a "$LOG"
FREE=0
for i in $(seq 1 120); do
  B=$(pgrep -x blender | tr '\n' ' ')
  A=$(awk '/MemAvailable/{print $2}' /proc/meminfo)
  if [ -z "$B" ] && [ "$A" -gt 3000000 ]; then
    FREE=$((FREE+1))
    echo "$(date '+%H:%M:%S') QUIET $FREE/2 avail=${A}kB" | tee -a "$LOG"
    if [ "$FREE" -ge 2 ]; then break; fi
  else
    FREE=0
    echo "$(date '+%H:%M:%S') BUSY b=[$B] avail=${A}kB" | tee -a "$LOG"
  fi
  sleep 30
done
if [ "$FREE" -lt 2 ]; then echo TIMEOUT | tee -a "$LOG"; exit 1; fi
if ! grep -q "pid=$MYPID" ~/workspace/BLENDER-LOCK/adri-deform; then
  echo "CLAIM_LOST" | tee -a "$LOG"; exit 1
fi
B=$(pgrep -x blender | tr '\n' ' ')
if [ -n "$B" ]; then echo "ABORT_SIBLING_RUNNING b=[$B]" | tee -a "$LOG"; exit 1; fi
echo "$(date '+%H:%M:%S') LAUNCH fix_v2d" | tee -a "$LOG"
env -u LD_LIBRARY_PATH ~/workspace/blender/blender-5.2.0-linux-x64/blender -b -t 1 -noaudio --python ~/workspace/adri-deform-work/fix_v2d.py > ~/workspace/adri-deform-work/fix_v2d_run.log 2>&1
echo "FIX_V2D_EXIT=$?" | tee -a "$LOG"
cat ~/workspace/adri-deform-work/fix_v2d_progress.txt | tee -a "$LOG"
ls -lh ~/workspace/adri-deform-work/adri_deform_work4.blend 2>&1 | tee -a "$LOG"
echo DONE | tee -a "$LOG"
