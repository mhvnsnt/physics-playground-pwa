#!/usr/bin/env python3
"""Miss Anjela chunk 106-139 driver: download, verify, track, scene-detect, stats.
Content/segment labels are filled in a second pass after viewing contact sheets."""
import json, os, subprocess, sys, hashlib, shutil, csv

BASE = os.path.expanduser("~/workspace/video-mocap")
CHUNK = json.load(open(os.path.join(BASE, "miss-anjela-chunk-106-139.json")))
PROG = os.path.join(BASE, "miss-anjela-chunk-106-139-progress.json")
VENV_PY = os.path.join(BASE, "venv/bin/python")
ENV = dict(os.environ, LD_LIBRARY_PATH=os.path.join(BASE, "lib"))

def run(cmd, timeout=900, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, **kw)

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

def ffprobe(path):
    r = run(["ffprobe", "-v", "quiet", "-print_format", "json", "-show_streams", "-show_format", path])
    d = json.loads(r.stdout)
    vs = [s for s in d["streams"] if s["codec_type"] == "video"][0]
    num, den = vs.get("r_frame_rate", "30/1").split("/")
    fps = float(num) / float(den) if float(den) else 30.0
    return {"codec": vs["codec_name"], "w": int(vs["width"]), "h": int(vs["height"]),
            "fps": round(fps, 3), "duration": round(float(d["format"]["duration"]), 3),
            "frames": int(vs.get("nb_frames") or d["format"].get("nb_frames") or 0)}

def count_detected(path, col="detected"):
    n = d = 0
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            n += 1
            if row.get(col) == "1": d += 1
    return d, n

def scene_cuts(path):
    r = run(["ffmpeg", "-i", path, "-vf", "select='gt(scene,0.4)',showinfo", "-f", "null", "-"], timeout=600)
    cuts = []
    for line in (r.stderr or "").splitlines():
        if "showinfo" in line and " n:" in line:
            try:
                n = int(line.split(" n:")[1].split()[0])
                cuts.append(n)
            except Exception:
                pass
    return cuts

def load_prog():
    if os.path.exists(PROG):
        return json.load(open(PROG))
    return {"chunk": "106-139", "tiles": []}

def save_prog(p):
    json.dump(p, open(PROG, "w"), indent=2)

