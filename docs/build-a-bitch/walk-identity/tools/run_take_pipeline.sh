#!/bin/bash
# Run the W11/W5 retarget pipeline for one LAFAN1 take (Stream C).
# Usage: run_take_pipeline.sh <take_bvh_base> <start> <end> <clip_name>
#   take_bvh_base: e.g. walk3_subject4 (file lafan1/<base>.bvh)
#   clip_name: e.g. walk3_subject4 (action name in the GLBs)
# Steps: slice -> adapter (BVH->JSON) -> cleanup -> source GLB (Blender)
#        -> adapter (GLB->JSON, BVH-vs-GLB check) -> retarget Kiriko+Megami
#        --fps 24 -> measure both. Skips steps whose outputs already exist
#        (restart-safe). Logs to work/pipeline-<clip>.log
set -u
cd ~/workspace/_owner-fixes-20261117/stream-c || exit 1
BASE=$1; START=$2; END=$3; CLIP=$4
LOG=work/pipeline-${CLIP}.log
exec > >(tee -a "$LOG") 2>&1
echo "=== pipeline $CLIP [$START,$END) from lafan1/${BASE}.bvh $(date) ==="
MC=repo-files/docs/build-a-bitch/tools/mocap-cleanup
KIRIKO=repo-files/examples/kiriko/Kiriko.glb
MEGAMI=repo-files/examples/megami/Megami.glb
[ -f clips/${CLIP}_best.bvh ] || python3 bvh_slice.py lafan1/${BASE}.bvh $START $END clips/${CLIP}_best.bvh
[ -f work/${CLIP}.json ] || python3 $MC/bvh_glb_adapter.py clips/${CLIP}_best.bvh work/${CLIP}.json
[ -f work/${CLIP}.cleaned.json ] || python3 $MC/cleanup_pipeline.py work/${CLIP}.json work/${CLIP}.cleaned.json
[ -f work/${CLIP}_src.glb ] || xvfb-run -a ./blender-5.2.4/blender -b --factory-startup -noaudio --python bvh_to_source_glb.py -- clips/${CLIP}_best.bvh ${CLIP} work/${CLIP}_src.glb 2>&1 | tail -3
# MANDATORY quat-continuity fix (2026-11-17 successor #3): Blender BVH import
# flips rotation keys q -> -q on Euler wrap; retarget_noamp's component-wise
# lerp then bakes 1-frame leg kicks. Lossless (q == -q). Retarget reads _q.
[ -f work/${CLIP}_src_q.glb ] || python3 fix_quat_continuity.py work/${CLIP}_src.glb work/${CLIP}_src_q.glb 2>&1 | tail -2
[ -f work/${CLIP}_glb.json ] || python3 $MC/bvh_glb_adapter.py work/${CLIP}_src.glb work/${CLIP}_glb.json --clip ${CLIP}
# --frame hybrid (2026-11-17 successor #11): axial chain by mean, limbs by
# world. World A is a bogus ~90 deg on the axial chain (source rest is
# degenerate +X) but gets limb directions exactly right; mean fixes the
# axial chain but leaves limbs in A-pose rest. See retarget_noamp.py.
[ -f work/LAFAN1_${CLIP}_Kiriko.glb ] || python3 $MC/retarget_noamp.py work/${CLIP}_src_q.glb ${CLIP} $KIRIKO work/LAFAN1_${CLIP}_Kiriko.glb --fps 24 --name LAFAN1_${CLIP} --frame hybrid 2>&1 | tail -3
[ -f work/LAFAN1_${CLIP}_Megami.glb ] || python3 $MC/retarget_noamp.py work/${CLIP}_src_q.glb ${CLIP} $MEGAMI work/LAFAN1_${CLIP}_Megami.glb --fps 24 --name LAFAN1_${CLIP} --frame hybrid 2>&1 | tail -3
mkdir -p work/measure
python3 measure_retarget.py work/${CLIP}_src_q.glb ${CLIP} work/LAFAN1_${CLIP}_Kiriko.glb LAFAN1_${CLIP} > work/measure/${CLIP}_Kiriko.txt 2>&1
python3 measure_retarget.py work/${CLIP}_src_q.glb ${CLIP} work/LAFAN1_${CLIP}_Megami.glb LAFAN1_${CLIP} > work/measure/${CLIP}_Megami.txt 2>&1
# Absolute-pose gate (successor #11): constant baked-in offset on the axial
# chain must be < 10 deg (measure_retarget is blind to it). A FAIL here
# blocks the retarget even if the relative measures pass.
python3 measure_absolute_pose.py work/LAFAN1_${CLIP}_Kiriko.glb LAFAN1_${CLIP} $KIRIKO > work/measure/${CLIP}_Kiriko_abspose.txt 2>&1 || echo "ABSOLUTE-POSE FAIL Kiriko (see work/measure/${CLIP}_Kiriko_abspose.txt)"
python3 measure_absolute_pose.py work/LAFAN1_${CLIP}_Megami.glb LAFAN1_${CLIP} $MEGAMI > work/measure/${CLIP}_Megami_abspose.txt 2>&1 || echo "ABSOLUTE-POSE FAIL Megami (see work/measure/${CLIP}_Megami_abspose.txt)"
grep -H "MAX RESIDUAL\|gait FFT\|WORST median" work/measure/${CLIP}_*.txt
python3 -c "
import json
a = json.load(open('work/${CLIP}.json')); g = json.load(open('work/${CLIP}_glb.json'))
print('adapter BVH frames:', len(a['frames']), 'GLB frames:', len(g['frames']))
m = json.load(open('work/${CLIP}.cleaned.json.metrics.json'))
print('cleanup gate:', json.dumps(m['gate']['checks']))"
echo "=== pipeline $CLIP DONE $(date) ==="
