#!/bin/bash
cd ~/workspace/video-mocap
for v in 211 213 214 215 216 217 218; do
  echo "=== START $v $(date -u +%FT%TZ) ===" >> resume211_218.log
  LD_LIBRARY_PATH=~/workspace/video-mocap/lib ~/workspace/video-mocap/venv/bin/python video$v/track$v.py >> resume211_218.log 2>&1
  echo "=== EXIT $v code=$? $(date -u +%FT%TZ) ===" >> resume211_218.log
done
echo "=== ALL DONE $(date -u +%FT%TZ) ===" >> resume211_218.log
