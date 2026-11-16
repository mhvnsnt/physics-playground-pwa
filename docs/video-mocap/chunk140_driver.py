#!/usr/bin/env python3
"""Chunk 140-174 driver: claim, download, probe, track, scene cuts, stats. One tile per invocation."""
import json, os, subprocess, sys, csv, hashlib, re, shutil, math
BASE = os.path.expanduser("~/workspace/video-mocap")
CHUNK = json.load(open(os.path.join(BASE, "miss-anjela-chunk-140-174.json")))
PROG = os.path.join(BASE, "miss-anjela-chunk-140-174-progress.json")

def load_prog():
    if os.path.exists(PROG):
        try: return json.load(open(PROG))
        except Exception: return []
    return []

def save_prog(p):
    json.dump(p, open(PROG, "w"), indent=2)

def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=kw.pop("timeout", 600), **kw)

def probe(path):
    r = run(["ffprobe", "-v", "quiet", "-print_format", "json", "-show_streams", "-show_format", path])
    j = json.loads(r.stdout)
    st = [s for s in j["streams"] if s["codec_type"] == "video"][0]
    w, h = int(st["width"]), int(st["height"])
    fps = eval(st.get("avg_frame_rate", "30/1"))
    dur = float(j["format"]["duration"])
    frames = int(st.get("nb_frames", round(dur * fps)))
    return {"codec": st["codec_name"], "width": w, "height": h, "fps": round(fps, 3), "duration": round(dur, 3), "frames": frames}

def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

def counts(folder, n):
    out = {}
    def cnt(fn, col="detected"):
        p = os.path.join(folder, fn)
        if not os.path.exists(p): return 0
        with open(p) as f:
            rows = list(csv.DictReader(f))
        return sum(1 for r in rows if r.get(col) in ("1", "True", "true"))
    out["pose"] = cnt(f"v{n}_pose.csv")
    out["face_mesh"] = cnt(f"v{n}_face_mesh.csv")
    out["blend"] = cnt(f"v{n}_face_blendshapes.csv")
    out["eyes"] = cnt(f"v{n}_eyes_lips.csv")
    out["hands"] = cnt(f"v{n}_hands.csv")
    bp = os.path.join(folder, f"v{n}_body_params.csv")
    out["body_rows"] = sum(1 for _ in open(bp)) - 1 if os.path.exists(bp) else 0
    out["seg_mask"] = cnt(f"v{n}_body_params.csv", "seg_detected")
    return out

def scene_cuts(path, total):
    # ffmpeg scene detection, threshold 0.4
    r = run(["ffmpeg", "-i", path, "-filter:v", "select='gt(scene,0.4)',showinfo", "-f", "null", "-"], timeout=300)
    frames = []
    for m in re.finditer(r"n:\s*(\d+)", r.stderr):
        frames.append(int(m.group(1)))
    frames = sorted(set(frames))
    return frames

def medians(folder, n):
    import statistics
    out = {}
    bp = os.path.join(folder, f"v{n}_body_params.csv")
    if os.path.exists(bp):
        with open(bp) as f: rows = list(csv.DictReader(f))
        for col in ["shoulder_width_pose_norm", "hip_width_pose_norm", "shoulder_width_mask_px", "chest_width_mask_px", "waist_width_mask_px", "hip_width_mask_px", "thigh_width_mask_px", "calf_width_mask_px", "hip_cx", "hip_cy"]:
            vals = []
            for r in rows:
                try:
                    if r.get(col) not in (None, "", "NOT VISIBLE"): vals.append(float(r[col]))
                except Exception: pass
            if vals: out[col] = {"median": round(statistics.median(vals), 4), "n": len(vals), "min": round(min(vals), 4), "max": round(max(vals), 4)}
    bl = os.path.join(folder, f"v{n}_face_blendshapes.csv")
    if os.path.exists(bl):
        with open(bl) as f: rows = list(csv.DictReader(f))
        out["blend_cols"] = [c for c in rows[0].keys() if c not in ("frame", "t", "detected")] if rows else []
        out["has_tongue"] = any("tongue" in c.lower() for c in out["blend_cols"])
        for col in ["jawOpen", "mouthPucker", "mouthSmileLeft", "mouthSmileRight", "browInnerUp", "browDownLeft", "browDownRight"]:
            vals = []
            for r in rows:
                try:
                    if r.get(col) not in (None, ""): vals.append(float(r[col]))
                except Exception: pass
            if vals: out["blend_" + col] = {"median": round(statistics.median(vals), 4), "max": round(max(vals), 4)}
    return out

