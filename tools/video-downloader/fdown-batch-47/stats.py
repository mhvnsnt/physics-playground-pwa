#!/usr/bin/env python3
"""Compute honest summary stats from a video folder's CSVs. Pure stdlib. Usage: stats.py N"""
import csv, sys, os, json, statistics

VM = "/home/hatch/workspace/video-mocap"

def load(path):
    if not os.path.exists(path):
        return []
    with open(path, newline="") as f:
        return list(csv.DictReader(f))

def fnum(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None

def med(vals):
    vals = [v for v in vals if v is not None]
    return round(statistics.median(vals), 4) if vals else None

def detrend_sd(vals):
    # vals: list of float/None in frame order; use detected-only sequence, 15-frame rolling median detrend
    s = [v for v in vals if v is not None]
    if len(s) < 30:
        return None
    res = []
    for i, v in enumerate(s):
        lo = max(0, i - 7); hi = min(len(s), i + 8)
        res.append(v - statistics.median(s[lo:hi]))
    return round(statistics.pstdev(res), 4)

def main():
    num = int(sys.argv[1])
    folder = os.path.join(VM, f"video{num:03d}")
    pose = load(os.path.join(folder, f"v{num}_pose.csv"))
    face = load(os.path.join(folder, f"v{num}_face_mesh.csv"))
    blend = load(os.path.join(folder, f"v{num}_face_blendshapes.csv"))
    eyes = load(os.path.join(folder, f"v{num}_eyes_lips.csv"))
    hands = load(os.path.join(folder, f"v{num}_hands.csv"))
    params = load(os.path.join(folder, f"v{num}_body_params.csv"))
    frames = len(pose)
    pose_det = [r for r in pose if r.get("detected") == "1"]
    upright = [r for r in pose_det
               if fnum(r.get("sh_cy")) is not None and fnum(r.get("hip_cy")) is not None
               and fnum(r["sh_cy"]) < fnum(r["hip_cy"])]
    out = {
        "frames": frames,
        "pose_det": len(pose_det),
        "face_det": sum(1 for r in face if r.get("detected") == "1"),
        "blend_det": sum(1 for r in blend if r.get("detected") == "1"),
        "eyes_det": sum(1 for r in eyes if r.get("detected") == "1"),
        "hand_frames": sum(1 for r in hands if r.get("detected") == "1"),
        "body_rows": len(params),
        "seg_frames": sum(1 for r in params if r.get("seg_detected") == "1"),
        "upright_frames": len(upright),
        "pose_median_all": {
            "shoulder_width": med([fnum(r.get("shoulder_width")) for r in pose_det]),
            "hip_width": med([fnum(r.get("hip_width")) for r in pose_det]),
            "hip_cx": med([fnum(r.get("hip_cx")) for r in pose_det]),
            "hip_cy": med([fnum(r.get("hip_cy")) for r in pose_det]),
            "hip_cx_range": [min([fnum(r["hip_cx"]) for r in pose_det if fnum(r.get("hip_cx")) is not None], default=None),
                             max([fnum(r["hip_cx"]) for r in pose_det if fnum(r.get("hip_cx")) is not None], default=None)],
            "hip_cy_range": [min([fnum(r["hip_cy"]) for r in pose_det if fnum(r.get("hip_cy")) is not None], default=None),
                             max([fnum(r["hip_cy"]) for r in pose_det if fnum(r.get("hip_cy")) is not None], default=None)],
        },
        "pose_median_upright": {
            "shoulder_width": med([fnum(r.get("shoulder_width")) for r in upright]),
            "hip_width": med([fnum(r.get("hip_width")) for r in upright]),
            "hip_cx": med([fnum(r.get("hip_cx")) for r in upright]),
            "hip_cy": med([fnum(r.get("hip_cy")) for r in upright]),
        },
        "silhouette_px_median": {
            k: med([fnum(r.get(f"{k}_width_mask_px")) for r in params])
            for k in ["shoulder", "hip", "waist", "chest", "thigh", "calf"]
        },
        "jiggle_proxies": {
            "hip_width_sd": detrend_sd([fnum(r.get("hip_width")) for r in pose]),
            "shoulder_width_sd": detrend_sd([fnum(r.get("shoulder_width")) for r in pose]),
            "hip_cy_sd": detrend_sd([fnum(r.get("hip_cy")) for r in pose]),
        },
        "knee_vis": {
            "l_knee_ge05": sum(1 for r in pose_det if (fnum(r.get("l_knee_v")) or 0) >= 0.5),
            "r_knee_ge05": sum(1 for r in pose_det if (fnum(r.get("r_knee_v")) or 0) >= 0.5),
        },
        "thigh_gap_rows": sum(1 for r in params if r.get("thigh_gap_px") not in (None, "")),
        "thigh_gap_nonzero": sum(1 for r in params if (fnum(r.get("thigh_gap_px")) or 0) > 0),
        "thigh_gap_median_nonzero": med([fnum(r.get("thigh_gap_px")) for r in params if (fnum(r.get("thigh_gap_px")) or 0) > 0]),
    }
    print(json.dumps(out, indent=2))

if __name__ == "__main__":
    main()