def process(tile, reel, vn):
    folder = os.path.join(BASE, f"video{vn}")
    os.makedirs(folder, exist_ok=True)
    claim = (f"Claimed by Miss Anjela tiles 38-174 batch, chunk 106-139: tile {tile} = reel {reel}, "
             "Miss Anjela Facebook Reels grid, profile 61574768731891, verified 2026-11-04.")
    open(os.path.join(folder, "CLAIM.txt"), "w").write(claim + "\n")
    prog = load_prog()
    entry = {"tile": tile, "reel": reel, "video": vn}
    mp4 = os.path.join(folder, f"v{vn}.mp4")
    if not os.path.exists(mp4):
        err = ""
        for url in (f"https://www.facebook.com/reel/{reel}/",
                    f"https://m.facebook.com/watch/?v={reel}/"):
            r = run(["python3", "-m", "yt_dlp", "-o", mp4, "--no-playlist", url], timeout=600)
            if r.returncode == 0 and os.path.exists(mp4) and os.path.getsize(mp4) > 0:
                break
            err = (r.stderr or r.stdout or "")[-800:]
            if os.path.exists(mp4): os.remove(mp4)
        else:
            open(os.path.join(folder, "FAILED.md"), "w").write(
                f"# Video {vn} FAILED\n\n- Tile: {tile}\n- Reel ID: {reel}\n- Canonical: https://www.facebook.com/reel/{reel}/\n"
                f"- Mobile: https://m.facebook.com/watch/?v={reel}/\n- Error (last attempt):\n```\n{err}\n```\n"
                "- Both pinned forms failed; goes on the FDown list for the parent.\n")
            entry.update({"status": "failed", "error": err[-300:]})
            prog["tiles"] = [t for t in prog["tiles"] if t["tile"] != tile] + [entry]
            save_prog(prog)
            print(f"tile {tile} video {vn}: FAILED", flush=True)
            return entry
    facts = ffprobe(mp4)
    facts["bytes"] = os.path.getsize(mp4)
    facts["sha256"] = sha256(mp4)
    track_file = mp4
    if facts["codec"] == "av1":
        h264 = os.path.join(folder, f"v{vn}-h264.mp4")
        if not os.path.exists(h264):
            run(["ffmpeg", "-y", "-i", mp4, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "copy", h264], timeout=900)
        track_file = h264
        facts["h264_copy"] = f"v{vn}-h264.mp4"
    # tracker script
    src = open(os.path.join(BASE, "video250/track250.py")).read()
    script = src.replace("v250", f"v{vn}")
    if track_file != mp4:
        script = script.replace(f"v{vn}.mp4", f"v{vn}-h264.mp4")
    open(os.path.join(folder, f"track{vn}.py"), "w").write(script)
    for f in ("face_landmarker.task", "hand_landmarker.task", "selfie_segmenter.tflite"):
        dst = os.path.join(folder, f)
        if not os.path.exists(dst):
            shutil.copy(os.path.join(BASE, "video250", f), dst)
    # run tracker
    tr = run([VENV_PY, os.path.join(folder, f"track{vn}.py")], timeout=3600, cwd=folder, env=ENV)
    if tr.returncode != 0 or not os.path.exists(os.path.join(folder, f"v{vn}_pose.csv")):
        entry.update({"status": "tracker_failed", "facts": facts,
                      "tracker_error": (tr.stderr or tr.stdout or "")[-1000:]})
        prog["tiles"] = [t for t in prog["tiles"] if t["tile"] != tile] + [entry]
        save_prog(prog)
        print(f"tile {tile} video {vn}: TRACKER FAILED", flush=True)
        return entry
    counts = {}
    for name, col in [("pose", "detected"), ("face_mesh", "detected"), ("face_blendshapes", "detected"),
                      ("eyes_lips", "detected"), ("hands", "detected"), ("body_params", "seg_detected")]:
        try:
            d, n = count_detected(os.path.join(folder, f"v{vn}_{name}.csv"), col)
            counts[name] = {"detected": d, "rows": n}
        except Exception as e:
            counts[name] = {"error": str(e)}
    cuts = scene_cuts(mp4)
    # contact sheet: frames at 0,25,50,75,99%
    nfr = facts["frames"] or counts["pose"]["rows"]
    idxs = sorted(set([0, nfr // 4, nfr // 2, 3 * nfr // 4, max(0, nfr - 1)]))
    sheet = os.path.join(folder, "sheet.jpg")
    filt = ",".join(f"[{i}:v]scale=240:-1[im{i}]" for i in range(len(idxs))) + ";" + "".join(f"[im{i}]" for i in range(len(idxs))) + f"hstack=inputs={len(idxs)}[out]"
    sel = "+".join(f"eq(n\\,{i})" for i in idxs)
    run(["ffmpeg", "-y", "-i", mp4, "-vf", f"select='{sel}',{filt}", "-frames:v", "1", "-q:v", "4", sheet], timeout=300)
    entry.update({"status": "tracked", "facts": facts, "counts": counts, "scene_cuts": cuts,
                  "sheet_frames": idxs})
    prog["tiles"] = [t for t in prog["tiles"] if t["tile"] != tile] + [entry]
    save_prog(prog)
    print(f"tile {tile} video {vn}: TRACKED {facts['bytes']}B {facts['codec']} {facts['w']}x{facts['h']} {facts['fps']}fps {facts['duration']}s frames={nfr} counts={counts} cuts={cuts}", flush=True)
    return entry

if __name__ == "__main__":
    only = [int(a) for a in sys.argv[1:]]
    for tile, reel, vn in CHUNK:
        if only and tile not in only: continue
        try:
            process(tile, reel, vn)
        except Exception as e:
            print(f"tile {tile} video {vn}: EXCEPTION {e}", flush=True)
            prog = load_prog()
            prog["tiles"] = [t for t in prog["tiles"] if t["tile"] != tile] + [{"tile": tile, "reel": reel, "video": vn, "status": "exception", "error": str(e)}]
            save_prog(prog)
