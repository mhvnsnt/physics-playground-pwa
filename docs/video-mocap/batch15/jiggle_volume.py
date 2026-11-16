#!/usr/bin/env python3
"""Post-process jiggle/volume/mass PROXIES from a video's pose + body_params CSVs.
2D video only: jiggle = detrended oscillation amplitude + dominant frequency per region;
volume = relative proxy index from mask widths (NOT litres, NOT cm); mass = volume proxy x
assumed density, reported as a RELATIVE index only, never kg. Nothing here is a measurement
of tissue displacement, true volume, or true body mass. Run: jiggle_volume.py <video_num>
Writes vNNN_jiggle_volume.csv (per-segment) + prints summary JSON."""
import sys, csv, math, json
import numpy as np
num = sys.argv[1]
base = f"/home/hatch/workspace/video-mocap/video{num}"
def load(name):
    with open(f"{base}/{name}") as f: return list(csv.DictReader(f))
def series(rows, col):
    out = []
    for r in rows:
        try: out.append(float(r[col]))
        except Exception: out.append(np.nan)
    return np.array(out, dtype=float)
def jiggle(x, fps):
    x = x[~np.isnan(x)]
    if len(x) < 30: return {"n": int(len(x)), "amp": None, "freq_hz": None}
    t = np.arange(len(x)) / fps
    # detrend: subtract 1-s rolling mean (approx via convolution, edge-padded)
    k = max(5, int(fps))
    pad = np.pad(x, (k//2, k//2), mode="edge")
    trend = np.convolve(pad, np.ones(k)/k, mode="valid")[:len(x)]
    d = x - trend
    amp = float(np.std(d))
    # dominant frequency via FFT on detrended, 0.5-8 Hz band
    spec = np.abs(np.fft.rfft(d - d.mean()))
    freqs = np.fft.rfftfreq(len(d), 1/fps)
    band = (freqs >= 0.5) & (freqs <= 8.0)
    fdom = float(freqs[band][np.argmax(spec[band])]) if band.any() and spec[band].max() > 0 else None
    return {"n": int(len(x)), "amp_norm": round(amp, 4), "freq_hz": fdom}
pose = load(f"v{num}_pose.csv")
params = load(f"v{num}_body_params.csv")
# fps from pose t column
fps = 30.0
try:
    ts = [float(r["t"]) for r in pose if r.get("t")]
    if len(ts) > 10: fps = round(1.0 / float(np.median(np.diff(ts))), 1)
except Exception: pass
regions = {}
import statistics as _st
def _vis_ok(rows, vcol):
    try:
        vs=[float(r[vcol]) for r in rows if r.get(vcol)]
        return bool(vs) and _st.median(vs) >= 0.5
    except Exception: return False
for col, label, vcols in [("hip_cy", "hips_vertical", ["l_hip_v", "r_hip_v"]),
                          ("hip_cx", "hips_horizontal", ["l_hip_v", "r_hip_v"]),
                          ("sh_cy", "shoulders_vertical", ["l_shoulder_v", "r_shoulder_v"])]:
    if pose and col in pose[0]:
        if all(_vis_ok(pose, vc) for vc in vcols): regions[label] = jiggle(series(pose, col), fps)
        else: regions[label] = {"note": "EXTRAPOLATED landmarks only (median visibility < 0.5) — NOT a usable jiggle track."}
for col, label in [("hip_width_mask_norm", "hip_width"), ("waist_width_mask_norm", "waist_width"),
                   ("chest_width_mask_norm", "chest_width")]:
    if params and col in params[0]: regions[label] = jiggle(series(params, col), fps)
# volume proxy per frame: sum of squared widths x torso length (normalised units, relative index)
vol = []
for p, q in zip(params, pose):
    try:
        cw = float(p["chest_width_mask_norm"]); ww = float(p["waist_width_mask_norm"]); hw = float(p["hip_width_mask_norm"])
        tl = abs(float(q["sh_cy"]) - float(q["hip_cy"]))
        vol.append((cw*cw + ww*ww + hw*hw) * tl)
    except Exception: vol.append(np.nan)
vol = np.array(vol, dtype=float)
vol_valid = vol[~np.isnan(vol)]
summary = {"video": num, "fps": fps, "jiggle_proxies": regions,
           "volume_proxy": {"mean": round(float(np.mean(vol_valid)), 5) if len(vol_valid) else None,
                            "std": round(float(np.std(vol_valid)), 5) if len(vol_valid) else None,
                            "n_frames": int(len(vol_valid)),
                            "note": "RELATIVE index from 2D mask widths only; NOT litres/cm/kg."},
           "mass_proxy": {"note": "volume_proxy x assumed density = relative index ONLY; never reported as kg.",
                          "density_assumption": "uniform density assumed; no true mass measured from 2D video."}}
with open(f"{base}/v{num}_jiggle_volume.json", "w") as f: json.dump(summary, f, indent=2)
print(json.dumps(summary, indent=2))
