#!/usr/bin/env bash
# Push the GPU render kernel to the owner's Kaggle account and start it.
# Prereqs (one-time, owner's account): the Kaggle CLI logged in via OAuth —
# see TOOLS.md "Kaggle auth" (named OAuth tokens; never mint a legacy key).
# Usage: ./dispatch.sh <scene-dataset-slug> [start] [end]
#   scene-dataset-slug: a Kaggle dataset on the account holding the .blend.
set -euo pipefail
cd "$(dirname "$0")"
command -v kaggle >/dev/null || { echo "kaggle CLI not on PATH (pip install kaggle)" >&2; exit 1; }
DATASET="${1:?usage: dispatch.sh <scene-dataset-slug> [start] [end]}"
USER_NAME=$(kaggle config view 2>/dev/null | awk -F': ' '/username/{print $2}')
[ -n "$USER_NAME" ] || { echo "kaggle CLI not authenticated" >&2; exit 1; }
mkdir -p _kernel && cp kaggle_render.py _kernel/
cat > _kernel/kernel-metadata.json <<JSON
{
  "id": "$USER_NAME/physique-render-stack",
  "title": "physique-render-stack",
  "code_file": "kaggle_render.py",
  "language": "python",
  "kernel_type": "script",
  "is_private": true,
  "enable_gpu": true,
  "enable_internet": true,
  "dataset_sources": ["$USER_NAME/$DATASET"]
}
JSON
cd _kernel && kaggle kernels push -p . 
echo "dispatched. Watch it: kaggle kernels status $USER_NAME/physique-render-stack"
echo "Fetch results:  kaggle kernels output $USER_NAME/physique-render-stack -p ./output"
