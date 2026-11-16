import os, glob, subprocess, sys, json
base=os.path.expanduser("~/workspace/video-mocap")
rich=[3,9,14,18,22,39,43,50,53,55,56,62,65,66,69,73,74,75,83,87,91,92,100,105,108,110,117,122,125,127]
def source(num):
    pats=[f"v{num}-*_h264.mp4", f"v{num:02d}-*_h264.mp4", f"v{num}-h264.mp4", f"v{num:02d}-h264.mp4", f"v{num}.mp4", f"v{num:02d}.mp4", f"v{num}-*.mp4"]
    for p in pats:
        fs=sorted(glob.glob(os.path.join(base,p)))
        if fs: return fs[0]
    # descriptive 1-5 not in rich list; fallback any
    return ""
log=open(os.path.expanduser("~/workspace/backfill-work/progress.log"),"a")
for num in rich:
    src=source(num)
    outdir=os.path.expanduser(f"~/workspace/backfill-work/fullface/video{num:03d}")
    os.makedirs(outdir, exist_ok=True)
    done=os.path.join(outdir, f"v{num:03d}_face_mesh.csv")
    if os.path.exists(done):
        log.write(f"{num} SKIP already done\n"); log.flush(); continue
    if not src:
        log.write(f"{num} NO-SOURCE\n"); log.flush(); continue
    log.write(f"{num} START {src}\n"); log.flush()
    env=dict(os.environ); env["LD_LIBRARY_PATH"]=os.path.join(base,"lib")
    r=subprocess.run([os.path.join(base,"venv/bin/python"), os.path.expanduser("~/workspace/backfill-work/backfill_track.py"), src, outdir, f"v{num:03d}"],
                     capture_output=True, text=True, env=env, timeout=3600)
    tail=(r.stdout or "")[-500:]
    log.write(f"{num} EXIT {r.returncode} {tail}\n"); log.flush()
    if r.returncode!=0:
        log.write(f"{num} STDERR {(r.stderr or '')[-800:]}\n"); log.flush()
log.write("ALL-DONE\n"); log.flush()
print("done")
