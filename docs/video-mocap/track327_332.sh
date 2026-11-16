#!/bin/bash
cd ~/workspace/video-mocap
export LD_LIBRARY_PATH=/home/hatch/workspace/video-mocap/lib
for n in 327 328 329 330 331 332; do
  echo "== tracking $n $(date) ==" >> track327_332.log
  if ls video$n/vpose.csv >/dev/null 2>&1; then echo "$n already has CSVs, skipping" >> track327_332.log; continue; fi
  ~/workspace/video-mocap/venv/bin/python video$n/track$n.py >> track327_332.log 2>&1
  echo "$n tracker exit $? $(date)" >> track327_332.log
done
echo "ALL TRACKING DONE" >> track327_332.log
