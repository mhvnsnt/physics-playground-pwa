#!/bin/bash
# Adri 143 face-test render, v2: LD_LIBRARY_PATH EGL fix + CPU + GPENCIL hide,
# wait for competing Blenders (up to 60 min), chunked resume-safe renders.
set -u
BASE=~/workspace/video-mocap/video143/animation/adri
BLEND=$BASE/adri_face.blend
SCRIPT=~/workspace/video-mocap/video143/animation/render_lowmem_egl.py
OUTDIR=$BASE/video_frames
LOG=$BASE/render_video_v2.log
BLENDER=~/workspace/blender/blender-5.2.0-linux-x64/blender
export LD_LIBRARY_PATH=~/workspace/video-mocap/lib:~/workspace/blender/blender-5.2.0-linux-x64/lib
exec >>"$LOG" 2>&1
echo "=== render_video_v2 started $(date) ==="
echo "LD_LIBRARY_PATH=$LD_LIBRARY_PATH"
ls -la ~/workspace/video-mocap/lib/libEGL.so.1
# Wait for competing Blender processes (other than this script's children)
for i in $(seq 1 60); do
  others=$(pgrep -f "blender" | grep -v "^$$\$" || true)
  # exclude blenders started by this script: none yet, so any blender counts
  if [ -z "$others" ]; then echo "no competing blender after ${i} checks"; break; fi
  echo "waiting, competing blender pids: $others (check $i/60)"
  sleep 60
done
if pgrep -f "blender" >/dev/null; then echo "ABORT: competing blender still running after 60 min"; exit 3; fi
free -m
mkdir -p "$OUTDIR"
# Chunk missing every-3rd frames (1..457 step 3) into groups of 15
python3 - "$OUTDIR" << 'PY' > /tmp/adri_chunks.txt
import os, sys
outdir = sys.argv[1]
todo = [f for f in range(1, 458, 3)]
missing = [f for f in todo if not os.path.exists(os.path.join(outdir, "f%04d.png" % f))]
for i in range(0, len(missing), 15):
    print(",".join(map(str, missing[i:i+20])))
PY
echo "chunks: $(wc -l < /tmp/adri_chunks.txt), existing frames: $(ls $OUTDIR/f*.png 2>/dev/null | wc -l)"
while read -r CHUNK; do
  [ -z "$CHUNK" ] && continue
  echo "=== chunk $CHUNK $(date) ==="
  "$BLENDER" -b -t 2 "$BLEND" --python "$SCRIPT" -- \
    --object "Adri Mesh" --outdir "$OUTDIR" --frames "$CHUNK" --res 384 --samples 24 --denoise
  rc=$?
  echo "blender exit $rc"
  if [ $rc -ne 0 ]; then echo "STOPPING: chunk failed, not looping"; exit $rc; fi
  echo "frames now: $(ls $OUTDIR/f*.png 2>/dev/null | wc -l)"
done < /tmp/adri_chunks.txt
echo "total frames: $(ls $OUTDIR/f*.png | wc -l) (expect 153)"
ffmpeg -y -framerate 24 -pattern_type glob -i "$OUTDIR/f*.png" \
  -c:v libx264 -pix_fmt yuv420p "$BASE/adri_face_test.mp4"
echo "ffmpeg exit $?"
ffprobe -v error -show_entries format=size,duration -show_entries stream=width,height,nb_frames,r_frame_rate,codec_name -of default=noprint_wrappers=1 "$BASE/adri_face_test.mp4"
echo "=== done $(date) ==="
