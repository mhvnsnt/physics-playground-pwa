#!/bin/bash
set -u
declare -A M=( [392]=6754b41548543 [393]=645628dce158d [394]=66a46f529f2fb [395]=69c93c8c9dc32 [396]=699621a7a7bf1 )
for n in 392 393 394 395 396; do
  vk=${M[$n]}; d=/home/hatch/workspace/video-mocap/video$n
  printf 'Claimed by Acts-25 lane 4 (gaping) agent. Video %s: Pornhub viewkey %s (public free video, yt-dlp discovery via platform search; duplicate-checked against MASTER-INDEX viewkeys).\n' "$n" "$vk" > $d/CLAIM.txt
  if [ ! -s $d/v$n.mp4 ]; then
    echo "=== downloading video $n viewkey $vk ==="
    timeout 900 python3 -m yt_dlp --no-playlist -f "best[ext=mp4]/best" -o "$d/v$n.mp4" "https://www.pornhub.com/view_video.php?viewkey=$vk" 2>&1 | tail -5
  fi
  if [ -s $d/v$n.mp4 ]; then
    ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,duration -show_entries format=size,duration -of default=noprint_wrappers=1 "$d/v$n.mp4" > $d/INFO.txt 2>&1
    sha256sum "$d/v$n.mp4" >> $d/INFO.txt
    echo "OK $n: $(stat -c%s $d/v$n.mp4) bytes"
  else
    echo "FAIL $n: no file"
  fi
done
