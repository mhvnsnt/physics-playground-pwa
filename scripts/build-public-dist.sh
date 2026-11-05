#!/usr/bin/env bash
# Build the public static PWA from an explicit allowlist.
# Source files are copied; nothing in the working tree is deleted or moved.
set -euo pipefail

DEST="${1:-dist}"
ROOT="$(pwd)"
rm -rf "$DEST"
mkdir -p "$DEST"

# Public application shell and data directories only.
for item in index.html app.js model-viewer.js local-models.js styles.css sw.js manifest.json _headers content examples icons vendor data; do
  if [ ! -e "$ROOT/$item" ]; then
    echo "::error::Required public asset is missing: $item"
    exit 1
  fi
  cp -R "$ROOT/$item" "$DEST/"
done

# Runtime Lab JavaScript only. Keep test files, Markdown notes and standalone
# demos out of the published site. Preserve the paths used by index.html and
# PerfLoad's lazy-loader.
mkdir -p "$DEST/lab/core" "$DEST/lab/vendor"
while IFS= read -r -d '' file; do cp "$file" "$DEST/lab/"; done < <(find "$ROOT/lab" -maxdepth 1 -type f -name '*.js' -print0)
while IFS= read -r -d '' file; do cp "$file" "$DEST/lab/core/"; done < <(find "$ROOT/lab/core" -maxdepth 1 -type f -name '*.js' -print0)
while IFS= read -r -d '' file; do cp "$file" "$DEST/lab/vendor/"; done < <(find "$ROOT/lab/vendor" -maxdepth 1 -type f -name '*.js' -print0)

# Explicitly fail if repository-only or sensitive material ever enters dist.
for forbidden in docs local tools e2e tests .github; do
  if [ -e "$DEST/$forbidden" ]; then
    echo "::error::Repository-only directory reached public dist: $forbidden"
    exit 1
  fi
done
if find "$DEST" \( -ipath '*teardown*' -o -ipath '*private*' \) -print -quit | grep -q .; then
  echo "::error::Private/teardown path found in public dist"
  exit 1
fi
if find "$DEST/lab" -type f ! -name '*.js' -print -quit | grep -q .; then
  echo "::error::Non-runtime Lab file found in public dist"
  exit 1
fi

# Cloudflare Pages rejects any single asset over 25 MiB, which fails the
# whole deploy. Leave such files out of the public copy (the source files are
# untouched) and list them so they can be slimmed or hosted elsewhere.
MAX_BYTES=26214400
OVERSIZE="$(find "$DEST" -type f -size +"${MAX_BYTES}"c | sort)"
if [ -n "$OVERSIZE" ]; then
  while IFS= read -r big; do
    echo "::warning::Skipped from public dist (over 25 MiB Pages limit): ${big#"$DEST"/} ($(stat -c %s "$big") bytes)"
    rm -f "$big"
  done <<< "$OVERSIZE"
fi

# Required runtime entry points and Qhala's currently served preview GLB.
for required in index.html lab/lab-perf-boot.js lab/lab-mainmenu-v2.js lab/lab.js lab/lab-menus-v6-world.js content/models-data.js examples/qhala/Qhala.glb; do
  if [ ! -s "$DEST/$required" ]; then
    echo "::error::Required runtime asset missing from dist: $required"
    exit 1
  fi
done

# A reproducible checksum manifest is kept beside dist, not deployed.
DEST_ABS="$(cd "$DEST" && pwd)"
MANIFEST="${DEST_ABS}.sha256"
(
  cd "$DEST_ABS"
  find . -type f -print0 | sort -z | xargs -0 sha256sum
) > "$MANIFEST"
(
  cd "$DEST_ABS"
  sha256sum -c "$MANIFEST"
)
echo "Public dist built and checksum-verified: $DEST_ABS"
