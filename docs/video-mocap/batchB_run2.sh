#!/bin/bash
cd ~/workspace/video-mocap
export LD_LIBRARY_PATH=~/workspace/video-mocap/lib
for d in video006 video172 video040 video171; do
  echo "===== START $d $(date +%H:%M:%S) ====="
  ~/workspace/video-mocap/venv/bin/python mocap_pipeline.py $d --only clean,recover,regions,overlay,gate 2>&1 | tail -30
  echo "===== END $d exit=$? $(date +%H:%M:%S) ====="
done
echo "===== ALL DONE $(date +%H:%M:%S) ====="
