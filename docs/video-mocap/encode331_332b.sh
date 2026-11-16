#!/bin/bash
cd ~/workspace/video-mocap
for n in 331 332; do
  echo "== encoding $n $(date) ==" >> encode331_332b.log
  ffmpeg -y -v error -i video$n/v$n.mp4 -c:v libx264 -pix_fmt yuv420p -c:a aac video$n/v$n-h264.mp4 >> encode331_332b.log 2>&1
  echo "$n exit $? size $(stat -c%s video$n/v$n-h264.mp4 2>/dev/null)" >> encode331_332b.log
  ffprobe -v error -show_entries format=duration -of csv=p=0 video$n/v$n-h264.mp4 >> encode331_332b.log 2>&1
done
echo "ALL DONE" >> encode331_332b.log
