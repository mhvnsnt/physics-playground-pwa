#!/usr/bin/env bash
# poll.sh — solver shepherd: reports cache counts + solver aliveness.
W=~/workspace/_mouth-tongue-physics-20261109/work
echo "time $(date -u +%H:%M:%S)"
for pid in 3728 19124 19192 20630 20669 20686 20705 5588 20950; do
  if kill -0 $pid 2>/dev/null; then echo "pid $pid ALIVE"; else echo "pid $pid DEAD"; fi
done
python3 - << 'PY'
import json, os, glob
P = os.path.expanduser('~/workspace/_mouth-tongue-physics-20261109/work/probes')
tot = 0
for f in sorted(glob.glob(P + '/pass6_cache*.json')):
    d = json.load(open(f))
    tot += len(d)
    passes = sum(1 for e in d.values() if e['report'].get('PASS'))
    print(os.path.basename(f), len(d), 'frames,', passes, 'PASS')
seen=set()
for f in glob.glob(P + '/pass6_cache*.json'):
    seen |= set(int(k) for k in json.load(open(f)))
print('UNIQUE pass6 frames:', len(seen), '/ 158')
for name in ('gaze_report.json', 'cheek_report.json',
             'render_data_gaze_tmp.json', 'render_data_cheek_tmp.json'):
    p = os.path.join(P, name)
    print(name, 'EXISTS' if os.path.exists(p) else 'pending')
PY
tail -1 $W/probes/gaze_solve.log; tail -1 $W/probes/cheek_solve.log
