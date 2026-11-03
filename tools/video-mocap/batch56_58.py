#!/usr/bin/env python3
"""Finish videos 56-58 only, appending to batch35_58_results.json (do NOT overwrite 35-55).
Reuses batch_generic.py logic; reuses existing v56.mp4/v56-h264.mp4 if present."""
import json, os, subprocess, sys, csv, statistics
BASE = os.path.dirname(os.path.abspath(__file__))
YT_ENV = dict(os.environ, PYTHONPATH="/home/hatch/.local/lib/python3.12/site-packages")
LINKS = [(56, "https://www.facebook.com/share/r/1FWFNMCyqg/"),
         (57, "https://www.facebook.com/share/r/1A7RyNaJjK/"),
         (58, "https://www.facebook.com/share/r/1MsVXvsk9i/")]
OUTFILE = os.path.join(BASE, "batch35_58_results.json")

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

results = json.load(open(OUTFILE))
for num, share in LINKS:
    slug = f"v{num}"
    rec = {"video": num, "share": share, "slug": slug, "status": "pending"}
    print(f"\n=== VIDEO {num} {share} ===", flush=True)
    info, err = yt_info(share)
    if info is None:
        print(f"  info failed: {err[:200]}", flush=True)
        rec["status"] = "download_failed"; rec["error"] = err[-400:]
        results.append(rec); json.dump(results, open(OUTFILE, "w"), indent=1); continue
    vid = info.get("id")
    canon = f"https://www.facebook.com/reel/{vid}" if vid else share
    rec.update({"canonical": canon, "owner": info.get("uploader"),
                "caption": info.get("description"), "duration_meta": info.get("duration")})
    print(f"  canonical={canon} owner={rec['owner']} dur={rec['duration_meta']}", flush=True)
    orig = None
    for f in sorted(os.listdir(BASE)):
        if f.startswith(slug + ".") and not f.endswith("_pose.csv") and "-h264" not in f and f.endswith((".mp4", ".webm", ".mkv")):
            orig = os.path.join(BASE, f); break
    if orig is None:
        outpat = os.path.join(BASE, f"{slug}.%(ext)s")
        dl = run(["python3", "-m", "yt_dlp", "--no-warnings", "-o", outpat, canon], env=YT_ENV, timeout=600)
        files = [f for f in os.listdir(BASE) if f.startswith(slug + ".") and not f.endswith("_pose.csv") and "-h264" not in f]
        if dl.returncode != 0 or not files:
            rec["status"] = "download_failed"; rec["error"] = (dl.stderr or dl.stdout)[-400:]
            print(f"  DOWNLOAD FAILED: {rec['error'][:200]}", flush=True)
            results.append(rec); json.dump(results, open(OUTFILE, "w"), indent=1); continue
        orig = os.path.join(BASE, sorted(files)[0])
    else:
        print(f"  reusing existing {orig}", flush=True)
    rec["file"] = os.path.basename(orig); rec["size_bytes"] = os.path.getsize(orig)
    pr = probe(orig); fmt = pr.get("format", {}); streams = pr.get("streams", [])
    vstream = next((s for s in streams if s.get("codec_name") and s.get("width")), streams[0] if streams else {})
    rec.update({"duration_s": float(fmt.get("duration")) if fmt.get("duration") else rec["duration_meta"],
                "width": vstream.get("width"), "height": vstream.get("height"),
                "r_frame_rate": vstream.get("r_frame_rate"), "codec": vstream.get("codec_name")})
    print(f"  downloaded {rec['file']} {rec['size_bytes']}B {rec['width']}x{rec['height']} codec={rec['codec']}", flush=True)
    h264 = os.path.join(BASE, f"{slug}-h264.mp4")
    if rec["codec"] != "h264":
        if not os.path.exists(h264):
            tr = run(["ffmpeg", "-y", "-v", "error", "-i", orig, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", h264], timeout=600)
            if tr.returncode != 0:
                rec["status"] = "transcode_failed"; rec["error"] = (tr.stderr or "")[-300:]
                results.append(rec); json.dump(results, open(OUTFILE, "w"), indent=1); continue
    else:
        h264 = orig
    rec["h264_file"] = os.path.basename(h264)
    trk = run([os.path.join(BASE, "venv", "bin", "python"), os.path.join(BASE, "track.py"), h264], timeout=900)
    print("  track:", (trk.stdout or trk.stderr)[-300:], flush=True)
    csv_path = os.path.splitext(h264)[0] + "_pose.csv"
    if not os.path.exists(csv_path):
        rec["status"] = "track_failed"; rec["error"] = (trk.stdout or trk.stderr)[-300:]
        results.append(rec); json.dump(results, open(OUTFILE, "w"), indent=1); continue
    rec["pose_csv"] = os.path.basename(csv_path); rec["pose_stats"] = stats(csv_path)
    rec["status"] = "downloaded_tracked"; results.append(rec)
    json.dump(results, open(OUTFILE, "w"), indent=1)
    print(f"  DONE {num}: {rec['pose_stats']}", flush=True)
json.dump(results, open(OUTFILE, "w"), indent=1)
print("\nSUMMARY 56-58:", sum(1 for r in results if r["video"] >= 56 and r["status"] == "downloaded_tracked"), "tracked / 3")
