#!/bin/bash
cd ~/workspace/video-mocap
for vid in 052 085 011 141 150 132; do
  d="video${vid}"
  echo "===== START v$vid $(date +%H:%M:%S) ====="
  LD_LIBRARY_PATH=~/workspace/video-mocap/lib ~/workspace/video-mocap/venv/bin/python mocap_pipeline.py "$d" --only clean,recover,regions,overlay,gate 2>&1 | tail -30
  echo "===== END v$vid exit=$? $(date +%H:%M:%S) ====="
done
echo "ALL DONE"
