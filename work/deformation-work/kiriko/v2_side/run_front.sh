#!/bin/bash
# One frame per Blender process, belly-only stripped blend, resume-safe.
# Waits for >=3000 MB available before each frame; never kills siblings.
D=/home/hatch/workspace/deformation-work/kiriko/v2_side
BL=/home/hatch/workspace/blender/blender-5.2.0-linux-x64/blender
FAILED=""
for f in $(seq 1 2 59); do
  OUT=$(printf "$D/frames_front/frame_%04d.png" $f)
  if [ -f "$OUT" ]; then echo "SKIP existing $f"; continue; fi
  for i in $(seq 1 60); do
    AVAIL=$(free -m | awk '/^Mem:/{print $7}')
    if [ "$AVAIL" -ge 3000 ]; then break; fi
    echo "$(date -u +%H:%M) frame $f waiting, available=${AVAIL}MB" >> $D/oneframes_front.log
    sleep 60
  done
  echo "FRAME $f start available=$(free -m | awk '/^Mem:/{print $7}')MB" | tee -a $D/oneframes_front.log
  $BL -b -t 2 --python $D/render_one_front.py -- $f "$OUT" > $D/one_$f.log 2>&1
  RC=$?
  if [ $RC -ne 0 ] || [ ! -f "$OUT" ]; then
    echo "FRAME $f first try failed rc=$RC, retry -t 1 once" | tee -a $D/oneframes_front.log
    $BL -b -t 1 --python $D/render_one_front.py -- $f "$OUT" > $D/one_${f}_retry.log 2>&1
    RC=$?
  fi
  if [ -f "$OUT" ]; then echo "FRAME $f DONE rc=$RC" | tee -a $D/oneframes_front.log;
  else echo "FRAME $f FAILED rc=$RC" | tee -a $D/oneframes_front.log; FAILED="$FAILED $f"; fi
done
echo "FAILED_FRAMES:$FAILED" | tee $D/oneframes_front_done.txt
# Assemble with correct timing even if frames are missing: each existing
# frame holds until the next existing frame (nominal step = 2 source frames).
python3 - "$D" <<'PY'
import os, sys, glob
D = sys.argv[1]
files = sorted(glob.glob(os.path.join(D, "frames", "frame_*.png")))
frames = [int(os.path.basename(f)[6:10]) for f in files]
with open(os.path.join(D, "concat_front.txt"), "w") as fh:
    for i, f in enumerate(files):
        nxt = frames[i+1] if i+1 < len(frames) else frames[i] + 2
        dur = (nxt - frames[i]) / 24.0
        fh.write(f"file '{f}'\nduration {dur:.4f}\n")
    if files:
        fh.write(f"file '{files[-1]}'\n")
print("assembling", len(files), "frames, missing:", [f for f in range(1, 60, 2) if f not in frames])
PY
ffmpeg -y -v error -f concat -safe 0 -i $D/concat_front.txt -c:v libx264 -pix_fmt yuv420p $D/kiriko_belly_poke_front.mp4
ffprobe -v error -show_entries format=duration,size -show_entries stream=width,height,nb_frames,avg_frame_rate -of default=noprint_wrappers=1 $D/kiriko_belly_poke_front.mp4 > $D/video_probe_front.txt 2>&1
cat $D/video_probe_front.txt >> $D/oneframes_front_done.txt
echo "VIDEO_DONE" | tee -a $D/oneframes_front_done.txt
