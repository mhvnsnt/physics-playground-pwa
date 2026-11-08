#!/usr/bin/env python3
"""Recover videos recorded as track_failed/transcode_failed when the original file
is intact on disk (post-libGLES fix). For each (results_json, video):
- pose CSV exists -> compute stats, mark downloaded_tracked.
- else valid h264 exists -> track it, mark accordingly.
- else original exists -> transcode (ffmpeg, 3600s) then track, mark accordingly.
- else leave unchanged.
Usage: python3 fix_failed.py <results_json> <video> [<video> ...]
Writes the results file in place after each video.
"""
import json, os, subprocess, sys, csv, statistics
BASE = os.path.dirname(os.path.abspath(__file__))
# Restart-proof EGL/GLES: workspace copies survive VM restarts that wipe /usr/lib.
os.environ["LD_LIBRARY_PATH"] = os.path.join(BASE, "lib") + ":" + os.environ.get("LD_LIBRARY_PATH", "")

def run(cmd, timeout=3600):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)

def probe(path):
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-show_entries", "stream=codec_name,width,height,r_frame_rate", "-of", "json", path], timeout=120)
    try: return json.loads(r.stdout)
    except Exception: return {}

def h264_ok(path):
    try: return float(probe(path).get("format", {}).get("duration", 0)) > 0
    except Exception: return False

def stats(csv_path):
    rows = []
    with open(csv_path) as f:
        for row in csv.DictReader(f):
            if row.get("detected") != "1": continue
            try: hx, hy = float(row["hip_cx"]), float(row["hip_cy"])
            except Exception: continue
            if 0 <= hx <= 1 and 0 <= hy <= 1: rows.append(row)
    def col(k):
        v = []
        for r in rows:
            try: v.append(float(r[k]))
            except Exception: pass
        return v
    def rng_sd(k):
        v = col(k)
        if not v: return None
        return {"min": round(min(v), 4), "max": round(max(v), 4),
                "sd": round(statistics.pstdev(v), 4) if len(v) > 1 else 0.0}
    total = sum(1 for _ in csv.DictReader(open(csv_path)))
    return {"sampled_total": total, "detected_filtered": len(rows),
            "detected_pct_filtered": round(100 * len(rows) / max(total, 1), 1),
            "hip_cx": rng_sd("hip_cx"), "hip_cy": rng_sd("hip_cy"),
            "sh_hip_dy": rng_sd("sh_hip_dy"), "torso_lean_deg": rng_sd("torso_lean_deg"),
            "hip_width": rng_sd("hip_width")}

def main():
    results_path = sys.argv[1]
    wanted = {int(x) for x in sys.argv[2:]}
    data = json.load(open(results_path))
    for rec in data:
        if rec["video"] not in wanted:
            continue
        slug = rec.get("slug") or f"v{rec['video']}"
        print(f"\n=== FIX {rec['video']} ({slug}) was {rec['status']} ===", flush=True)
        csv_path = os.path.join(BASE, f"{slug}-h264_pose.csv")
        h264 = os.path.join(BASE, f"{slug}-h264.mp4")
        if os.path.exists(csv_path) and os.path.getsize(csv_path) > 200:
            rec.update({"pose_csv": os.path.basename(csv_path), "pose_stats": stats(csv_path),
                        "status": "downloaded_tracked", "h264_file": f"{slug}-h264.mp4",
                        "error": None, "fix": "recovered from existing pose CSV after libGLES fix"})
            print(f"  recovered from CSV: {rec['pose_stats']}", flush=True)
        elif os.path.exists(h264) and h264_ok(h264):
            print("  tracking existing valid h264", flush=True)
            trk = run([os.path.join(BASE, "venv", "bin", "python"), os.path.join(BASE, "track.py"), h264], timeout=3600)
            if os.path.exists(csv_path):
                rec.update({"pose_csv": os.path.basename(csv_path), "pose_stats": stats(csv_path),
                            "status": "downloaded_tracked", "h264_file": f"{slug}-h264.mp4",
                            "error": None, "fix": "re-tracked valid h264 after libGLES fix"})
                print(f"  tracked: {rec['pose_stats']}", flush=True)
            else:
                rec["error"] = (trk.stdout or trk.stderr)[-300:]
                print(f"  still track_failed: {rec['error'][-200:]}", flush=True)
        else:
            orig = None
            for cand in [f"{slug}.mp4", f"{slug}.webm", f"{slug}.mkv"]:
                if os.path.exists(os.path.join(BASE, cand)): orig = os.path.join(BASE, cand); break
            if not orig:
                print("  no original on disk, leaving as-is", flush=True)
            else:
                print(f"  re-transcoding {orig}", flush=True)
                tr = run(["ffmpeg", "-y", "-v", "error", "-i", orig, "-c:v", "libx264",
                          "-pix_fmt", "yuv420p", "-c:a", "aac", h264], timeout=3600)
                if tr.returncode != 0 or not h264_ok(h264):
                    rec["error"] = (tr.stderr or "")[-300:]
                    print(f"  still transcode_failed", flush=True)
                else:
                    rec["h264_file"] = f"{slug}-h264.mp4"
                    trk = run([os.path.join(BASE, "venv", "bin", "python"), os.path.join(BASE, "track.py"), h264], timeout=3600)
                    if os.path.exists(csv_path):
                        rec.update({"pose_csv": os.path.basename(csv_path), "pose_stats": stats(csv_path),
                                    "status": "downloaded_tracked",
                                    "error": None, "fix": "re-transcoded + re-tracked after libGLES fix"})
                        print(f"  tracked: {rec['pose_stats']}", flush=True)
                    else:
                        rec["error"] = (trk.stdout or trk.stderr)[-300:]
                        print(f"  transcode ok but track failed", flush=True)
        json.dump(data, open(results_path, "w"), indent=1)
    print("\nFIX DONE")

if __name__ == "__main__":
    main()
