#!/usr/bin/env python3
"""Lane 2 / video400 peak analysis. Reads tracker CSVs, prints measured
maxima + frame numbers only. No values invented where a track is absent.
Usage: python3 analyze400.py  (run in video400/)
Outputs a JSON summary to v400_peaks.json.
"""
import csv, json, math, os

BASE = os.path.dirname(os.path.abspath(__file__))

def read(name):
    p = os.path.join(BASE, name)
    if not os.path.exists(p):
        return []
    with open(p) as f:
        return list(csv.DictReader(f))

def fnum(rows, key):
    """(max value, frame) for numeric key over rows where present."""
    best = (None, None)
    for r in rows:
        try:
            v = float(r[key])
        except Exception:
            continue
        if best[0] is None or v > best[0]:
            best = (v, int(r["frame"]))
    return best

def series(rows, key):
    out = []
    for r in rows:
        try:
            out.append((int(r["frame"]), float(r[key])))
        except Exception:
            continue
    return out

def peak_intervals(s, thresh_ratio=0.5):
    """Rough rhythm: frames where series crosses above (min+ratio*(max-min))
    on a rising edge; returns median interval in seconds at 30 fps, or None."""
    if len(s) < 60:
        return None
    vals = [v for _, v in s]
    lo, hi = min(vals), max(vals)
    if hi - lo < 1e-6:
        return None
    thr = lo + thresh_ratio * (hi - lo)
    ups = [f for (f, v), (_, pv) in zip(s[1:], s) if pv <= thr < v]
    if len(ups) < 3:
        return None
    iv = [(b - a) / 30.0 for a, b in zip(ups, ups[1:])]
    iv.sort()
    return {"n_rises": len(ups), "median_period_s": round(iv[len(iv) // 2], 2),
            "periods_s": [round(x, 2) for x in iv]}

def main():
    pose = read("v400_pose.csv")
    face = read("v400_face_mesh.csv")
    blend = read("v400_face_blendshapes.csv")
    eyes = read("v400_eyes_lips.csv")
    hands = read("v400_hands.csv")
    params = read("v400_body_params.csv")
    n = len(pose)
    out = {"frames": n, "fps": 30.0}
    out["pose_det"] = sum(1 for r in pose if r.get("detected") == "1")
    out["face_det"] = sum(1 for r in face if r.get("detected") == "1")
    out["blend_det"] = sum(1 for r in blend if r.get("detected") == "1")
    out["eyes_det"] = sum(1 for r in eyes if r.get("detected") == "1")
    out["hand_frames"] = sum(1 for r in hands if r.get("detected") == "1")
    out["hand_two"] = sum(1 for r in hands if r.get("n_hands") == "2")
    out["hand_one"] = sum(1 for r in hands if r.get("n_hands") == "1")
    out["body_rows"] = len(params)
    peaks = {}
    for key in ["jawOpen", "mouthPucker", "eyeBlinkLeft", "eyeBlinkRight",
                "mouthSmileLeft", "mouthSmileRight", "cheekPuff",
                "browInnerUp", "mouthFrownLeft", "mouthFrownRight"]:
        v, fr = fnum(blend, key)
        peaks[key] = {"max": v, "frame": fr}
    for key in ["jaw_open", "mouth_open_ratio", "lip_pucker_ratio",
                "eye_open_l", "eye_open_r"]:
        v, fr = fnum(eyes, key)
        peaks[key] = {"max": v, "frame": fr}
    out["peaks"] = peaks
    # rhythm proxies: jaw open (blend) and head-bob (pose nose_y)
    jaw = series(blend, "jawOpen")
    out["jawOpen_rhythm"] = peak_intervals(jaw)
    nose = series(pose, "nose_y")
    out["head_bob_rhythm_nose_y"] = peak_intervals(nose)
    # head tilt: torso lean from pose
    lean = series(pose, "torso_lean_deg")
    if lean:
        vals = [v for _, v in lean]
        out["torso_lean_deg"] = {"min": round(min(vals), 1), "max": round(max(vals), 1),
                                 "median": round(sorted(vals)[len(vals) // 2], 1)}
    # blink count from blendshape rising edges > 0.5
    bl = series(blend, "eyeBlinkLeft")
    out["blink_left_rises_over_0.5"] = sum(1 for (_, v), (_, pv) in zip(bl[1:], bl) if pv <= 0.5 < v) if bl else 0
    br = series(blend, "eyeBlinkRight")
    out["blink_right_rises_over_0.5"] = sum(1 for (_, v), (_, pv) in zip(br[1:], br) if pv <= 0.5 < v) if br else 0
    # jiggle proxies from body params (mask widths, normalised units only)
    for key in ["hip_width_mask_norm", "waist_width_mask_norm",
                "shoulder_width_mask_norm", "chest_width_mask_norm"]:
        s = series(params, key)
        if s:
            vals = sorted(v for _, v in s)
            m = len(vals)
            out[key] = {"n": m, "median": round(vals[m // 2], 4),
                        "iqr": round(vals[3 * m // 4] - vals[m // 4], 4)}
    with open(os.path.join(BASE, "v400_peaks.json"), "w") as f:
        json.dump(out, f, indent=2)
    print(json.dumps(out, indent=2))

if __name__ == "__main__":
    main()
