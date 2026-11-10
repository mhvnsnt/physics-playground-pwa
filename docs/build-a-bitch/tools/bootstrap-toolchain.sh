#!/usr/bin/env bash
# Fetch + verify + unpack the toolchain Blenders into ./vendor/ (never committed).
#
# Source: THIS repo's GitHub release "toolchain-2026-11-10" — a mirror, so any
# lane can stand the toolchain up from the repo alone. Every archive is checked
# against the size + SHA-256 pinned in toolchain.json (next to this script) and
# the script REFUSES to unpack on any mismatch.
#
# Idempotent: a verified, unpacked install is reused. Safe to kill and re-run
# (re-downloads start over; a partial file fails the size gate and is fetched
# again). Follows the repo's existing pattern
# (docs/build-a-bitch/tools/render/bootstrap.sh, PR #147).
#
# AUTH: this repo is PRIVATE, so the anonymous releases/download URL answers
# 404 (measured 2026-11-10). The fetch prefers, in order:
#   1. the gh CLI (uses its stored login — the lanes' normal state),
#   2. a token in GH_TOKEN / GITHUB_TOKEN (sent as an Authorization header),
#   3. a plain anonymous download (works only if the repo is ever public).
#
# Usage:
#   ./bootstrap-toolchain.sh               # fetch + verify + unpack both Blenders
#   TOOLCHAIN_VENDOR_DIR=/path ./bootstrap-toolchain.sh
#
# Result:
#   $DEST/blender-5.2.4/blender   (conversion, opens 5.x files)
#   $DEST/blender-4.2.3/blender   (legacy conversion, <=4.x files)
set -euo pipefail
cd "$(dirname "$0")"

MANIFEST=toolchain.json
REPO=$(python3 -c "import json;print(json.load(open('$MANIFEST'))['release']['repo'])")
TAG=$(python3 -c "import json;print(json.load(open('$MANIFEST'))['release']['tag'])")
DEST="${TOOLCHAIN_VENDOR_DIR:-$PWD/vendor}"
mkdir -p "$DEST"

fetch_one() {
  local tool_id="$1"
  local file ver sha bytes topdir
  file=$(python3 -c "import json,sys;d={t['id']:t for t in json.load(open('$MANIFEST'))['tools']};t=d['$tool_id'];print(t['release_asset']['file'])")
  ver=$(python3 -c "import json,sys;d={t['id']:t for t in json.load(open('$MANIFEST'))['tools']};print(d['$tool_id']['version'])")
  sha=$(python3 -c "import json,sys;d={t['id']:t for t in json.load(open('$MANIFEST'))['tools']};print(d['$tool_id']['release_asset']['sha256'])")
  bytes=$(python3 -c "import json,sys;d={t['id']:t for t in json.load(open('$MANIFEST'))['tools']};print(d['$tool_id']['release_asset']['archive_bytes'])")
  local label="blender-$ver"
  local install="$DEST/$label"
  local archive="$DEST/$file"
  local url="https://github.com/$REPO/releases/download/$TAG/$file"

  if [ -x "$install/blender" ]; then
    echo "bootstrap: $label already installed at $install"
    "$install/blender" --version | head -1
    return 0
  fi

  if [ ! -f "$archive" ] || [ "$(stat -c%s "$archive")" != "$bytes" ]; then
    rm -f "$archive"
    if command -v gh >/dev/null 2>&1; then
      echo "bootstrap: downloading $file via gh (release $TAG)"
      gh release download "$TAG" --repo "$REPO" --pattern "$file" --dir "$DEST"
    elif [ -n "${GH_TOKEN:-}${GITHUB_TOKEN:-}" ]; then
      echo "bootstrap: downloading $url (token auth)"
      curl -fL -H "Authorization: token ${GH_TOKEN:-$GITHUB_TOKEN}" -o "$archive" "$url"
    else
      echo "bootstrap: downloading $url (anonymous — works only for a public repo)"
      curl -fL -o "$archive" "$url"
    fi
  fi

  echo "bootstrap: verifying $file (size + SHA-256)"
  local actual_bytes actual_sha
  actual_bytes=$(stat -c%s "$archive")
  [ "$actual_bytes" = "$bytes" ] || { echo "bootstrap: SIZE MISMATCH for $file: got $actual_bytes, pin says $bytes — REFUSING" >&2; exit 1; }
  echo "$sha  $archive" | sha256sum -c - || { echo "bootstrap: SHA-256 MISMATCH for $file — REFUSING" >&2; exit 1; }

  echo "bootstrap: unpacking -> $install"
  rm -rf "$install.tmp" && mkdir -p "$install.tmp"
  tar -xJf "$archive" -C "$install.tmp" --strip-components=1
  mv "$install.tmp" "$install"
  [ -x "$install/blender" ] || { echo "bootstrap: unpack produced no blender binary at $install/blender" >&2; exit 1; }
  "$install/blender" --version | head -1
  echo "bootstrap: OK -> $install/blender"
}

fetch_one blender-5.2.4
fetch_one blender-4.2.3
echo "bootstrap: toolchain ready in $DEST"
