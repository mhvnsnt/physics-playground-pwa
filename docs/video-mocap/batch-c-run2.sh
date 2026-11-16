#!/bin/bash
cd ~/workspace/video-mocap
for d in video139 video136 video217; do
  echo "===== START $d $(date) ====="
  LD_LIBRARY_PATH=~/workspace/video-mocap/lib ~/workspace/video-mocap/venv/bin/python mocap_pipeline.py $d --only clean,recover,regions,overlay,gate 2>&1
  echo "===== END $d exit=$? $(date) ====="
done
echo "ALL DONE $(date)"
