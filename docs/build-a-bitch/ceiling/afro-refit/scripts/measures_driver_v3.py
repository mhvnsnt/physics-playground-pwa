import os, subprocess, sys, time, json
# Crash-loop segment driver for the v3 measures pass (v2 finisher
# pattern): each segment is a fresh page stepping deterministically
# from frame 0; a segment counts done only when its JSON exists with
# the full frame range. Never kills a running child.
W = '/home/hatch/workspace/_afro-refit-20261110/work'
SEGS = [(0, 40), (40, 80), (80, 120), (120, 160)]
env = dict(os.environ)
env['STAGE'] = 'stage-afro-v3-norender.html'
env['EXTRA_QS'] = '&masscol=1&ty=0.26&cx=0.30&cy=0.10&cz=0.78'
def seg_done(a, b):
    p = f'{W}/measures-v3-seg{a}.json'
    if not os.path.exists(p): return False
    try:
        d = json.load(open(p))
        return len(d) == b - a and d[0]['frame'] == a and d[-1]['frame'] == b - 1
    except Exception:
        return False
for (a, b) in SEGS:
    attempt = 0
    while not seg_done(a, b):
        attempt += 1
        print(f'[driver] segment {a}-{b} attempt {attempt} {time.strftime("%H:%M:%S")}', flush=True)
        with open(f'{W}/measures-v3-seg{a}.log', 'a') as log:
            log.write(f'\n=== attempt {attempt} {time.strftime("%Y-%m-%d %H:%M:%S")} ===\n')
            r = subprocess.run([sys.executable, '/home/hatch/workspace/_afro-refit-20261110/scripts/shoot_measures_seg.py',
                                'after', str(a), str(b), f'{W}/measures-v3-seg{a}.json'],
                               stdout=log, stderr=subprocess.STDOUT, env=env)
        print(f'[driver] segment {a}-{b} attempt {attempt} exit={r.returncode} done={seg_done(a, b)}', flush=True)
        if attempt >= 15 and not seg_done(a, b):
            print(f'[driver] GIVING UP segment {a}-{b} after {attempt} attempts', flush=True)
            sys.exit(1)
        if not seg_done(a, b): time.sleep(5)
print('[driver] ALL SEGMENTS DONE', flush=True)
