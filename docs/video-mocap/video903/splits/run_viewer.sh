#!/bin/bash
set -e
cd ~/workspace/video-mocap/video903/splits
for seg in B1 B2 B3 B4 B5; do
  echo "== viewer 903_$seg =="
  ~/workspace/video-mocap/venv/bin/python ~/workspace/video-viewer/viewer.py analyze \
    v903_${seg}_overlay_v2.mp4 \
    --pose-csv v903_${seg}_pose.csv \
    --face-csv v903_${seg}_face_mesh.csv \
    --out-dir viewer_${seg} \
    --bone-list current --sheets 2>&1 | grep -v "XNNPACK\|feedback\|FaceBlendshapes\|Logging before\|W0000\|INFO"
done
echo "VIEWER ALL DONE"
