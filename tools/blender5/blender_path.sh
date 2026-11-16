#!/usr/bin/env bash
# Official Blender 5.2.0 LTS, assembled from tools/blender-5.2.0/*.part?? and sha256-verified
# (96f6c181a30f4950607839dc84d42a354b250d8a0231b098b59b7bc69c351c48). Run: source tools/blender5/blender_path.sh
# then: "$BLENDER" -b --factory-startup --python tools/blender5/<script>.py -- <args>
set -e
DEST="${PHYSIQUE_DCC_DIR:-/workspace/dcc}"
BLENDER="$DEST/blender-5.2.0-linux-x64/blender"
if [ ! -x "$BLENDER" ]; then
  HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/../blender-5.2.0" && pwd)"
  mkdir -p "$DEST"; cat "$HERE"/blender-5.2.0-linux-x64.tar.xz.part?? > "$DEST/b52.tar.xz"
  echo "96f6c181a30f4950607839dc84d42a354b250d8a0231b098b59b7bc69c351c48  $DEST/b52.tar.xz" | sha256sum -c -
  tar -xJf "$DEST/b52.tar.xz" -C "$DEST" && rm "$DEST/b52.tar.xz"
fi
export BLENDER; "$BLENDER" --version | head -1
