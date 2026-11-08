"""Assemble per-clip + combined set videos from rendered frames (ffmpeg, no Blender).
Usage: python3 assemble.py <outdir> <char_label>
Reads <outdir>/render_plan.json, writes <outdir>/<label>_<clip>.mp4 per clip and
<outdir>/<label>_full_set.mp4 (clips in order idle, walk, sit, lean, dance, lie,
wave, reach, hands_on_hips), all bright renders already baked into the frames.
"""
import json, os, subprocess, sys, glob
outdir, label = sys.argv[1], sys.argv[2]
import re
plan_path = os.path.join(outdir, "render_plan.json")
if os.path.exists(plan_path):
    plan = json.load(open(plan_path))
else:
    # rebuild plan from frames on disk (resumed/killed render runs)
    cfg = json.load(open(os.path.join(outdir, "config.json")))
    plan = {}
    for fn in sorted(os.listdir(os.path.join(outdir, "frames"))):
        m = re.match(r"(.+)_(\d{4})\.png$", fn)
        if not m:
            continue
        c = m.group(1)
        step = cfg.get("render_step", {}).get(c, 4)
        fps = max(6, int(round(24 / step)))
        plan.setdefault(c, {"frames": [], "fps": fps, "step": step})
        plan[c]["frames"].append(os.path.join(outdir, "frames", fn))
order = ["idle", "walk", "sit", "lean", "dance", "lie", "wave", "reach", "hands_on_hips"]
clips = [c for c in order if c in plan]
made = {}
for c in clips:
    fps = plan[c]["fps"]
    frames = sorted(plan[c]["frames"])
    if not frames:
        continue
    lst = os.path.join(outdir, f"_list_{c}.txt")
    with open(lst, "w") as f:
        for fr in frames:
            f.write(f"file '{fr}'\n")
    mp4 = os.path.join(outdir, f"{label}_{c}.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
                    "-i", lst, "-vf", f"fps={fps},format=yuv420p",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", mp4], check=True)
    made[c] = mp4
    print("CLIP_VIDEO", c, mp4, os.path.getsize(mp4))
# combined: concat the per-clip mp4s, re-encode at 12 fps
cl = os.path.join(outdir, "_list_full.txt")
with open(cl, "w") as f:
    for c in clips:
        f.write(f"file '{made[c]}'\n")
full = os.path.join(outdir, f"{label}_full_set.mp4")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
                "-i", cl, "-vf", "fps=12,format=yuv420p",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", full], check=True)
print("FULL_SET_VIDEO", full, os.path.getsize(full))
json.dump(made, open(os.path.join(outdir, "videos.json"), "w"), indent=1)
