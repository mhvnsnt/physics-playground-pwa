#!/bin/bash
cd ~/workspace/video-mocap
for pair in "218:video218" "374:video374" "030:video030" "163:video163" "057:video057" "033:video033" "042:video042"; do
  n=${pair%%:*}; d=${pair##*:}
  echo "===== SHEETS START v$n $(date +%H:%M:%S) ====="
  ~/workspace/video-mocap/venv/bin/python ~/workspace/video-viewer/viewer.py sheets $d/v${n}_overlay_v2.mp4 --out-dir $d/sheets_v3 2>&1 | tail -5
  echo "===== SHEETS END v$n exit=$? $(date +%H:%M:%S) ====="
done
echo "===== SHEETS ALL DONE $(date +%H:%M:%S) ====="
