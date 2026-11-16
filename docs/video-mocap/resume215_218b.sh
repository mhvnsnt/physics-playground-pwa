#!/bin/bash
cd ~/workspace/video-mocap
for v in 215 218; do
  echo "=== START $v $(date -u +%FT%TZ) ===" >> resume215_218b.log
  LD_LIBRARY_PATH=~/workspace/video-mocap/lib ~/workspace/video-mocap/venv/bin/python video$v/track$v.py >> resume215_218b.log 2>&1
  echo "=== EXIT $v code=$? $(date -u +%FT%TZ) ===" >> resume215_218b.log
done
echo "=== ALL DONE $(date -u +%FT%TZ) ===" >> resume215_218b.log
