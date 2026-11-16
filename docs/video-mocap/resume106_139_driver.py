#!/usr/bin/env python3
"""Resume driver: Miss Anjela chunk 106-139, tiles 112-139 (tile 111 handled manually).
Per tile: CLAIM, yt-dlp reel then m.watch fallback, ffprobe, AV1->H264 copy,
tracker copy+run, scene cuts, CSV counts, contact sheet, facts.json.
Does NOT write REPORT.md / motion-notes / INDEX-UPDATE.md (those need visual
content checks afterwards) and does NOT touch MASTER-INDEX.json or tiles 106-111.
Appends progress after every tile. Failed tiles get FAILED.md, no retries."""
import json, os, re, subprocess, sys, hashlib, shutil

BASE = os.path.expanduser("~/workspace/video-mocap")
CHUNK = os.path.join(BASE, "miss-anjela-chunk-106-139.json")
PROG = os.path.join(BASE, "miss-anjela-chunk-106-139-progress.json")
LOG = os.path.join(BASE, "miss-anjela-chunk-106-139-resume.log")
CLAIM_TMPL = ("Claimed by Miss Anjela tiles 38-174 batch, chunk 106-139: tile {t} = reel {r}, "
              "Miss Anjela Facebook Reels grid, profile 61574768731891, verified 2026-11-04.")

def log(msg):
    print(msg, flush=True)
    with open(LOG, "a") as f: f.write(msg + "\n")

def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)

def load_progress():
    with open(PROG) as f: return json.load(f)

def save_progress(p):
    with open(PROG, "w") as f: json.dump(p, f, indent=2)

def append_progress(p, entry):
    p["tiles"] = [t for t in p["tiles"] if t["tile"] != entry["tile"]]
    p["tiles"].append(entry)
    p["tiles"].sort(key=lambda t: t["tile"])
    save_progress(p)

def ffprobe(path):
    r = run(["ffprobe", "-v", "error", "-select_streams", "v:0",
             "-show_entries", "stream=codec_name,width,height,avg_frame_rate,nb_frames",
             "-show_entries", "format=duration", "-of", "json", path])
    d = json.loads(r.stdout)
    s = d["streams"][0]; codec = s["codec_name"]
    num, den = s["avg_frame_rate"].split("/"); fps = int(num) / int(den)
    frames = int(s.get("nb_frames") or 0)
    if not frames:
        r2 = run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0",
                  "-show_entries", "stream=nb_read_frames", "-of", "json", path])
        frames = int(json.loads(r2.stdout)["streams"][0]["nb_read_frames"])
    return codec, int(s["width"]), int(s["height"]), fps, float(d["format"]["duration"]), frames

def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

def count_rows(path):
    if not os.path.exists(path): return 0
    with open(path) as f: return max(0, sum(1 for _ in f) - 1)

def scene_cuts(path, fps):
    r = run(["ffmpeg", "-hide_banner", "-loglevel", "info", "-i", path,
             "-vf", "select='gt(scene,0.4)',showinfo", "-f", "null", "-"])
    times = []
    for m in re.finditer(r"pts_time:([0-9.]+)", r.stderr):
        times.append(float(m.group(1)))
    return sorted(set(int(round(t * fps)) for t in times))

