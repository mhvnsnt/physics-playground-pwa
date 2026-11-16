#!/usr/bin/env python3
"""Batch-run track_deep.py over tracked videos in order. Resume-safe: skips
videos whose _summary.json already exists. Usage: run_batch.py START END
where START/END are positions in tracked.json (0-based, END exclusive),
or run_batch.py ALL."""
import json, os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
VENV_PY = os.path.join(BASE, "venv", "bin", "python")
TRACK = os.path.join(HERE, "tracked.json")
if not os.path.exists(TRACK):
    import shutil
    shutil.copy("/tmp/tracked.json", TRACK)
videos = json.load(open(TRACK))
if sys.argv[1] == "ALL":
    sel = videos
else:
    sel = videos[int(sys.argv[1]):int(sys.argv[2])]
log = open(os.path.join(HERE, "batch.log"), "a")
for r in sel:
    v = r["video"]
    stem = r["mp4"].replace(".mp4", "")
    out = os.path.join(HERE, f"v{v:03d}_{stem}")
    if os.path.exists(out + "_summary.json") and os.path.exists(out + "_face.csv"):
        print(f"v{v}: SKIP already done", flush=True); continue
    t0 = time.time()
    p = subprocess.run([VENV_PY, os.path.join(HERE, "track_deep.py"),
                        os.path.join(BASE, r["mp4"]), out],
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    line = f"v{v}: exit={p.returncode} {time.time()-t0:.0f}s " + (p.stdout.strip().splitlines()[-1] if p.stdout.strip() else "")
    print(line, flush=True); log.write(line + "\n"); log.flush()
    if p.returncode != 0:
        log.write(p.stdout[-2000:] + "\n"); log.flush()
print("BATCH DONE", flush=True)
