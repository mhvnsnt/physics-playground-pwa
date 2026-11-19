#!/usr/bin/env bash
# after_assembly.sh — runs when caches + gaze + cheek are all complete:
# merge -> verify (v5) -> regression. Detached-safe, resumable steps.
W=~/workspace/_mouth-tongue-physics-20261109/work
cd $W
python3 fin/merge_caches.py render_data_rebuilt6.json
python3 fin/verify_all.py render_data_rebuilt6.json probes/verify_rebuilt6.json
python3 src2/regression.py render_data_rebuilt6.json probes/regression_rebuilt6.json
echo "AFTER-ASSEMBLY DONE $(date -u)"
