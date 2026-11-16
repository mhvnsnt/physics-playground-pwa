#!/bin/sh
# Physique Lab toolchain check — re-runnable, check-only, installs nothing.
# Rebuilt for this VM (Blender 5.2.0 / ffmpeg 8.1.2), NOT the pasted report's
# Blender 4.3.2 / ffmpeg 7.1.5. Run: bash scripts/setup-toolchain.sh
# Exit 0 always (report mode); OWED items are printed, never hidden.
echo "== Physique Lab toolchain check =="
echo "-- Blender --"
if [ -x "$HOME/workspace/blender/blender-5.2.0-linux-x64/blender" ]; then
  "$HOME/workspace/blender/blender-5.2.0-linux-x64/blender" --version 2>/dev/null | head -1
else
  echo "OWED: Blender 5.2.0 binary not found at workspace/blender/blender-5.2.0-linux-x64/blender"
fi
echo "-- ffmpeg / yt-dlp / python / node --"
ffmpeg -version 2>/dev/null | head -1 || echo "OWED: ffmpeg not on PATH"
python3 -m yt_dlp --version 2>/dev/null || echo "OWED: yt-dlp (python3 -m yt_dlp) not working"
python3 --version 2>/dev/null
node --version 2>/dev/null
echo "-- Python libs --"
python3 -c "import cv2; print('opencv', cv2.__version__)" 2>&1 | head -1
python3 -c "import mediapipe; print('mediapipe OK')" 2>&1 | tail -1
python3 -c "import numpy; print('numpy', numpy.__version__)" 2>&1 | head -1
echo "-- GLB tools (OWED if missing) --"
for t in gltfpack toktx; do
  command -v "$t" >/dev/null 2>&1 && echo "$t: $(command -v $t)" || echo "OWED: $t not on PATH (free install required before GLB slimming)"
done
echo "-- MPFB2 --"
ls "$HOME/.config/blender/5.2/scripts/addons/" 2>/dev/null | grep -i mpfb || echo "OWED: MPFB2 not installed into Blender 5.2 user add-ons"
echo "== Done. Anything marked OWED is real follow-up work, not a hold. =="
