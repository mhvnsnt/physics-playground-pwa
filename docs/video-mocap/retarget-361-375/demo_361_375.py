#!/usr/bin/env python3
"""Workbench demos for every retarget GLB in retarget-361-375/.
Adapted from video-mocap/demo_batch.py (which hardcodes retarget/).
Skips the duplicate v371_whole-kiriko (canonical v371-kiriko is demoed).
Reuses existing 12-frame dirs (v371-adri) instead of re-rendering.
12 frames, 480x480, bright plain background, 6 fps mp4.
Run AFTER all retargets finish; do NOT run in parallel with retarget Blender.
Usage: python3 demo_361_375.py  (run from ~/workspace/video-mocap/)
"""
import glob
import json
import os
import subprocess

BASE = os.path.dirname(os.path.abspath(__file__))  # retarget-361-375/
MOCAP = os.path.dirname(BASE)
BLENDER = os.path.expanduser("~/workspace/blender/blender-5.2.0-linux-x64/blender")
RENDER_DEMO = os.path.join(MOCAP, "render_demo.py")
DEMOS = os.path.join(BASE, "demos")
os.makedirs(DEMOS, exist_ok=True)
log_path = os.path.join(DEMOS, "demo_log.json")
log = json.load(open(log_path)) if os.path.exists(log_path) else []
done = {e["stem"] for e in log if e.get("mp4")}

SKIP = {"v371_whole-kiriko"}  # duplicate of v371-kiriko-retarget.glb
for glb in sorted(glob.glob(os.path.join(BASE, "*-retarget.glb"))):
    stem = os.path.basename(glb).replace("-retarget.glb", "")
    if stem in SKIP:
        print(f"skip duplicate {stem}", flush=True)
        continue
    mp4 = os.path.join(DEMOS, f"{stem}-demo.mp4")
    if stem in done or os.path.exists(mp4):
        print(f"skip existing {stem}", flush=True)
        continue
    outdir = os.path.join(DEMOS, stem)
    frames = sorted(glob.glob(os.path.join(outdir, "frame_*.png")))
    if len(frames) < 12:
        print(f"demo {stem} from {glb}", flush=True)
        r = subprocess.run([BLENDER, "--background", "--python", RENDER_DEMO,
                            "--", glb, outdir],
                           capture_output=True, text=True, timeout=1200)
        frames = sorted(glob.glob(os.path.join(outdir, "frame_*.png")))
    else:
        print(f"reuse {len(frames)} frames {stem}", flush=True)
    if len(frames) < 2:
        print(f"  DEMO FAILED {stem}: {len(frames)} frames", flush=True)
        log.append({"stem": stem, "glb": glb, "frames": len(frames),
                    "error": "fewer than 2 frames rendered"})
        json.dump(log, open(log_path, "w"), indent=1)
        continue
    ff = subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", "6", "-i",
                         os.path.join(outdir, "frame_%04d.png"), "-c:v", "libx264",
                         "-pix_fmt", "yuv420p", mp4],
                        capture_output=True, text=True, timeout=300)
    entry = {"stem": stem, "glb": glb, "frames": len(frames), "mp4": mp4,
             "mp4_bytes": os.path.getsize(mp4) if os.path.exists(mp4) else None,
             "ffmpeg_rc": ff.returncode}
    log.append(entry)
    json.dump(log, open(log_path, "w"), indent=1)
    print(f"  -> {entry}", flush=True)
print("DEMO DONE", len(log))
