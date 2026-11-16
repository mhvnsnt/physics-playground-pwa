#!/usr/bin/env python3
"""Workbench demos for every retarget GLB in retarget/.
Skips existing demo mp4s. 12 frames, 480x480, front camera (minus-Y), 6 fps mp4.
Usage: python3 demo_batch.py  (run AFTER retarget_batch finishes; do NOT run in parallel with it)"""
import os, subprocess, sys, json, glob
BASE = os.path.dirname(os.path.abspath(__file__))
BLENDER = os.path.expanduser("~/workspace/blender/blender-5.2.0-linux-x64/blender")
DEMOS = os.path.join(BASE, "demos")
os.makedirs(DEMOS, exist_ok=True)
log_path = os.path.join(DEMOS, "demo_log.json")
log = json.load(open(log_path)) if os.path.exists(log_path) else []
done = {e["stem"] for e in log if e.get("mp4")}
for glb in sorted(glob.glob(os.path.join(BASE, "retarget", "*-retarget.glb"))):
    stem = os.path.basename(glb).replace("-retarget.glb", "")
    mp4 = os.path.join(DEMOS, f"{stem}-demo.mp4")
    if stem in done or os.path.exists(mp4):
        print(f"skip existing {stem}", flush=True); continue
    outdir = os.path.join(DEMOS, stem)
    print(f"demo {stem} from {glb}", flush=True)
    r = subprocess.run([BLENDER, "--background", "--python", os.path.join(BASE, "render_demo.py"),
                        "--", glb, outdir], capture_output=True, text=True, timeout=1200)
    frames = sorted(glob.glob(os.path.join(outdir, "frame_*.png")))
    if len(frames) < 2:
        print(f"  DEMO FAILED {stem}: {len(frames)} frames; tail={(r.stdout+r.stderr)[-300:]}", flush=True)
        log.append({"stem": stem, "glb": glb, "frames": len(frames), "error": (r.stdout+r.stderr)[-300:]})
        json.dump(log, open(log_path, "w"), indent=1); continue
    ff = subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", "6", "-i",
                         os.path.join(outdir, "frame_%04d.png"), "-c:v", "libx264",
                         "-pix_fmt", "yuv420p", mp4], capture_output=True, text=True, timeout=300)
    entry = {"stem": stem, "glb": glb, "frames": len(frames), "mp4": mp4,
             "mp4_bytes": os.path.getsize(mp4) if os.path.exists(mp4) else None}
    log.append(entry); json.dump(log, open(log_path, "w"), indent=1)
    print(f"  -> {entry}", flush=True)
print("DEMO DONE", len(log))
