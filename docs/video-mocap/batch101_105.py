#!/usr/bin/env python3
"""Batch 59-100 driver (v2, crash-safe).
- One attempt per video for yt_info/download (no endless retry).
- Per-video try/except: a timeout or crash on one video records it and CONTINUES.
- Generic resume: existing pose CSV -> record from it; existing valid h264 -> track only.
- Writes batch101_105_results.json after EVERY video.
- Share links used directly via yt-dlp (no separate browser share/canonical step).
"""
import json, os, subprocess, sys, csv, statistics, traceback
BASE = os.path.dirname(os.path.abspath(__file__))
# Restart-proof EGL/GLES: workspace copies survive VM restarts that wipe /usr/lib.
os.environ["LD_LIBRARY_PATH"] = os.path.join(BASE, "lib") + ":" + os.environ.get("LD_LIBRARY_PATH", "")
YT_ENV = dict(os.environ, PYTHONPATH="/home/hatch/.local/lib/python3.12/site-packages")
LINKS = [(int(n), u, f"v{n}") for n, u in json.load(open(os.path.join(BASE, "links101_105.json")))]
OUTFILE = os.path.join(BASE, "batch101_105_results.json")

def run(cmd, env=None, timeout=300):
    return subprocess.run(cmd, capture_output=True, text=True, env=env or os.environ, timeout=timeout)

def yt_info(url):
    r = run(["python3", "-m", "yt_dlp", "--no-warnings", "-j", "--skip-download", url], env=YT_ENV, timeout=180)
    if r.returncode != 0:
        return None, (r.stderr or r.stdout)[-500:]
    try:
        return json.loads(r.stdout), ""
    except Exception as e:
        return None, f"info parse error: {e}; out={r.stdout[:300]}"

def probe(path):
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration,size,format_name",
             "-show_entries", "stream=codec_name,width,height,r_frame_rate", "-of", "json", path])
    try:
        return json.loads(r.stdout)
    except Exception:
        return {}

def h264_ok(path):
    pr = probe(path)
    try:
        return float(pr.get("format", {}).get("duration", 0)) > 0
    except Exception:
        return False

def stats(csv_path):
    rows = []
    with open(csv_path) as f:
        for row in csv.DictReader(f):
            if row.get("detected") != "1":
                continue
            try:
                hx, hy = float(row["hip_cx"]), float(row["hip_cy"])
            except Exception:
                continue
            if not (0 <= hx <= 1 and 0 <= hy <= 1):
                continue
            rows.append(row)
    def col(k):
        vals = []
        for r in rows:
            try: vals.append(float(r[k]))
            except Exception: pass
        return vals
    def rng_sd(k):
        v = col(k)
        if not v: return None
        return {"min": round(min(v), 4), "max": round(max(v), 4),
                "sd": round(statistics.pstdev(v), 4) if len(v) > 1 else 0.0}
    total = 0
    with open(csv_path) as f:
        total = sum(1 for _ in csv.DictReader(f))
    return {"sampled_total": total, "detected_filtered": len(rows),
            "detected_pct_filtered": round(100 * len(rows) / max(total, 1), 1),
            "hip_cx": rng_sd("hip_cx"), "hip_cy": rng_sd("hip_cy"),
            "sh_hip_dy": rng_sd("sh_hip_dy"), "torso_lean_deg": rng_sd("torso_lean_deg"),
            "hip_width": rng_sd("hip_width")}

def track_and_finish(rec, h264):
    trk = run([os.path.join(BASE, "venv", "bin", "python"), os.path.join(BASE, "track.py"), h264], timeout=1800)
    print("  track:", (trk.stdout or trk.stderr)[-300:], flush=True)
    csv_path = os.path.splitext(h264)[0] + "_pose.csv"
    if not os.path.exists(csv_path):
        rec["status"] = "track_failed"; rec["error"] = (trk.stdout or trk.stderr)[-300:]
        return rec
    rec["pose_csv"] = os.path.basename(csv_path)
    rec["pose_stats"] = stats(csv_path)
    rec["status"] = "downloaded_tracked"
    return rec

def fill_meta(rec, share):
    info, err = yt_info(share)
    if info is not None:
        vid = info.get("id")
        rec.update({"canonical": f"https://www.facebook.com/reel/{vid}" if vid else share,
                    "owner": info.get("uploader"), "caption": info.get("description"),
                    "duration_meta": info.get("duration")})
    return rec

def fill_probe(rec, orig):
    pr = probe(orig); fmt = pr.get("format", {}); streams = pr.get("streams", [])
    vstream = next((s for s in streams if s.get("codec_name") and s.get("width")), streams[0] if streams else {})
    rec.update({"duration_s": float(fmt.get("duration")) if fmt.get("duration") else rec.get("duration_meta"),
                "width": vstream.get("width"), "height": vstream.get("height"),
                "r_frame_rate": vstream.get("r_frame_rate"), "codec": vstream.get("codec_name")})
    return rec

