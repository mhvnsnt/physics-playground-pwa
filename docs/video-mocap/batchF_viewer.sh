#!/bin/bash
# Batch F viewer runs. /tmp is a 512MB tmpfs, 100% full with other batches'
# viewer outputs, so out-dirs live under batchF_viewer_out/ in the workspace.
cd ~/workspace/video-mocap
mkdir -p batchF_viewer_out
for pair in "218:video218" "374:video374" "030:video030" "163:video163" "057:video057" "033:video033" "042:video042"; do
  n=${pair%%:*}; d=${pair##*:}
  echo "===== VIEWER START v$n $(date +%H:%M:%S) ====="
  ~/workspace/video-mocap/venv/bin/python ~/workspace/video-viewer/viewer.py analyze $d/v${n}_overlay_v2.mp4 --pose-csv $d/v${n}_pose.csv --face-csv $d/v${n}_face_mesh.csv --bone-list current --out-dir batchF_viewer_out/v${n}_viewer 2>&1 | tail -25
  echo "===== VIEWER END v$n exit=$? $(date +%H:%M:%S) ====="
done
echo "===== VIEWERS ALL DONE $(date +%H:%M:%S) ====="
