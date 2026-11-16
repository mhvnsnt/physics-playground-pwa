#!/bin/bash
cd ~/workspace/video-mocap
for n in 330 331 332; do
  echo "== encoding $n $(date) ==" >> encode330_332.log
  ffmpeg -y -v error -i video$n/v$n.mp4 -c:v libx264 -pix_fmt yuv420p -c:a aac video$n/v$n-h264.mp4 >> encode330_332.log 2>&1
  echo "$n exit $? size $(stat -c%s video$n/v$n-h264.mp4 2>/dev/null)" >> encode330_332.log
done
echo "ALL DONE" >> encode330_332.log