def process_one(num, share, slug):
    rec = {"video": num, "share": share, "slug": slug, "status": "pending"}
    print(f"\n=== VIDEO {num} {share} ===", flush=True)
    csv_path = os.path.join(BASE, f"{slug}-h264_pose.csv")
    if os.path.exists(csv_path) and os.path.getsize(csv_path) > 200:
        rec = fill_meta(rec, share)
        rec.update({"pose_csv": os.path.basename(csv_path), "pose_stats": stats(csv_path),
                    "status": "downloaded_tracked", "h264_file": f"{slug}-h264.mp4"})
        for cand in [f"{slug}.mp4", f"{slug}.webm", f"{slug}.mkv"]:
            if os.path.exists(os.path.join(BASE, cand)):
                rec["file"] = cand; rec["size_bytes"] = os.path.getsize(os.path.join(BASE, cand)); break
        print(f"  REUSED CSV {num}: {rec['pose_stats']}", flush=True)
        return rec
    h264_existing = os.path.join(BASE, f"{slug}-h264.mp4")
    orig_existing = None
    for cand in [f"{slug}.mp4", f"{slug}.webm", f"{slug}.mkv"]:
        if os.path.exists(os.path.join(BASE, cand)):
            orig_existing = os.path.join(BASE, cand); break
    if orig_existing and os.path.exists(h264_existing) and h264_ok(h264_existing):
        print(f"  reusing existing {orig_existing} + {h264_existing}, track only", flush=True)
        rec = fill_meta(rec, share)
        rec.update({"file": os.path.basename(orig_existing), "size_bytes": os.path.getsize(orig_existing),
                    "h264_file": os.path.basename(h264_existing)})
        rec = fill_probe(rec, orig_existing)
        rec = track_and_finish(rec, h264_existing)
        print(f"  DONE {num}: {rec['status']} {rec.get('pose_stats')}", flush=True)
        return rec
    info, err = yt_info(share)
    if info is None:
        print(f"  info failed: {err[:200]}", flush=True)
        rec["status"] = "download_failed"; rec["error"] = err[-400:]
        return rec
    vid = info.get("id")
    rec.update({"canonical": f"https://www.facebook.com/reel/{vid}" if vid else share,
                "owner": info.get("uploader"), "caption": info.get("description"),
                "duration_meta": info.get("duration")})
    print(f"  canonical={rec['canonical']} owner={rec['owner']} dur={rec['duration_meta']}", flush=True)
    outpat = os.path.join(BASE, f"{slug}.%(ext)s")
    dl = run(["python3", "-m", "yt_dlp", "--no-warnings", "-o", outpat, rec["canonical"]], env=YT_ENV, timeout=3600)
    files = [f for f in os.listdir(BASE) if f.startswith(slug + ".") and not f.endswith("_pose.csv") and "-h264" not in f]
    if dl.returncode != 0 or not files:
        rec["status"] = "download_failed"; rec["error"] = (dl.stderr or dl.stdout)[-400:]
        print(f"  DOWNLOAD FAILED: {rec['error'][:200]}", flush=True)
        return rec
    orig = os.path.join(BASE, sorted(files)[0])
    rec["file"] = os.path.basename(orig); rec["size_bytes"] = os.path.getsize(orig)
    rec = fill_probe(rec, orig)
    print(f"  downloaded {rec['file']} {rec['size_bytes']}B {rec['width']}x{rec['height']} codec={rec['codec']}", flush=True)
    h264 = os.path.join(BASE, f"{slug}-h264.mp4")
    if rec["codec"] != "h264":
        tr = run(["ffmpeg", "-y", "-v", "error", "-i", orig, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", h264], timeout=3600)
        if tr.returncode != 0:
            rec["status"] = "transcode_failed"; rec["error"] = (tr.stderr or "")[-300:]
            return rec
    else:
        h264 = orig
    rec["h264_file"] = os.path.basename(h264)
    rec = track_and_finish(rec, h264)
    print(f"  DONE {num}: {rec['status']} {rec.get('pose_stats')}", flush=True)
    return rec

def main():
    results = []
    if os.path.exists(OUTFILE):
        try: results = json.load(open(OUTFILE))
        except Exception: results = []
    # drop any bogus driver-exception duplicates from the broken v2 edit (none should exist yet, but be safe)
    done = {r["video"] for r in results}
    for num, share, slug in LINKS:
        if num in done:
            print(f"skip already recorded {num}", flush=True); continue
        try:
            rec = process_one(num, share, slug)
        except Exception as e:
            traceback.print_exc()
            rec = {"video": num, "share": share, "slug": slug, "status": "failed",
                   "error": f"driver exception (not a download verdict): {e}"[:400]}
            print(f"  DRIVER EXCEPTION on {num}, recorded, continuing", flush=True)
        results.append(rec); done.add(num)
        json.dump(results, open(OUTFILE, "w"), indent=1)
    json.dump(results, open(OUTFILE, "w"), indent=1)
    print("\nSUMMARY:", sum(1 for r in results if r["status"] == "downloaded_tracked"), "tracked /", len(results))
    for r in results:
        print(r["video"], r["status"], r.get("owner"), r.get("duration_s"), r.get("size_bytes"))

if __name__ == "__main__":
    main()
