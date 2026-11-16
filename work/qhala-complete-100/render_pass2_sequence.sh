#!/bin/bash
# Qhala Pass 2 motion video — run in a QUIET memory window (no other Blender jobs).
# 1) Rebuild the light render copy from the current (large-amplitude) pass2 work blend.
# 2) Render frames 1..144 step 2 (72 frames) at 480x640, Cycles 8 samples, denoised, bright plain background.
# 3) Assemble to qhala_pass2_motion.mp4 at 24 fps (3 seconds, loop first=last).
# Motion action: QHala_AUTHORED_LIFE_v01 (AUTHORED, original has 0 actions — no real clip claimed).
# Eevee/Workbench CANNOT be used headless on this VM (EGL errors, no GPU) — Cycles only.
set -u
cd ~/workspace/qhala-complete-100
~/workspace/blender/blender-5.2.0-linux-x64/blender -b -t 2 --python make_light_copy.py > light_copy2.log 2>&1 || true
# make_light_copy.py opens qhala_pass2_work.blend and saves qhala_pass2_light.blend — verify it is newer than pass2_work before rendering
mkdir -p qhala_pass2_frames
for f in $(seq 1 2 143); do
  printf -v ff "%04d" $f
  out="qhala_pass2_frames/frame_${ff}.png"
  if [ ! -s "$out" ]; then
    ~/workspace/blender/blender-5.2.0-linux-x64/blender -b -t 2 --python render_one_light.py -- qhala_pass2_light.blend $f "$out" > "render_frame_${ff}.log" 2>&1
    echo "frame $f exit $? size $(stat -c%s "$out" 2>/dev/null)"
  else
    echo "frame $f already exists, skipping"
  fi
done
ffmpeg -y -framerate 24 -i qhala_pass2_frames/frame_%04d.png -c:v libx264 -pix_fmt yuv420p qhala_pass2_motion.mp4
ls -lh qhala_pass2_motion.mp4
