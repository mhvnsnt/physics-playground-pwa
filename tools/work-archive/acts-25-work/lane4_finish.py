#!/usr/bin/env python3
"""Lane 4 finish: stats + blendshape peaks + jiggle/volume proxies from tracked CSVs.
Usage: lane4_finish.py <video_number>
Writes <video>_jiggle_volume.json and prints a stats summary (JSON) to stdout.
Aperture proxy is a SEPARATE hand-labelled CSV (from viewed frames), never computed here.
"""
import csv, json, math, os, sys
import numpy as np
BASE = os.path.expanduser("~/workspace/video-mocap")

def load(folder, name):
    p = os.path.join(folder, name)
    if not os.path.exists(p): return []
    with open(p) as f: return list(csv.DictReader(f))

def col(rows, key):
    out = []
    for r in rows:
        v = r.get(key)
        if v not in (None, ""):
            try: out.append(float(v))
            except Exception: pass
    return out

def fft_amp_freq(vals, fps):
    """Detrended dominant oscillation: amp (std of detrended, normalised units) + peak freq Hz."""
    if len(vals) < 30: return None
    x = np.asarray(vals, dtype=float)
    x = x - np.polyval(np.polyfit(np.arange(len(x)), x, 1), np.arange(len(x)))
    if np.std(x) == 0: return {"n": len(vals), "amp_norm": 0.0, "freq_hz": None}
    spec = np.abs(np.fft.rfft(x * np.hanning(len(x))))
    freqs = np.fft.rfftfreq(len(x), d=1.0 / fps)
    spec[0] = 0
    k = int(np.argmax(spec))
    return {"n": len(vals), "amp_norm": round(float(np.std(x)), 4),
            "freq_hz": round(float(freqs[k]), 4) if freqs[k] > 0 else None}

def main():
    n = sys.argv[1]
    folder = os.path.join(BASE, f"video{n}")
    pose = load(folder, f"v{n}_pose.csv")
    face = load(folder, f"v{n}_face_mesh.csv")
    blend = load(folder, f"v{n}_face_blendshapes.csv")
    eyes = load(folder, f"v{n}_eyes_lips.csv")
    hands = load(folder, f"v{n}_hands.csv")
    body = load(folder, f"v{n}_body_params.csv")
    frames = len(pose)
    fps = 30.0
    if pose:
        try: fps = round(1.0 / (float(pose[1]["t"]) - float(pose[0]["t"])), 1) if len(pose) > 1 else 30.0
        except Exception: fps = 30.0
    def det(rows): return sum(1 for r in rows if str(r.get("detected")) == "1")
    hand_frames = sum(1 for r in hands if str(r.get("detected")) == "1")
    two = sum(1 for r in hands if str(r.get("n_hands")) == "2")
    one = sum(1 for r in hands if str(r.get("n_hands")) == "1")
    peaks = {}
    keys = ["mouthPucker", "mouthFunnel", "jawOpen", "browInnerUp", "browDownLeft", "browDownRight",
            "eyeBlinkLeft", "eyeBlinkRight", "eyeLookUpLeft", "eyeLookUpRight", "mouthSmileLeft",
            "mouthSmileRight", "mouthFrownLeft", "mouthFrownRight", "cheekPuff", "noseSneerLeft", "noseSneerRight"]
    for k in keys:
        vals = col(blend, k)
        if vals:
            mx = max(vals)
            peaks[k] = {"max": round(mx, 4), "frame": int(pose[vals.index(mx)]["frame"]) if vals.index(mx) < len(pose) else None,
                        "median": round(float(sorted(vals)[len(vals)//2]), 4)}
    # blink count from eyeBlinkLeft crossings >0.5
    bl = col(blend, "eyeBlinkLeft")
    blinks = sum(1 for a, b in zip(bl, bl[1:]) if a < 0.5 <= b) if bl else 0
    jig = {}
    for key, label in [("hip_cy", "hips_vertical"), ("hip_cx", "hips_horizontal")]:
        vals = col(pose, key)
        r = fft_amp_freq(vals, fps)
        if r: jig[label] = r
    for key, label in [("hip_width_mask_norm", "hip_width"), ("waist_width_mask_norm", "waist_width"),
                       ("chest_width_mask_norm", "chest_width"), ("shoulder_width_mask_norm", "shoulder_width")]:
        vals = col(body, key)
        r = fft_amp_freq(vals, fps)
        if r: jig[label] = r
    vols = col(body, "hip_width_mask_norm")
    # volume proxy: product of mask widths where present (relative index only)
    vol_vals = []
    for r in body:
        try:
            h = float(r["hip_width_mask_norm"]); w = float(r["waist_width_mask_norm"])
            vol_vals.append(h * w)
        except Exception: pass
    out = {
        "video": n, "fps": fps, "frames": frames,
        "pose": f"{det(pose)}/{frames}", "face_mesh": f"{det(face)}/{frames}",
        "face_blendshapes": f"{det(blend)}/{frames}", "eyes_lips": f"{det(eyes)}/{frames}",
        "hands": f"{hand_frames}/{frames} (1 hand: {one}, 2 hands: {two})",
        "body_params": f"{len(body)} rows",
        "peaks": peaks, "blinks_eyeBlinkLeft_crossings": blinks,
        "jiggle_proxies": jig,
        "volume_proxy": {"mean": round(float(np.mean(vol_vals)), 5), "std": round(float(np.std(vol_vals)), 5),
                         "n_frames": len(vol_vals),
                         "note": "RELATIVE index from 2D mask widths only; NOT litres/cm/kg."} if vol_vals else None,
        "mass_proxy": {"note": "volume_proxy x assumed density = relative index ONLY; never reported as kg.",
                       "density_assumption": "uniform density assumed; no true mass measured from 2D video."},
    }
    with open(os.path.join(folder, f"v{n}_jiggle_volume.json"), "w") as f:
        json.dump({"video": n, "fps": fps, "jiggle_proxies": jig, "volume_proxy": out["volume_proxy"],
                   "mass_proxy": out["mass_proxy"]}, f, indent=2)
    print(json.dumps(out, indent=2))

if __name__ == "__main__":
    main()
