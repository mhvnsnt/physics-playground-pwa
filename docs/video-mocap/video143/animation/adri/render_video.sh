#!/bin/bash
# Adri video 143 face-test video render.
# Waits for the competing Blender job (pid 2244, Qhala proof stills) to finish,
# then renders every 3rd scene frame with the low-memory script, then assembles.
set -u
BASE=~/workspace/video-mocap/video143/animation/adri
BLEND=$BASE/adri_face.blend
SCRIPT=~/workspace/video-mocap/video143/animation/render_lowmem.py
OUTDIR=$BASE/video_frames
LOG=$BASE/render_video.log
BLENDER=~/workspace/blender/blender-5.2.0-linux-x64/blender
exec >>"$LOG" 2>&1
echo "=== render_video.sh started $(date) ==="
# Wait for competing Blender job, up to 60 minutes
for i in $(seq 1 120); do
  if ! kill -0 2244 2>/dev/null; then echo "competing blender pid 2244 gone after ${i} checks"; break; fi
  sleep 30
done
if kill -0 2244 2>/dev/null; then echo "WARNING: competing blender still running after 60 min; proceeding anyway would risk OOM — aborting"; exit 3; fi
free -m
mkdir -p "$OUTDIR"
# Resume-safe: only render every-3rd frames not already present in outdir
echo "existing frames: $(ls $OUTDIR/f*.png 2>/dev/null | wc -l)"
MISSING=$(python3 -c "
import os
todo=[f for f in range(1,458,3)]
have={fn for fn in os.listdir('$OUTDIR') if fn.startswith('f')}
missing=[f for f in todo if 'f%04d.png'%f not in have]
print(','.join(map(str,missing)))
")
echo "missing frames: $MISSING"
if [ -n "$MISSING" ]; then
  "$BLENDER" -b -t 2 "$BLEND" --python "$SCRIPT" -- \
    --object "Adri Mesh" --outdir "$OUTDIR" --frames "$MISSING" --res 384 --samples 24 --denoise
  echo "blender exit $?"
else
  echo "all frames already present, skipping blender"
fi
ls "$OUTDIR"/f*.png | wc -l
ls "$OUTDIR" | head -5
# Assemble at 24 fps (glob order = frame order; names are zero-padded)
ffmpeg -y -framerate 24 -pattern_type glob -i "$OUTDIR/f*.png" \
  -c:v libx264 -pix_fmt yuv420p "$BASE/adri_face_test.mp4"
echo "ffmpeg exit $?"
ffprobe -v error -show_entries format=size,duration -show_entries stream=width,height,nb_frames,r_frame_rate,codec_name -of default=noprint_wrappers=1 "$BASE/adri_face_test.mp4"
echo "=== done $(date) ==="
