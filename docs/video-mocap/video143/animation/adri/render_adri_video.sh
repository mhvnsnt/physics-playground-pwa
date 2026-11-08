#!/bin/bash
# Adri 143 face video — chunked, resume-safe, plain environment (no EGL shim).
# Slot rule: NEVER launch while another Blender runs. This script checks
# pgrep -x blender before every chunk and waits (up to 10 min per chunk)
# for a free slot; if the slot never frees it exits WITHOUT starting Blender.
# Sampling: every 3rd scene frame (1,4,...,457 = 153 frames) at 24 fps.
# Output: video_frames/fNNNN.png + adri_face_test.mp4 (glob order, zero-padded).
set -u
BASE=~/workspace/video-mocap/video143/animation/adri
BLEND=~/workspace/video-mocap/video143/animation/adri/adri_face.blend
SCRIPT=~/workspace/video-mocap/video143/animation/adri_seq.py
OUTDIR=$BASE/video_frames
LOG=$BASE/render_adri_video.log
BLENDER=~/workspace/blender/blender-5.2.0-linux-x64/blender
exec >>"$LOG" 2>&1
echo "=== adri video render started $(date) ==="
mkdir -p "$OUTDIR"
# Chunk list: every-3rd frames, groups of 10 (persistent-data per invocation)
python3 - "$OUTDIR" << 'PY'
import os, sys
outdir = sys.argv[1]
todo = [f for f in range(1, 458, 3)]
missing = [f for f in todo if not os.path.exists(os.path.join(outdir, "f%04d.png" % f))]
for i in range(0, len(missing), 10):
    print(" ".join(map(str, missing[i:i+10])))
PY
echo "existing frames: $(ls $OUTDIR/f*.png 2>/dev/null | wc -l) (expect 153 at end)"
# Re-read chunk list from a temp file (heredoc above only printed; rebuild here)
python3 - "$OUTDIR" > /tmp/adri_video_chunks.txt << 'PY'
import os, sys
outdir = sys.argv[1]
todo = [f for f in range(1, 458, 3)]
missing = [f for f in todo if not os.path.exists(os.path.join(outdir, "f%04d.png" % f))]
for i in range(0, len(missing), 10):
    print(" ".join(map(str, missing[i:i+10])))
PY
while read -r CHUNK; do
  [ -z "$CHUNK" ] && continue
  FIRST=$(echo "$CHUNK" | cut -d' ' -f1)
  LAST=$(echo "$CHUNK" | rev | cut -d' ' -f1 | rev)
  echo "=== chunk $FIRST..$LAST $(date) ==="
  # Wait for a free Blender slot (max 10 min) before THIS chunk
  for i in $(seq 1 10); do
    if ! pgrep -x blender >/dev/null; then echo "slot free"; break; fi
    echo "waiting for blender slot (${i}/10): $(pgrep -x blender | tr '\n' ' ')"
    sleep 60
  done
  if pgrep -x blender >/dev/null; then echo "ABORT: slot never freed for chunk $FIRST"; exit 3; fi
  # Render this chunk as one Blender invocation: start..end step 3, skipping existing
  "$BLENDER" -b -t 2 -noaudio "$BLEND" --python "$SCRIPT" -- "$OUTDIR" "$FIRST" "$LAST" 3 480 24
  rc=$?
  echo "blender exit $rc (chunk $FIRST..$LAST)"
  if [ $rc -ne 0 ]; then echo "STOPPING: chunk failed, not looping"; exit $rc; fi
  echo "frames now: $(ls $OUTDIR/f*.png 2>/dev/null | wc -l)"
done < /tmp/adri_video_chunks.txt
echo "total frames: $(ls $OUTDIR/f*.png | wc -l) (expect 153)"
ffmpeg -y -framerate 24 -pattern_type glob -i "$OUTDIR/f*.png" \
  -c:v libx264 -pix_fmt yuv420p "$BASE/adri_face_test.mp4"
echo "ffmpeg exit $?"
ffprobe -v error -show_entries format=size,duration -show_entries stream=width,height,nb_frames,r_frame_rate,codec_name -of default=noprint_wrappers=1 "$BASE/adri_face_test.mp4"
echo "=== done $(date) ==="
