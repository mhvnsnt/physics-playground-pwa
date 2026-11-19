import os, subprocess, sys, glob, re, time
# Segmented render driver: completes proof frames-after/ in <=30-frame
# segments via shoot_v2.py's STARTFRAME resume. The renderer target crashes
# under box load at canvas capture; each segment runs in a fresh browser
# process, frames on disk persist, measures are preserved across segments
# (PRESERVE_MEASURES) and only refreshed in place. Deterministic sim =>
# resumed segments reproduce identical frames (v1 proof established this).
W = os.path.expanduser('~/workspace/_afro-refit-20261110')
FRAMES = f'{W}/proof/megami-afro-v2/frames-after'
LOG = open(f'{W}/work/render-driver.log', 'a')

def log(*a):
    print(*a, flush=True); print(*a, file=LOG, flush=True)

def highest():
    idx = []
    for f in glob.glob(f'{FRAMES}/f*.png'):
        m = re.search(r'f(\d{3})\.png$', f)
        if m: idx.append(int(m.group(1)))
    if not idx: return -1
    s = sorted(idx)
    # contiguity check
    if s != list(range(len(s))):
        log('WARNING: non-contiguous frames:', s[:5], '...', s[-5:])
    return s[-1]

for attempt in range(1, 16):
    nxt = highest() + 1
    if nxt >= 160:
        log(f'DONE: all 160 frames present (attempt {attempt})')
        sys.exit(0)
    end = min(nxt + 30, 160)
    log(f'attempt {attempt}: STARTFRAME={nxt} nframes={end} t={time.strftime("%H:%M:%S")}')
    env = dict(os.environ, STARTFRAME=str(nxt), PRESERVE_MEASURES='1')
    with open(f'{W}/work/shoot-seg-{nxt:03d}.log', 'w') as lf:
        r = subprocess.run([sys.executable, f'{W}/scripts/shoot_v2.py', 'after',
                            'proof/megami-afro-v2/frames-after', str(end)],
                           cwd=W, env=env, stdout=lf, stderr=subprocess.STDOUT)
    log(f'  segment exit={r.returncode} frames now={highest() + 1}')
    time.sleep(3)
log('EXHAUSTED attempts; frames at', highest() + 1)
sys.exit(1)
