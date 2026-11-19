#!/usr/bin/env bash
# land.sh — stage the rebuild payload into the clone, commit, push.
# Stops BEFORE the PR (parent merges + readback after own-eyes check).
set -e
W=~/workspace/_mouth-tongue-physics-20261109/work
CLONE=~/workspace/_contact-physics-20261109/repo
DEST=$CLONE/docs/build-a-bitch/tools/performance-retarget/face-hand/physics/collision-rebuild
mkdir -p $DEST/src2 $DEST/examples/katyana-adri-rebuild $DEST/proof
cp $W/src2/*.py $DEST/src2/
cp $W/fin/merge_caches.py $W/fin/verify_all.py $W/fin/build_report.py $DEST/src2/
cp $W/COLLISION-REBUILD-REPORT.md $DEST/
cp $W/render_data_rebuilt6.json $DEST/examples/katyana-adri-rebuild/
cp $W/probes/verify_rebuilt6.json $W/probes/regression_rebuilt6.json \
   $W/probes/gaze_report.json $W/probes/cheek_report.json \
   $W/probes/kiriko_validation.json $W/probes/base_metrics_all.json \
   $DEST/examples/katyana-adri-rebuild/
for f in ~/workspace/your_files/adri-tongue-collision-fix-2026-11-09-f*.png; do
  cp "$f" $DEST/proof/ 2>/dev/null || true
done
cp ~/workspace/your_files/adri-tongue-collision-fix-2026-11-09-kiriko-base.png \
   ~/workspace/your_files/adri-tongue-collision-fix-2026-11-09-kiriko-physics.png \
   $DEST/proof/ 2>/dev/null || true
cd $CLONE
git add docs/build-a-bitch/tools/performance-retarget/PERFORMANCE-STANDARD.md \
        docs/build-a-bitch/tools/performance-retarget/face-hand/physics/collision-rebuild
git status --short | head -40
git commit -m "Tongue hard-contact rebuild: mesh-level collision vs teeth+lips (metric2 v5), cheek hook-stretch, gaze txEye fix, full-channel audit + PERFORMANCE-STANDARD

Owner rejected PR #152's collision verdict (tongue visibly through
teeth/lower lip; teeth were never colliders in its 2D lip-hull metric).
This lands the rebuild: pass6 bounded hard-contact solve over all 158
tongue frames with extent sanity gates, metric2 v5 per-component
parity verification, cheek finger-seat + labelled falloff stretch,
per-eye txEye gaze extension channels, the full-channel audit with
named drops, and the PERFORMANCE-STANDARD full-capture rule."
git push origin tongue-collision-rebuild-20261110
echo "LANDED-PUSHED $(git rev-parse HEAD)"
