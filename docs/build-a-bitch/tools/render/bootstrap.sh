#!/usr/bin/env bash
# Fetch + verify + unpack the pinned Blender into ./vendor/ (never committed).
# Idempotent: a verified, unpacked install is reused. Safe to kill and re-run
# (the download itself resumes with curl -C -).
set -euo pipefail
cd "$(dirname "$0")"

PIN=blender-pin.json
URL=$(python3 -c "import json;print(json.load(open('$PIN'))['url'])")
SHA=$(python3 -c "import json;print(json.load(open('$PIN'))['sha256'])")
VER=$(python3 -c "import json;print(json.load(open('$PIN'))['version'])")
DEST="${BLENDER_VENDOR_DIR:-$PWD/vendor}"
INSTALL="$DEST/blender-$VER-linux-x64"
ARCHIVE="$DEST/blender-$VER-linux-x64.tar.xz"

if [ -x "$INSTALL/blender" ]; then
  echo "bootstrap: already installed at $INSTALL"
  "$INSTALL/blender" --version | head -1
  exit 0
fi

mkdir -p "$DEST"
echo "bootstrap: downloading $URL"
curl -L -C - -o "$ARCHIVE" "$URL"
echo "bootstrap: verifying SHA-256"
echo "$SHA  $ARCHIVE" | sha256sum -c -
echo "bootstrap: unpacking -> $INSTALL"
rm -rf "$INSTALL.tmp" && mkdir -p "$INSTALL.tmp"
tar -xJf "$ARCHIVE" -C "$INSTALL.tmp" --strip-components=1
mv "$INSTALL.tmp" "$INSTALL"
"$INSTALL/blender" --version | head -1
echo "bootstrap: OK -> $INSTALL/blender"

# --- EGL support (EEVEE headless) -------------------------------------------
# Blender 4.0's EEVEE needs libEGL.so.1 even with no display. Hosts that lack
# it (and can't apt-install, like the owner's VM) get the two pinned Ubuntu
# packages extracted into vendor/egl/ instead — local files only, no system
# change. render.py points Blender at them automatically.
EGL_DIR="$DEST/egl"
if [ ! -f "$EGL_DIR/usr/lib/x86_64-linux-gnu/libEGL.so.1" ]; then
  if ldconfig -p 2>/dev/null | grep -q 'libEGL.so.1'; then
    echo "bootstrap: system libEGL present, EGL support not needed"
  else
    command -v dpkg-deb >/dev/null || { echo "bootstrap: dpkg-deb required to unpack EGL packages" >&2; exit 1; }
    mkdir -p "$DEST/egl-debs"
    python3 - "$PIN" <<'PYEOF' > /tmp/egl_pkgs.tsv
import json, sys
pin = json.load(open(sys.argv[1]))
for pkg in pin.get("egl_support", {}).get("packages", []):
    print(f"{pkg['file']}\t{pkg['url']}\t{pkg['sha256']}")
PYEOF
    while IFS=$'\t' read -r file url sha; do
      echo "bootstrap: EGL package $file"
      curl -L -C - -o "$DEST/egl-debs/$file" "$url"
      echo "$sha  $DEST/egl-debs/$file" | sha256sum -c -
      dpkg-deb -x "$DEST/egl-debs/$file" "$EGL_DIR"
    done < /tmp/egl_pkgs.tsv
    echo "bootstrap: EGL support -> $EGL_DIR"
  fi
fi
