#!/bin/bash
# Re-fit on the rebuilt basis_v2 (run AFTER run_basis_v2.py completes).
# 1. chin check  2. synthetic fits (Daldri, Pond)  3. perspective floor
# re-measurement  4. real fit on the v2 identity landmarks.
# Run from ~/workspace/likeness-pilot1/basis_v2. Stops loudly on failure.
set -e
cd ~/workspace/likeness-pilot1/basis_v2
VENV=/home/hatch/workspace/video-mocap/venv/bin/python
export LD_LIBRARY_PATH=/home/hatch/workspace/video-mocap/lib

echo "=== 1. chin check ==="
$VENV check_chin.py | tee check_chin.log

echo "=== 2. synthetic fits (must still pass: mean <=3%, max <=6%) ==="
$VENV fit.py fit_v2_synth_daldri --synthetic Daldri 2>&1 | tail -5
$VENV fit.py fit_v2_synth_pond --synthetic Pond 2>&1 | tail -5

echo "=== 3. perspective floor, re-measured on the new basis ==="
$VENV scripts/persp_test_v2.py
$VENV fit.py persp_daldri_D0.5.json fit_v2_persp_D0.5 2>&1 | tail -5
$VENV fit.py persp_daldri_D2.0.json fit_v2_persp_D2.0 2>&1 | tail -5

echo "=== 4. real fit on the v2 identity landmarks ==="
$VENV fit.py ../landmarks_v2/identity_landmarks_v2.json fit_real_v2 2>&1 | tail -40

echo "=== gate summary ==="
python3 -c "
import json
r = json.load(open('fit_real_v2/fit_report.json'))
print('REAL FIT v2:', 'mean %.2f%% median %.2f%% max %.2f%%' % (r['mean_err'], r['median_err'], r['max_err']))
for rg, v in r['per_region'].items():
    print(f\"  {rg}: mean {v['mean_err']:.2f}% max {v['max_err']:.2f}% (n={v['n']})\")
print('  worst:', [(w['landmark'], w['region'], w['err']) for w in r['worst_landmarks'][:5]])
print('  PASS' if r['mean_err'] <= 3 and r['max_err'] <= 6 else '  FAIL')
for name in ('fit_v2_synth_daldri', 'fit_v2_synth_pond', 'fit_v2_persp_D0.5', 'fit_v2_persp_D2.0'):
    s = json.load(open(f'{name}/fit_report.json'))
    print(f\"{name}: mean {s['mean_err']:.2f}% median {s['median_err']:.2f}% max {s['max_err']:.2f}%\")
"
