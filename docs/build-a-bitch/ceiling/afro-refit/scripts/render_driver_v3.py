import os, subprocess, sys, time
# V3 render driver (fix_driver pattern): captures frames-after/ on the
# v3 stage (masscol ON) with the v2 run's own QS camera. A frame counts
# as shot when its mtime is newer than this driver's epoch. Segments of
# 30, crash-looping; the deterministic sim reproduces the trajectory in
# every fresh page. Measures are preserved/refreshed in place at
# proof/megami-afro-v3/measures-after.json.
W = os.path.expanduser('~/workspace/_afro-refit-20261110')
FRAMES = f'{W}/proof/megami-afro-v3/frames-after'
QS = '&ty=0.26&cx=0.30&cy=0.10&cz=0.78&masscol=1'
EPOCHF = f'{W}/work/render-v3-epoch.txt'
if os.path.exists(EPOCHF):
    T0 = float(open(EPOCHF).read())
else:
    T0 = time.time()
    open(EPOCHF, 'w').write(str(T0))
LOG = open(f'{W}/work/render-v3-driver.log', 'a')
def log(*a):
    print(*a, flush=True); print(*a, file=LOG, flush=True)
def first_unshot():
    for n in range(160):
        p = f'{FRAMES}/f{n:03d}.png'
        if not os.path.exists(p) or os.path.getmtime(p) < T0:
            return n
    return 160
log(f'render-v3 driver start t={time.strftime("%H:%M:%S")} qs={QS}')
for attempt in range(1, 40):
    nxt = first_unshot()
    if nxt >= 160:
        log(f'DONE: f000..f159 all captured on v3 stage (attempt {attempt})')
        sys.exit(0)
    end = min(nxt + 30, 160)
    log(f'attempt {attempt}: STARTFRAME={nxt} nframes={end} t={time.strftime("%H:%M:%S")}')
    env = dict(os.environ, STARTFRAME=str(nxt), PRESERVE_MEASURES='1', STAGE='stage-afro-v3.html')
    with open(f'{W}/work/shoot-v3-{nxt:03d}.log', 'w') as lf:
        r = subprocess.run([sys.executable, f'{W}/scripts/shoot_v2.py', 'after',
                            'proof/megami-afro-v3/frames-after', str(end), QS],
                           cwd=W, env=env, stdout=lf, stderr=subprocess.STDOUT)
    log(f'  segment exit={r.returncode} first_unshot now={first_unshot()}')
    time.sleep(3)
log('EXHAUSTED attempts; first_unshot =', first_unshot())
sys.exit(1)