def main():
    tile = int(sys.argv[1])
    item = [x for x in CHUNK if x[0] == tile]
    if not item: print("tile not in chunk"); return 2
    _, reel, n = item[0]
    folder = os.path.join(BASE, f"video{n}")
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, "CLAIM.txt"), "w") as f:
        f.write(f"Claimed by Miss Anjela tiles 38-174 batch, chunk 140-174: tile {tile} = reel {reel}, Miss Anjela Facebook Reels grid, profile 61574768731891, verified 2026-11-04.\n")
    prog = load_prog()
    prog = [p for p in prog if p.get("tile") != tile]
    # download
    target = os.path.join(folder, f"v{n}.mp4")
    err = ""
    if not os.path.exists(target) or os.path.getsize(target) < 10000:
        for url in [f"https://www.facebook.com/reel/{reel}/", f"https://m.facebook.com/watch/?v={reel}/"]:
            r = run(["python3", "-m", "yt_dlp", "-o", os.path.join(folder, "dl.%(ext)s"), url], timeout=300)
            cands = [os.path.join(folder, x) for x in os.listdir(folder) if x.startswith("dl.")]
            if r.returncode == 0 and cands:
                shutil.move(cands[0], target); err = ""; break
            err = (r.stderr or r.stdout)[-800:]
            for c in cands:
                try: os.remove(c)
                except Exception: pass
        if not os.path.exists(target):
            with open(os.path.join(folder, "FAILED.md"), "w") as f:
                f.write(f"# FAILED tile {tile} video {n}\nReel: {reel}\nCanonical: https://www.facebook.com/reel/{reel}/\nError (both forms tried):\n{err}\n")
            prog.append({"tile": tile, "reel": reel, "video": n, "status": "failed", "error": err[-300:]})
            save_prog(prog); print(f"FAILED {tile} {err[-300:]}"); return 0
    facts = probe(target)
    facts["bytes"] = os.path.getsize(target); facts["sha256"] = sha(target)
    # h264 copy if AV1
    work = target
    if facts["codec"] == "av1":
        h264 = os.path.join(folder, f"v{n}-h264.mp4")
        if not os.path.exists(h264):
            run(["ffmpeg", "-y", "-i", target, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "copy", h264], timeout=600)
        work = h264
    # tracker
    src = open(os.path.join(BASE, "video250", "track250.py")).read()
    src = src.replace("v250.mp4", os.path.basename(work)).replace("v250_", f"v{n}_")
    # video250 tracker hardcodes VIDEO = BASE/v250.mp4 ; after replace it's work basename, good if work in same folder
    with open(os.path.join(folder, f"track{n}.py"), "w") as f: f.write(src)
    for fn in ["face_landmarker.task", "hand_landmarker.task", "selfie_segmenter.tflite"]:
        shutil.copy(os.path.join(BASE, "video250", fn), os.path.join(folder, fn))
    env = dict(os.environ); env["LD_LIBRARY_PATH"] = os.path.join(BASE, "lib")
    r = subprocess.run([os.path.join(BASE, "venv", "bin", "python"), os.path.join(folder, f"track{n}.py")],
                       capture_output=True, text=True, timeout=1800, cwd=folder, env=env)
    with open(os.path.join(folder, f"track{n}.log"), "w") as f: f.write(r.stdout + "\n" + r.stderr)
    if r.returncode != 0:
        prog.append({"tile": tile, "reel": reel, "video": n, "status": "tracker_failed", "facts": facts, "error": (r.stderr or r.stdout)[-500:]})
        save_prog(prog); print(f"TRACKER_FAILED {tile}"); return 0
    # frames
    os.makedirs(os.path.join(folder, "frames"), exist_ok=True)
    fr = facts["frames"]
    checks = sorted(set([0, fr // 4, fr // 2, 3 * fr // 4, fr - 1]))
    for c in checks:
        run(["ffmpeg", "-y", "-v", "error", "-i", target, "-vf", f"select='eq(n\\,{c})'", "-vframes", "1", os.path.join(folder, "frames", f"check_{c}.jpg")], timeout=120)
    cuts = scene_cuts(target, fr)
    cnt = counts(folder, n); med = medians(folder, n)
    rec = {"tile": tile, "reel": reel, "video": n, "status": "tracked", "facts": facts, "work_file": os.path.basename(work),
           "counts": cnt, "medians": med, "scene_cut_frames": cuts, "checks": checks}
    prog.append(rec); save_prog(prog)
    json.dump(rec, open(os.path.join(folder, "stats.json"), "w"), indent=2)
    print(json.dumps(rec, indent=2)); return 0

if __name__ == "__main__":
    sys.exit(main())
