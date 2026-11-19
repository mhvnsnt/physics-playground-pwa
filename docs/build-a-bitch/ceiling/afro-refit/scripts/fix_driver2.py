import os, subprocess, sys, glob, re, time
# Camera-fix re-shoot driver (finisher lane #2): frames f009+ were captured by
# render_driver.py WITHOUT the QS camera arg (stage default = chest close-up).
# The run's own camera is the full run's QS set (FACTS in work/shoot-after.log:
# ty=0.26 cx=0.30 cy=0.10 cz=0.78). Re-shoot f009..f159 on that camera via the
# same STARTFRAME/PRESERVE_MEASURES segment mechanism. Deterministic sim =>
# identical trajectory; measures preserved and refreshed in place.
# A frame counts as fixed when its mtime is newer than this driver's start.
W = os.path.expanduser('~/workspace/_afro-refit-20261110')
FRAMES = f'{W}/proof/megami-afro-v2/frames-after'
QS = '&ty=0.26&cx=0.30&cy=0.10&cz=0.78'
EPOCHF = f'{W}/work/fix-epoch.txt'
if os.path.exists(EPOCHF):
    T0 = float(open(EPOCHF).read())
else:
    T0 = time.time()
    open(EPOCHF, 'w').write(str(T0))
LOG = open(f'{W}/work/render-fix2-driver.log', 'a')

def log(*a):
    print(*a, flush=True); print(*a, file=LOG, flush=True)

def first_unfixed():
    for n in range(9, 160):
        p = f'{FRAMES}/f{n:03d}.png'
        if not os.path.exists(p) or os.path.getmtime(p) < T0:
            return n
    return 160

log(f'fix driver start t={time.strftime("%H:%M:%S")} qs={QS}')
for attempt in range(1, 16):
    nxt = first_unfixed()
    if nxt >= 160:
        log(f'DONE: f009..f159 all re-shot on QS camera (attempt {attempt})')
        sys.exit(0)
    end = min(nxt + 30, 160)
    log(f'attempt {attempt}: STARTFRAME={nxt} nframes={end} t={time.strftime("%H:%M:%S")}')
    env = dict(os.environ, STARTFRAME=str(nxt), PRESERVE_MEASURES='1')
    with open(f'{W}/work/shoot-fr-{nxt:03d}.log', 'w') as lf:
        r = subprocess.run([sys.executable, f'{W}/scripts/shoot_fix.py', 'after',
                            'proof/megami-afro-v2/frames-after', str(end), QS],
                           cwd=W, env=env, stdout=lf, stderr=subprocess.STDOUT)
    log(f'  segment exit={r.returncode} first_unfixed now={first_unfixed()}')
    time.sleep(3)
log('EXHAUSTED attempts; first_unfixed =', first_unfixed())
sys.exit(1)
