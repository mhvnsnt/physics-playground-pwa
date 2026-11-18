#!/bin/sh
# Cloudflare Pages build: stage the site for deploy.
# Pages rejects any single file over 25 MiB. docs/ holds 23 of the 24
# oversized files (5.44 GB of reference material the site never serves at
# runtime) and examples/kiriko/Kiriko_study_v5.glb (27.8 MB) is the only
# oversized file outside docs/ (referenced only in docs/tools, never by the
# app). Both are excluded here; everything else deploys as-is.
# The service worker precaches 3 docs/*.md files but tolerates their absence
# (per-file try/catch since v43), and index.html only links docs/ on GitHub.
set -eu
rm -rf dist
mkdir -p dist
git archive HEAD -- . ':!docs' ':!examples/kiriko/Kiriko_study_v5.glb' | tar -x -C dist
echo "staged $(find dist -type f | wc -l) files in dist/"
