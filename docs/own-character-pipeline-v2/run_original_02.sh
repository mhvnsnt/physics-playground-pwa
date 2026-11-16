#!/bin/bash
# ORIGINAL-02 queue runner: waits for competing Blender jobs (never parallel),
# installs MPFB2 extension once, builds, renders stills + motion chunks, assembles video.
# Aborts cleanly rather than running parallel. Log: run_original_02.log
set -u
cd ~/workspace/own-character-pipeline-v2
BLENDER=~/workspace/blender/blender-5.2.0-linux-x64/blender
export LD_LIBRARY_PATH=~/workspace/video-mocap/lib:~/workspace/blender/blender-5.2.0-linux-x64/lib
LOG=run_original_02.log
echo "=== ORIGINAL-02 run started $(date) ===" | tee -a "$LOG"

# wait up to 60 min for other Blender processes (excluding our own shell)
for i in $(seq 1 60); do
  OTHERS=$(ps aux | grep "[b]lender" | grep -v "run_original_02" | wc -l)
  if [ "$OTHERS" -eq 0 ]; then echo "queue clear" | tee -a "$LOG"; break; fi
  echo "waiting, $OTHERS competing blender (check $i/60)" | tee -a "$LOG"
  sleep 60
done
OTHERS=$(ps aux | grep "[b]lender" | grep -v "run_original_02" | wc -l)
if [ "$OTHERS" -ne 0 ]; then echo "ABORT: queue did not clear in 60 min" | tee -a "$LOG"; exit 3; fi

# install MPFB2 extension (idempotent-ish: skip if already installed)
EXTDIR=$(find ~/.config/blender -maxdepth 4 -type d -name "mpfb" 2>/dev/null | head -1)
if [ -z "$EXTDIR" ]; then
  echo "installing MPFB2 extension..." | tee -a "$LOG"
  rm -rf /tmp/mpfb_ext && mkdir -p /tmp/mpfb_ext && cp -r tools-src/src/mpfb /tmp/mpfb_ext/
  (cd /tmp/mpfb_ext && zip -qr mpfb.zip mpfb)
  "$BLENDER" -b --command extension install-file -r user_default -e /tmp/mpfb_ext/mpfb.zip >>"$LOG" 2>&1
  echo "extension install exit: $?" | tee -a "$LOG"
else
  echo "MPFB2 already installed at $EXTDIR" | tee -a "$LOG"
fi

# build (needs extension enabled: run with --python that enables it first via a small prelude)
cat > /tmp/mpfb_enable.py << 'PYEOF'
import bpy
try:
    bpy.ops.preferences.extension_enable(module="bl_ext.user_default.mpfb")
except Exception as e:
    print("extension enable note:", e)
PYEOF
"$BLENDER" -b --python /tmp/mpfb_enable.py --python build_original_02.py >>"$LOG" 2>&1
echo "build exit: $?" | tee -a "$LOG"
[ -f original_02.blend ] || { echo "BUILD FAILED: no blend" | tee -a "$LOG"; exit 1; }

# stills at 128 samples, motion frames at 32 samples, chunked 12 frames
"$BLENDER" -b original_02.blend --python render_original_02.py -- --mode still --samples 128 --res 512 --outdir proof >>"$LOG" 2>&1
echo "stills exit: $?" | tee -a "$LOG"
mkdir -p proof/motion_frames
for START in 1 13 25 37; do
  END=$((START + 11))
  "$BLENDER" -b original_02.blend --python render_original_02.py -- --mode motion --frames $START $END --samples 32 --res 512 --outdir proof/motion_frames >>"$LOG" 2>&1
  echo "motion chunk $START-$END exit: $?" | tee -a "$LOG"
done
ffmpeg -y -framerate 24 -i proof/motion_frames/f%04d.png -c:v libx264 -pix_fmt yuv420p proof/original02_idle.mp4 >>"$LOG" 2>&1
echo "ffmpeg exit: $?" | tee -a "$LOG"
ffprobe -v error -show_entries format=duration,size -show_entries stream=width,height,codec_name,nb_frames proof/original02_idle.mp4 2>&1 | tee -a "$LOG"
echo "=== ORIGINAL-02 run finished $(date) ===" | tee -a "$LOG"
