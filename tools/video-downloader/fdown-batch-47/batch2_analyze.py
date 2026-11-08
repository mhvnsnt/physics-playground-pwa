#!/usr/bin/env python3
"""Per-video stats from tracker CSVs. Normalised/pixel units only, never cm."""
import csv, json, os, sys, statistics

def load(p):
    with open(p, newline="") as f: return list(csv.DictReader(f))
def fnum(r, k):
    try:
        v = r.get(k, "")
        return float(v) if v not in ("", None) else None
    except (ValueError, TypeError): return None
def med(vals):
    vals = [v for v in vals if v is not None]
    return round(statistics.median(vals), 4) if vals else None
def detrend_sd(vals, w=15):
    vals = [v for v in vals if v is not None]
    if len(vals) < w + 5: return None
    res = []
    for i in range(len(vals)):
        lo, hi = max(0, i - w // 2), min(len(vals), i + w // 2 + 1)
        m = statistics.median(vals[lo:hi])
        res.append(vals[i] - m)
    return round(statistics.pstdev(res), 4)

def analyze(d, n):
    pose = load(os.path.join(d, f"v{n}_pose.csv"))
    face = load(os.path.join(d, f"v{n}_face_mesh.csv"))
    blend = load(os.path.join(d, f"v{n}_face_blendshapes.csv"))
    eyes = load(os.path.join(d, f"v{n}_eyes_lips.csv"))
    hands = load(os.path.join(d, f"v{n}_hands.csv"))
    params = load(os.path.join(d, f"v{n}_body_params.csv"))
    total = len(pose)
    pose_det = sum(1 for r in pose if r.get("detected") == "1")
    face_det = sum(1 for r in face if r.get("detected") == "1")
    blend_det = sum(1 for r in blend if r.get("detected") == "1")
    eyes_det = sum(1 for r in eyes if r.get("detected") == "1")
    hand_frames = sum(1 for r in hands if r.get("detected") == "1")
    both_hands = sum(1 for r in hands if r.get("n_hands") == "2")
    seg = sum(1 for r in params if r.get("seg_detected") == "1")
    up = [r for r in pose if r.get("detected") == "1" and (lambda v: v is not None and abs(v) >= 0.15)(fnum(r, "sh_hip_dy"))]
    def sil_med(col):
        return med([fnum(r, col) for r in params])
    lk = sum(1 for r in pose if (fnum(r, "l_knee_v") or 0) >= 0.5)
    rk = sum(1 for r in pose if (fnum(r, "r_knee_v") or 0) >= 0.5)
    gap_rows = [fnum(r, "thigh_gap_px") for r in params]
    gap_present = [g for g in gap_rows if g is not None]
    pose_det_rows = [r for r in pose if r.get("detected") == "1"]
    stats = {
        "frames": total,
        "pose_det": pose_det, "face_det": face_det, "blend_det": blend_det,
        "eyes_det": eyes_det, "hand_frames": hand_frames, "both_hands": both_hands,
        "body_params_rows": len(params), "seg_frames": seg,
        "upright_pass": len(up),
        "pose_norm_median_upright": {
            "shoulder_width": med([fnum(r, "shoulder_width") for r in up]),
            "hip_width": med([fnum(r, "hip_width") for r in up]),
        },
        "hip_median_horiz": {
            "hip_cx": med([fnum(r, "hip_cx") for r in pose_det_rows]),
            "hip_cy": med([fnum(r, "hip_cy") for r in pose_det_rows]),
            "hip_cx_range": [min([fnum(r, "hip_cx") for r in pose if fnum(r, "hip_cx") is not None], default=None),
                             max([fnum(r, "hip_cx") for r in pose if fnum(r, "hip_cx") is not None], default=None)],
            "hip_cy_range": [min([fnum(r, "hip_cy") for r in pose if fnum(r, "hip_cy") is not None], default=None),
                             max([fnum(r, "hip_cy") for r in pose if fnum(r, "hip_cy") is not None], default=None)],
        },
        "silhouette_px_median": {
            "shoulder_px": sil_med("shoulder_width_mask_px"),
            "hip_px": sil_med("hip_width_mask_px"),
            "waist_px": sil_med("waist_width_mask_px"),
            "chest_px": sil_med("chest_width_mask_px"),
            "thigh_px": sil_med("thigh_width_mask_px"),
            "calf_px": sil_med("calf_width_mask_px"),
        },
        "jiggle_proxies_detrend_sd": {
            "hip_width_sd": detrend_sd([fnum(r, "hip_width") for r in pose]),
            "shoulder_width_sd": detrend_sd([fnum(r, "shoulder_width") for r in pose]),
            "hip_cy_sd": detrend_sd([fnum(r, "hip_cy") for r in pose]),
        },
        "knee_vis_ge05": {"l_knee": lk, "r_knee": rk},
        "thigh_gap_rows": len(gap_present),
        "thigh_gap_px_median": med(gap_present),
    }
    return stats

if __name__ == "__main__":
    n = sys.argv[1]
    d = f"/home/hatch/workspace/video-mocap/video{n}"
    s = analyze(d, n)
    json.dump(s, open(os.path.join(d, "stats.json"), "w"), indent=2)
    print(json.dumps(s, indent=2))
