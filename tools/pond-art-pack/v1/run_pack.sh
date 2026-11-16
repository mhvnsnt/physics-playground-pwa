#!/usr/bin/env bash
# Pond art pack v1 — render driver.
# GATE 1: ANATOMY-VERIFIED.txt must exist in this folder (created only
#   after the Pond coordinator's probe confirms the exact prop values).
# GATE 2: the Blender slot must be claimed via the Pond lane's waiter
#   pattern — this script does NOT claim ahead of Adri's lane or Pond's
#   queue. Run it only when the slot is yours.
# One Blender run renders all 6 shots from v295-pond.blend.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
BLENDER="$HOME/workspace/blender/blender-5.2.0-linux-x64/blender"
BLEND="$HOME/workspace/models-do-top15/out/v295-pond.blend"
TEX="$HOME/workspace/pond-boots-work/wh-source/intake/textures"

if [ ! -f "$HERE/ANATOMY-VERIFIED.txt" ]; then
  echo "REFUSED: ANATOMY-VERIFIED.txt missing — the 295 anatomy fix has not landed yet."
  echo "Do NOT render the pack before the fix: a pack showing the same missing parts is worthless."
  exit 1
fi
echo "--- anatomy values (from ANATOMY-VERIFIED.txt) ---"
cat "$HERE/ANATOMY-VERIFIED.txt"
echo "---"
# shellcheck disable=SC1091
source "$HERE/ANATOMY-VERIFIED.txt"   # sets EXPOSE, SPREAD, PENIS, BULGE
if [ ! -f "$BLEND" ]; then echo "REFUSED: blend missing: $BLEND"; exit 1; fi
if [ ! -x "$BLENDER" ]; then echo "REFUSED: blender missing"; exit 1; fi

"$BLENDER" -b "$BLEND" --python "$HERE/render_pack_v1.py" -- \
  --shots "$HERE/shots.json" --out-dir "$HERE" \
  --samples 128 --res 1024x1536 \
  --tex-dir "$TEX" \
  --expose "$EXPOSE" --spread "$SPREAD" --penis "$PENIS" --bulge "$BULGE"

echo "--- output check ---"
ls -la "$HERE"/pond-pack-v1-*.png
python3 -c "
import glob, os
for p in sorted(glob.glob('$HERE/pond-pack-v1-*.png')):
    print(os.path.basename(p), os.path.getsize(p), 'bytes')
"
echo "NOW: view every PNG yourself before calling any shot done."
