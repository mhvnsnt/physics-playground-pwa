#!/usr/bin/env python3
"""Per-video stats from tracked CSVs + scene cuts. Usage: stats.py <num>"""
import sys, csv, json, subprocess, os
num = sys.argv[1]
base = f"/home/hatch/workspace/video-mocap/video{num}"
def load(name):
    p = f"{base}/{name}"
    if not os.path.exists(p): return []
    with open(p) as f: return list(csv.DictReader(f))
pose = load(f"v{num}_pose.csv"); face = load(f"v{num}_face_blendshapes.csv")
eyes = load(f"v{num}_eyes_lips.csv"); hands = load(f"v{num}_hands.csv"); params = load(f"v{num}_body_params.csv")
def det(rows): return sum(1 for r in rows if r.get("detected") == "1")
def mx(rows, col):
    vals = []
    for r in rows:
        try: vals.append(float(r[col]))
        except Exception: pass
    if not vals: return None
    i = int(max(range(len(vals)), key=lambda k: vals[k]))
    return {"max": round(max(vals), 4), "frame": i}
out = {"video": num, "frames": len(pose),
       "pose": f"{det(pose)}/{len(pose)}", "face_mesh": f"{det(face)}/{len(face)}",
       "face_blend": f"{det(face)}/{len(face)}",
       "hands_frames": sum(1 for r in hands if r.get("detected") == "1"),
       "hands_2": sum(1 for r in hands if r.get("n_hands") == "2"),
       "hands_1": sum(1 for r in hands if r.get("n_hands") == "1"),
       "seg_rows": len(params)}
for col in ["mouthPucker", "jawOpen", "browInnerUp", "mouthSmileLeft", "mouthSmileRight",
            "eyeBlinkLeft", "eyeBlinkRight", "eyeLookUpLeft", "eyeLookUpRight", "cheekPuff", "mouthFrownLeft"]:
    out[col] = mx(face, col)
# scene cuts on tracking source
src = f"{base}/v{num}_h264.mp4" if os.path.exists(f"{base}/v{num}_h264.mp4") else f"{base}/v{num}.mp4"
try:
    import re as _re2
    r = subprocess.run(["ffmpeg", "-v", "info", "-i", src, "-filter:v", "select='gt(scene,0.35)',showinfo", "-f", "null", "-"],
                       capture_output=True, text=True, timeout=300)
    cuts = []
    for line in (r.stderr or "").splitlines():
        if "Parsed_showinfo" in line and "pts_time:" in line:
            m = _re2.search(r"pts_time:\s*([0-9.]+)", line)
            if m: cuts.append(round(float(m.group(1)) * 30))
    out["scene_cuts_gt0.35_pts"] = cuts
except Exception as e: out["scene_cuts_error"] = str(e)
print(json.dumps(out, indent=2))
