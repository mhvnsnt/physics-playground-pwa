#!/bin/bash
# Sequential tracker runner for batch 2 (resumed after service restart).
# Skips videos whose pose CSV already exists. Giants 033, 030 last. Logs in workspace.
export LD_LIBRARY_PATH=/home/hatch/workspace/video-mocap/lib
PY=/home/hatch/workspace/video-mocap/venv/bin/python
VM=/home/hatch/workspace/video-mocap
LOG=/home/hatch/workspace/fdown-batch-47/batch2_run.log
for n in 035 040 041 042 045 046 047 033 030; do
  d=$VM/video$n
  if [ -f "$d/v$n"_pose.csv ]; then echo "v$n already tracked, skip" >> "$LOG"; continue; fi
  echo "=== START v$n $(date) ===" >> "$LOG"
  ( cd "$d" && $PY track$n.py > track$n.log 2>&1 )
  echo "=== END v$n $(date) ===" >> "$LOG"
  tail -3 "$d/track$n.log" >> "$LOG"
done
echo "ALL BATCH2 TRACKING DONE $(date)" >> "$LOG"
