#!/bin/bash
cd ~/workspace/video-mocap
for n in 047 146 035 119 134 139 136 217; do
  echo "===== VIEWER $n $(date) ====="
  ~/workspace/video-mocap/venv/bin/python ~/workspace/video-viewer/viewer.py analyze video${n}/v${n}_overlay_v2.mp4 --pose-csv video${n}/v${n}_pose.csv --face-csv video${n}/v${n}_face_mesh.csv --bone-list current --sheets --out-dir ~/workspace/video-mocap/batch-c-viewer/v${n}_viewer 2>&1 | tail -4
  echo "===== END VIEWER $n exit=$? $(date) ====="
done
echo "VIEWERS DONE $(date)"
