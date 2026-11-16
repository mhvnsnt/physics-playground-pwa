#!/bin/bash
cd ~/workspace/video-mocap
for vid in 130 153 366 052 085 011 141 150 132; do
  d="video${vid}"
  echo "===== VIEWER v$vid $(date +%H:%M:%S) ====="
  ~/workspace/video-mocap/venv/bin/python ~/workspace/video-viewer/viewer.py analyze \
    "$d/v${vid}_overlay_v2.mp4" --pose-csv "$d/v${vid}_pose.csv" \
    --face-csv "$d/v${vid}_face_mesh.csv" --bone-list current \
    --out-dir ~/workspace/video-mocap/viewer_tmp/v${vid}_viewer 2>&1 | tail -15
  echo "===== VIEWER END v$vid exit=$? $(date +%H:%M:%S) ====="
  mkdir -p "$d/round_t1"
  cp -f ~/workspace/video-mocap/viewer_tmp/v${vid}_viewer/viewer_gate.json ~/workspace/video-mocap/viewer_tmp/v${vid}_viewer/viewer_report.json "$d/round_t1/" 2>/dev/null
  echo "copied viewer outputs to $d/round_t1/"
done
echo "VIEWERS ALL DONE"
