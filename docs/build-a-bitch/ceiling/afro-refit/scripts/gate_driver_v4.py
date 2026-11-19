import os, subprocess, sys, time, json
# V4 gate driver: crash-loops shoot_gate_v4.py until work/gate-v4.jsonl
# covers frames 0-159 (vert inside/maxPen per frame + triDiag at the
# DIAG_FRAMES). shoot_gate_v4.py auto-resumes from the jsonl; each
# attempt re-steps silently to the resume point (deterministic sim).
# Never kills a running child; never touches the render.
W = '/home/hatch/workspace/_afro-refit-20261110'
OUT = f'{W}/work/gate-v4.jsonl'
LOG = open(f'{W}/work/gate-v4-driver.log', 'a')
def log(*a):
    print(*a, flush=True); print(*a, file=LOG, flush=True)
def coverage():
    if not os.path.exists(OUT):
        return set()
    done = set()
    for line in open(OUT):
        try:
            done.add(json.loads(line)['frame'])
        except Exception:
            pass
    return done
log(f'gate-v4 driver start t={time.strftime("%H:%M:%S")} already-recorded={len(coverage())}')
for attempt in range(1, 16):
    done = coverage()
    if len(done) >= 160 and min(done) == 0 and max(done) == 159:
        log(f'DONE: gate-v4.jsonl covers 0-159 ({len(done)} frames) on attempt {attempt}')
        sys.exit(0)
    log(f'attempt {attempt}: recorded={len(done)} t={time.strftime("%H:%M:%S")}')
    with open(f'{W}/work/gate-v4-run.log', 'a') as lf:
        lf.write(f'\n=== driver attempt {attempt} {time.strftime("%Y-%m-%d %H:%M:%S")} ===\n')
        r = subprocess.run([sys.executable, f'{W}/scripts/shoot_gate_v4.py'],
                           cwd=W, stdout=lf, stderr=subprocess.STDOUT)
    log(f'  exit={r.returncode} recorded now={len(coverage())}')
    time.sleep(3)
log('EXHAUSTED attempts; recorded =', len(coverage()))
sys.exit(1)
