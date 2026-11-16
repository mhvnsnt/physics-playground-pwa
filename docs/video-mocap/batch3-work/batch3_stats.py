#!/usr/bin/env python3
"""Per-video stats + frame checks for batch 3 (rebuilt post-reboot; outputs in batch3-work).
Usage: batch3_stats.py <num> [<num>...]"""
import os, sys, json, csv, subprocess, statistics

BASE = "/home/hatch/workspace/video-mocap"
WORK = "/home/hatch/workspace/batch3-work"

def read_csv(path):
    if not os.path.exists(path):
        return []
    with open(path, newline="") as f:
        return list(csv.DictReader(f))

def fnum(row, key):
    try:
        v = row.get(key, "")
        return float(v) if v not in ("", None) else None
    except (ValueError, TypeError):
        return None

def median(vals):
    vals = [v for v in vals if v is not None]
    return round(statistics.median(vals), 4) if vals else None

def detrend_sd(vals, win=15):
    vals = [v for v in vals if v is not None]
    if len(vals) < win * 2:
        return None
    res = []
    half = win // 2
    for i in range(len(vals)):
        lo, hi = max(0, i - half), min(len(vals), i + half + 1)
        med = statistics.median(vals[lo:hi])
        res.append(vals[i] - med)
    return round(statistics.pstdev(res), 4)

def stats_for(num):
    n = f"{num:03d}"
    folder = os.path.join(BASE, f"video{n}")
    pose = read_csv(os.path.join(folder, f"v{n}_pose.csv"))
    face = read_csv(os.path.join(folder, f"v{n}_face_mesh.csv"))
    blend = read_csv(os.path.join(folder, f"v{n}_face_blendshapes.csv"))
    eyes = read_csv(os.path.join(folder, f"v{n}_eyes_lips.csv"))
    hands = read_csv(os.path.join(folder, f"v{n}_hands.csv"))
    body = read_csv(os.path.join(folder, f"v{n}_body_params.csv"))
    frames = len(pose)
    def det(rows):
        return sum(1 for r in rows if r.get("detected") == "1")
    out = {
        "frames": frames,
        "pose_det": det(pose),
        "face_det": det(face),
        "blend_det": det(blend),
        "eyes_det": det(eyes),
        "hands_frames": sum(1 for r in hands if r.get("detected") == "1"),
        "body_rows": len(body),
        "seg_det": sum(1 for r in body if r.get("seg_detected") == "1"),
    }
    det_pose = [r for r in pose if r.get("detected") == "1"]
    def rng(key):
        vs = [fnum(r, key) for r in det_pose if fnum(r, key) is not None]
        return [min(vs), max(vs)] if vs else None
    out["pose_medians"] = {
        "shoulder_width_pose_norm_median": median([fnum(r, "shoulder_width") for r in det_pose]),
        "hip_width_pose_norm_median": median([fnum(r, "hip_width") for r in det_pose]),
        "hip_cx_median": median([fnum(r, "hip_cx") for r in det_pose]),
        "hip_cy_median": median([fnum(r, "hip_cy") for r in det_pose]),
        "hip_cx_range": rng("hip_cx"),
        "hip_cy_range": rng("hip_cy"),
    }
    det_body = [r for r in body if r.get("pose_detected") == "1"]
    sil = {}
    for key in ["shoulder", "hip", "waist", "chest", "thigh", "calf"]:
        sil[f"{key}_px"] = median([fnum(r, f"{key}_width_mask_px") for r in det_body])
    out["silhouette_px_median"] = sil
    out["jiggle_proxies"] = {
        "hip_width_sd": detrend_sd([fnum(r, "hip_width") for r in det_pose]),
        "shoulder_width_sd": detrend_sd([fnum(r, "shoulder_width") for r in det_pose]),
        "hip_cy_sd": detrend_sd([fnum(r, "hip_cy") for r in det_pose]),
    }
    out["knee_vis"] = {
        "l_knee_ge05": sum(1 for r in det_pose if (fnum(r, "l_knee_v") or 0) >= 0.5),
        "r_knee_ge05": sum(1 for r in det_pose if (fnum(r, "r_knee_v") or 0) >= 0.5),
    }
    out["upright_frames"] = sum(1 for r in det_pose
                                if (fnum(r, "sh_cy") is not None and fnum(r, "hip_cy") is not None
                                    and fnum(r, "sh_cy") < fnum(r, "hip_cy")))
    gaps = [fnum(r, "thigh_gap_px") for r in body if fnum(r, "thigh_gap_px") is not None]
    out["thigh_gap_px_median_raw"] = round(statistics.median(gaps), 1) if gaps else None
    out["thigh_gap_rows"] = len(gaps)
    return out

def frame_checks(num):
    n = f"{num:03d}"
    folder = os.path.join(BASE, f"video{n}")
    frames_dir = os.path.join(folder, "frames")
    os.makedirs(frames_dir, exist_ok=True)
    video = os.path.join(folder, f"v{n}.mp4")
    probe = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
        "format=duration", "-of", "json", video], text=True))
    dur = float(probe["format"]["duration"])
    for i, frac in enumerate([0.10, 0.30, 0.50, 0.70, 0.90], start=1):
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(dur * frac), "-i", video,
                        "-frames:v", "1", os.path.join(frames_dir, f"check_{i}.jpg")], check=True)
    try:
        from PIL import Image
        thumbs = []
        for i in range(1, 6):
            im = Image.open(os.path.join(frames_dir, f"check_{i}.jpg")).convert("RGB")
            w, h = im.size
            nh = 360
            thumbs.append(im.resize((int(w * nh / h), nh)))
        sheet = Image.new("RGB", (sum(t.width for t in thumbs), 360), "white")
        x = 0
        for t in thumbs:
            sheet.paste(t, (x, 0)); x += t.width
        sheet.save(os.path.join(frames_dir, "contact_sheet.jpg"), quality=85)
        print(f"v{num}: contact sheet {sheet.size}")
    except Exception as e:
        print(f"v{num}: contact sheet failed: {e}")

if __name__ == "__main__":
    for arg in sys.argv[1:]:
        num = int(arg)
        s = stats_for(num)
        with open(os.path.join(WORK, f"batch3_stats_{num:03d}.json"), "w") as f:
            json.dump(s, f, indent=2)
        print(f"v{num}: {json.dumps(s)}", flush=True)
        frame_checks(num)
