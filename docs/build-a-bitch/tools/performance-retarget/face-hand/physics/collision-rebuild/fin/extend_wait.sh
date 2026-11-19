#!/usr/bin/env bash
# extend the wait pipeline: after assembly+verify+regression, run plates
# (after-plates at f244/f300/f324 + side-by-sides), Kiriko validation,
# and the report build. Appended stage; idempotent pieces.
W=~/workspace/_mouth-tongue-physics-20261109/work
cd $W
python3 probes/fixenv.py >> fin/wait.log 2>&1
python3 src2/capture_frames.py probe_fix render_data_rebuilt6.json probes/frames_rebuilt6 244,300,324 >> fin/wait.log 2>&1
python3 - << 'PY' >> fin/wait.log 2>&1
from PIL import Image
import os
W = 'probes/frames_rebuilt6'
SRC = os.path.expanduser('~/workspace/_adri-performance-20261108/frames')
OUT = os.path.expanduser('~/workspace/your_files')
os.makedirs(OUT, exist_ok=True)
for fi in (244, 300, 324):
    a = Image.open(f'{W}/f{fi:04d}.png')          # rebuilt (540x960)
    s = Image.open(f'{SRC}/src_{fi+1:04d}.png')   # source, 1-indexed
    s = s.resize((540, 960))
    combo = Image.new('RGB', (1080, 960))
    combo.paste(s, (0, 0)); combo.paste(a.convert('RGB'), (540, 0))
    p = f'{OUT}/adri-tongue-collision-fix-2026-11-09-f{fi}-sidebyside.png'
    combo.save(p); print('plate', p, os.path.getsize(p))
    a.save(f'{OUT}/adri-tongue-collision-fix-2026-11-09-f{fi}.png')
print('PLATES DONE')
PY
python3 fin/validate_kiriko.py render_data_rebuilt6.json probes/kiriko_validation.json >> fin/wait.log 2>&1
python3 fin/build_report.py COLLISION-REBUILD-REPORT.md >> fin/wait.log 2>&1
echo "PLATES+REPORT DONE $(date -u)" >> fin/wait.log