def main():
    tiles = json.load(open(CHUNK))
    prog = load_progress()
    done = {t["tile"] for t in prog["tiles"]}
    for tile, reel, vid in tiles:
        if tile < 112 or tile in done:
            continue
        folder = os.path.join(BASE, f"video{vid}")
        os.makedirs(folder, exist_ok=True)
        claim = os.path.join(folder, "CLAIM.txt")
        if not os.path.exists(claim):
            open(claim, "w").write(CLAIM_TMPL.format(t=tile, r=reel))
        log(f"=== tile {tile} video {vid} reel {reel} ===")
        # DOWNLOAD
        dl_path = None; err_text = ""
        for url in (f"https://www.facebook.com/reel/{reel}/",
                    f"https://m.facebook.com/watch/?v={reel}/"):
            out = os.path.join(folder, f"v{vid}.mp4")
            if os.path.exists(out): os.remove(out)
            r = run(["python3", "-m", "yt_dlp", "-o", out, url], timeout=600)
            err_text = (r.stderr or "") + (r.stdout or "")
            if r.returncode == 0 and os.path.exists(out) and os.path.getsize(out) > 0:
                dl_path = out; break
            log(f"  download failed ({url}): " + (r.stderr.strip().splitlines()[-1] if r.stderr.strip() else f"rc={r.returncode}"))
        if not dl_path:
            last = ""
            for line in err_text.splitlines():
                if "ERROR" in line: last = line.strip()
            open(os.path.join(folder, "FAILED.md"), "w").write(
                f"# Tile {tile} / video {vid} — FAILED\n\nReel: {reel}\n"
                f"Canonical: https://www.facebook.com/reel/{reel}/\nError: {last}\n\n"
                "Both pinned forms failed (reel URL, then m.facebook.com/watch/?v=). "
                "No retries, no guessed URLs, no private-video tool. For FDown list.\n")
            append_progress(prog, {"tile": tile, "reel": reel, "video": vid,
                                   "status": "failed", "error": last})
            log(f"  FAILED tile {tile}")
            continue
        # VERIFY
        codec, w, h, fps, dur, frames = ffprobe(dl_path)
        size = os.path.getsize(dl_path); digest = sha(dl_path)
        track_file = dl_path
        h264 = None
        if codec == "av1":
            h264 = os.path.join(folder, f"v{vid}-h264.mp4")
            run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", dl_path,
                 "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-c:a", "copy", h264])
            track_file = h264
        log(f"  verified: {size} B {codec} {w}x{h} {fps}fps {dur:.3f}s {frames} frames sha={digest[:12]}...")
        # TRACKER
        src = open(os.path.join(BASE, "video250", "track250.py")).read()
        src = src.replace("v250", f"v{vid}")
        if track_file != dl_path:
            src = src.replace(f"v{vid}.mp4", os.path.basename(track_file))
        open(os.path.join(folder, f"track{vid}.py"), "w").write(src)
        for tf in ("face_landmarker.task", "hand_landmarker.task", "selfie_segmenter.tflite"):
            shutil.copy(os.path.join(BASE, "video250", tf), os.path.join(folder, tf))
        env = dict(os.environ, LD_LIBRARY_PATH=os.path.join(BASE, "lib"))
        r = run([os.path.join(BASE, "venv", "bin", "python"), os.path.join(folder, f"track{vid}.py")],
                env=env, timeout=3600, cwd=folder)
        if r.returncode != 0:
            log(f"  TRACKER ERROR tile {tile}: " + (r.stderr.strip()[-500:] or "unknown"))
            open(os.path.join(folder, "TRACKER-ERROR.txt"), "w").write(r.stderr + "\n" + r.stdout)
            append_progress(prog, {"tile": tile, "reel": reel, "video": vid,
                                   "status": "track-error", "error": (r.stderr.strip()[-500:] or "unknown")})
            continue
        counts = {k: count_rows(os.path.join(folder, f"v{vid}_{k}.csv")) for k in
                  ("pose", "face_mesh", "face_blendshapes", "eyes_lips", "hands", "body_params")}
        cuts = scene_cuts(track_file, fps)
        # contact sheet: first, quartiles, last
        idxs = sorted(set([0, frames // 4, frames // 2, 3 * frames // 4, frames - 1]))
        sel = "+".join(f"eq(n\\,{i})" for i in idxs)
        run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", track_file,
             "-vf", f"select='{sel}',scale=360:-1,tile={len(idxs)}x1", "-frames:v", "1",
             os.path.join(folder, f"v{vid}_sheet.jpg")])
        facts = {"tile": tile, "reel": reel, "video": vid, "status": "tracked",
                 "file": f"v{vid}.mp4", "h264_copy": os.path.basename(h264) if h264 else None,
                 "bytes": size, "codec": codec, "width": w, "height": h, "fps": fps,
                 "duration_s": round(dur, 3), "frames": frames, "sha256": digest,
                 "counts": counts, "scene_cut_frames": cuts,
                 "contact_frames": idxs, "track_file_used": os.path.basename(track_file)}
        json.dump(facts, open(os.path.join(folder, "facts.json"), "w"), indent=2)
        append_progress(prog, {"tile": tile, "reel": reel, "video": vid,
                               "status": "tracked-pending-report", "facts": facts})
        log(f"  TRACKED tile {tile}: counts={counts} cuts={cuts}")
    log("DRIVER DONE")

if __name__ == "__main__":
    main()
