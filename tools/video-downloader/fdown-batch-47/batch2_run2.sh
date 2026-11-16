#!/bin/bash
# Batch 2 resumed runner: v041 (h264 working copy), then v033 + v030 in ranges (reboot-safe checkpoints).
export LD_LIBRARY_PATH=/home/hatch/workspace/video-mocap/lib
PY=/home/hatch/workspace/video-mocap/venv/bin/python
VM=/home/hatch/workspace/video-mocap
B=/home/hatch/workspace/fdown-batch-47
LOG=$B/batch2_run2.log
# --- v041 ---
if [ ! -f $VM/video041/v041_pose.csv ]; then
  echo "=== START v041b $(date) ===" >> "$LOG"
  ( cd $VM/video041 && $PY track041b.py > track041b.log 2>&1 )
  tail -3 $VM/video041/track041b.log >> "$LOG"
  echo "=== END v041b $(date) ===" >> "$LOG"
else echo "v041 already tracked, skip" >> "$LOG"; fi
# --- v033 ranges ---
if [ ! -f $VM/video033/v033_pose.csv ]; then
  echo "=== START v033 ranges $(date) ===" >> "$LOG"
  ( cd $VM/video033 && $PY track_range.py v033.mp4 0 1546 v033q1 > track_range_q1.log 2>&1 )
  ( cd $VM/video033 && $PY track_range.py v033.mp4 1546 3092 v033q2 > track_range_q2.log 2>&1 )
  ( cd $VM/video033 && $PY track_range.py v033.mp4 3092 4638 v033q3 > track_range_q3.log 2>&1 )
  ( cd $VM/video033 && $PY track_range.py v033.mp4 4638 999999 v033q4 > track_range_q4.log 2>&1 )
  python3 $B/batch2_merge.py 033 v033q1 v033q2 v033q3 v033q4 >> "$LOG" 2>&1
  echo "=== END v033 $(date) ===" >> "$LOG"
else echo "v033 already tracked, skip" >> "$LOG"; fi
# --- v030 ranges ---
if [ ! -f $VM/video030/v030_pose.csv ]; then
  echo "=== START v030 ranges $(date) ===" >> "$LOG"
  ( cd $VM/video030 && $PY track_range.py v030.mp4 0 1758 v030q1 > track_range_q1.log 2>&1 )
  ( cd $VM/video030 && $PY track_range.py v030.mp4 1758 3516 v030q2 > track_range_q2.log 2>&1 )
  ( cd $VM/video030 && $PY track_range.py v030.mp4 3516 5274 v030q3 > track_range_q3.log 2>&1 )
  ( cd $VM/video030 && $PY track_range.py v030.mp4 5274 999999 v030q4 > track_range_q4.log 2>&1 )
  python3 $B/batch2_merge.py 030 v030q1 v030q2 v030q3 v030q4 >> "$LOG" 2>&1
  echo "=== END v030 $(date) ===" >> "$LOG"
else echo "v030 already tracked, skip" >> "$LOG"; fi
echo "ALL BATCH2 RUN2 DONE $(date)" >> "$LOG"
