#!/bin/bash
# Wait for a QUIET window (do NOT kill sibling jobs), then render v2 side.
# Writes DONE or FAIL marker + assembled video when finished.
D=/home/hatch/workspace/deformation-work/kiriko/v2_side
BL=/home/hatch/workspace/blender/blender-5.2.0-linux-x64/blender
echo "v2side: waiting for available RAM >= 3800 MB (sibling jobs still running are left alone)" | tee $D/wait.log
for i in $(seq 1 180); do
  AVAIL=$(free -m | awk '/^Mem:/{print $7}')
  echo "$(date -u +%H:%M) available=${AVAIL}MB (need 3800)" >> $D/wait.log
  if [ "$AVAIL" -ge 3800 ]; then break; fi
  sleep 120
done
AVAIL=$(free -m | awk '/^Mem:/{print $7}')
echo "v2side: starting Blender, available=${AVAIL}MB" | tee -a $D/wait.log
$BL -b -t 2 --python $D/render_side_textured.py > $D/blender.log 2>&1
RC=$?
echo "v2side: Blender exit $RC" | tee -a $D/wait.log
if [ $RC -ne 0 ] || [ ! -f $D/v2side_measure.json ]; then
  echo "v2side: first attempt failed (rc=$RC), retry once at 512px/32 samples" | tee -a $D/wait.log
  V2SIDE_RES=512 V2SIDE_SAMPLES=32 $BL -b -t 2 --python $D/render_side_textured.py > $D/blender_retry.log 2>&1
  RC=$?
  echo "v2side: retry Blender exit $RC" | tee -a $D/wait.log
fi
if [ $RC -eq 0 ] && [ -f $D/v2side_measure.json ]; then
  ls $D/frames/*.png | wc -l > $D/frame_count.txt
  ffmpeg -y -v error -framerate 24 -i $D/frames/frame_%04d.png -c:v libx264 -pix_fmt yuv420p $D/kiriko_belly_poke_side_textured.mp4
  ffprobe -v error -show_entries format=duration,size -show_entries stream=width,height,nb_frames,avg_frame_rate -of default=noprint_wrappers=1 $D/kiriko_belly_poke_side_textured.mp4 > $D/video_probe.txt 2>&1
  echo "DONE rc=$RC frames=$(cat $D/frame_count.txt)" | tee $D/DONE.txt
  cat $D/video_probe.txt >> $D/DONE.txt
else
  echo "FAIL rc=$RC (see blender.log / blender_retry.log tail)" | tee $D/FAIL.txt
  tail -30 $D/blender.log >> $D/FAIL.txt 2>/dev/null
  tail -30 $D/blender_retry.log >> $D/FAIL.txt 2>/dev/null
fi
