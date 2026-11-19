import os, subprocess, sys, time
# V4 render driver (render_driver_v3.py pattern): captures
# proof/megami-afro-v4/frames-after/ on the v4 stage (masscol ON,
# bake v3) with the QS camera — the SAME camera as the v3 proof
# (ty=0.26 cx=0.30 cy=0.10 cz=0.78), so the v4-vs-v3 sbs matches.
# A frame counts as shot when its mtime is newer than this driver's
# epoch. NEW epoch file (render-v4-epoch.txt): the 60 frames banked
# by the interrupted predecessor run are WRONG-CAMERA (default cam,
# head out of frame from f000) and must NOT count as shot — they are
# overwritten by the re-shoot. Segments of 30, crash-looping; the
# deterministic sim reproduces the trajectory in every fresh page.
# Measures are preserved/refreshed in place at
# proof/megami-afro-v4/measures-after.json.
W = os.path.expanduser('~/workspace/_afro-refit-20261110')
FRAMES = f'{W}/proof/megami-afro-v4/frames-after'
QS = '&masscol=1&bake=v3&ty=0.26&cx=0.30&cy=0.10&cz=0.78'
EPOCHF = f'{W}/work/render-v4-epoch.txt'
if os.path.exists(EPOCHF):
    T0 = float(open(EPOCHF).read())
else:
    T0 = time.time()
    open(EPOCHF, 'w').write(str(T0))
LOG = open(f'{W}/work/render-v4-driver.log', 'a')
def log(*a):
    print(*a, flush=True); print(*a, file=LOG, flush=True)
# RESUME-2 FIX (2026-11-11 ~15:35 CST): the predecessor driver crash-looped
# 28 attempts with 3s sleeps — every segment died at wait_for_function
# __ready ("Target crashed") because the page (81MB GLB + SDF + 1M-vert
# SwiftShader scene) cannot load while MemAvailable is ~1.5GB under four
# concurrent Blender lanes. Gate each attempt on RAM headroom and back off
# after a failed segment instead of hammering the box.
# GATE v2 (2026-11-11 ~15:48 CST): 2000MB was NOT enough — an attempt
# launched at 2015MB crashed, and one launched at 3308MB crashed too
# (Blender lanes re-grabbed RAM mid-load while load avg sat ~21). Gate is
# now MemAvailable >= 2800MB AND 1-min load < 12; backoff 60s.
MIN_AVAIL_MB = 2800
MAX_LOAD1 = 12.0
def mem_available_mb():
    try:
        for line in open('/proc/meminfo'):
            if line.startswith('MemAvailable:'):
                return int(line.split()[1]) // 1024
    except Exception:
        return 99999
    return 0
def load1():
    try:
        return float(open('/proc/loadavg').read().split()[0])
    except Exception:
        return 0.0
def wait_for_headroom():
    waited = 0
    while True:
        avail = mem_available_mb()
        ld = load1()
        if avail >= MIN_AVAIL_MB and ld < MAX_LOAD1:
            return avail, ld
        if waited % 300 == 0:
            log(f'  waiting for headroom: MemAvailable={avail}MB (need {MIN_AVAIL_MB}) load1={ld} (need <{MAX_LOAD1}) (waited {waited}s)')
        time.sleep(60)
        waited += 60
def first_unshot():
    for n in range(160):
        p = f'{FRAMES}/f{n:03d}.png'
        if not os.path.exists(p) or os.path.getmtime(p) < T0:
            return n
    return 160
log(f'render-v4 driver start t={time.strftime("%H:%M:%S")} qs={QS} epoch={T0}')
for attempt in range(1, 40):
    nxt = first_unshot()
    if nxt >= 160:
        log(f'DONE: f000..f159 all captured on v4 stage QS camera (attempt {attempt})')
        sys.exit(0)
    avail, ld = wait_for_headroom()
    end = min(nxt + 30, 160)
    log(f'attempt {attempt}: STARTFRAME={nxt} nframes={end} t={time.strftime("%H:%M:%S")} MemAvailable={avail}MB load1={ld}')
    env = dict(os.environ, STARTFRAME=str(nxt), PRESERVE_MEASURES='1', STAGE='stage-afro-v4.html')
    with open(f'{W}/work/shoot-v4-{nxt:03d}.log', 'w') as lf:
        r = subprocess.run([sys.executable, f'{W}/scripts/shoot_fix.py', 'after',
                            'proof/megami-afro-v4/frames-after', str(end), QS],
                           cwd=W, env=env, stdout=lf, stderr=subprocess.STDOUT)
    log(f'  segment exit={r.returncode} first_unshot now={first_unshot()}')
    time.sleep(60)
log('EXHAUSTED attempts; first_unshot =', first_unshot())
sys.exit(1)
