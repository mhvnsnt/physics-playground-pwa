#!/usr/bin/env python3
"""Jiggle / volume-proxy / mass-estimate from an existing body_params CSV.

Honest labels are the point of this script:
- JIGGLE = detrended landmark/silhouette oscillation (amplitude + dominant
  frequency). It is a PROXY, not measured tissue displacement. Whole-body
  sway is removed first by subtracting a moving average, so the residual is
  an UPPER BOUND on tissue signal, not a proven tissue measurement.
- VOLUME PROXY = mean of squared mask widths (chest/waist/hip). It is
  proportional to cross-section area ONLY if framing and pose are fixed.
  In a moving clip it swings with viewpoint/pose (video152 sway segment:
  IQR/median 11.6%), so it must NEVER be read as a true volume change.
- MASS = volume_proxy_scaled * density, and it REQUIRES an absolute scale
  (a known height or calibration object in frame). Without one this script
  reports relative change only and refuses to print a kilogram figure.
  Density default 1000 kg/m^3 (water-like human body) is stated, not hidden.

Usage:
  python3 jiggle_volume_mass.py <body_params.csv> [--lo F --hi F] [--fps FPS]
Output: JSON with the three sections, each carrying its proxy label.
"""
import argparse
import csv
import json
import sys

import numpy as np


def _series(rows, name, lo, hi):
    vals = []
    for r in rows:
        try:
            f = int(r["frame"])
        except (KeyError, ValueError):
            continue
        if lo <= f <= hi:
            try:
                vals.append(float(r[name]))
            except (KeyError, ValueError):
                vals.append(np.nan)
    return np.array(vals, dtype=float)


def jiggle(x, fps, window=15):
    """Detrended oscillation: amplitude (std, peak-to-peak) + dominant freq.

    Mask glitches (e.g. a frame where the segmentation mask doubles in
    width) are rejected by a robust median/MAD rule and COUNTED, never
    silently smoothed away: they are tracker artefacts, not jiggle.
    """
    x = x[~np.isnan(x)]
    med = np.median(x)
    mad = np.median(np.abs(x - med)) or 1e-9
    keep = np.abs(x - med) <= 5 * 1.4826 * mad
    n_excluded = int(np.sum(~keep))
    x = x[keep]
    if len(x) < window * 2:
        return {"error": "too few frames", "n": int(len(x))}
    x = x - np.nanmean(x)
    k = window
    pad = np.pad(x, (k // 2, k // 2), mode="edge")
    ma = np.convolve(pad, np.ones(k) / k, mode="valid")[: len(x)]
    d = x - ma
    spec = np.abs(np.fft.rfft(d - np.mean(d)))
    freqs = np.fft.rfftfreq(len(d), d=1.0 / fps)
    dom = float(freqs[1 + int(np.argmax(spec[1:]))]) if len(spec) > 2 else 0.0
    return {
        "label": "PROXY - detrended oscillation, NOT tissue displacement",
        "n_frames": int(len(d)),
        "n_outliers_excluded_mad5": n_excluded,
        "detrended_std": round(float(np.std(d)), 6),
        "detrended_peak_to_peak": round(float(np.ptp(d)), 6),
        "dominant_freq_hz": round(dom, 3),
    }


def volume_proxy(rows, lo, hi):
    """Mean of squared widths. Relative only; see module docstring."""
    parts = {}
    for name in ("chest_width_mask_px", "waist_width_mask_px", "hip_width_mask_px"):
        parts[name] = _series(rows, name, lo, hi)
    stacked = np.stack([v for v in parts.values() if len(v)])
    vol = np.nanmean(stacked ** 2, axis=0)
    med = float(np.nanmedian(vol))
    q1, q3 = float(np.nanpercentile(vol, 25)), float(np.nanpercentile(vol, 75))
    return {
        "label": "PROXY - mean squared mask width, proportional to cross-section "
        "area ONLY at fixed framing/pose; swings with viewpoint, NEVER a "
        "true volume measurement",
        "unit": "px^2 (relative index, not m^3)",
        "median": round(med, 1),
        "iqr": [round(q1, 1), round(q3, 1)],
        "iqr_over_median_pct": round((q3 - q1) / med * 100, 2) if med else None,
        "min": round(float(np.nanmin(vol)), 1),
        "max": round(float(np.nanmax(vol)), 1),
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("csv_path")
    ap.add_argument("--lo", type=int, default=0)
    ap.add_argument("--hi", type=int, default=10 ** 9)
    ap.add_argument("--fps", type=float, default=30.0)
    ap.add_argument("--height_m", type=float, default=None,
                    help="Known subject height in metres (calibration). "
                    "Without it, mass is reported as relative only.")
    args = ap.parse_args(argv)
    with open(args.csv_path, newline="") as fh:
        rows = list(csv.DictReader(fh))
    out = {
        "source": args.csv_path,
        "frame_range": [args.lo, args.hi],
        "jiggle_hip_centre_x": jiggle(_series(rows, "hip_cx", args.lo, args.hi), args.fps),
        "jiggle_hip_width_px": jiggle(_series(rows, "hip_width_mask_px", args.lo, args.hi), args.fps),
        "volume_proxy": volume_proxy(rows, args.lo, args.hi),
    }
    if args.height_m is None:
        out["mass"] = {
            "label": "NOT COMPUTED - no absolute scale in a 2D clip without a "
            "known height or calibration object. A mass figure from pixels "
            "alone would be invented.",
            "formula_if_calibrated": "mass_kg = volume_m3 * density_kg_m3, "
            "density default 1000 (water-like body, stated assumption, "
            "uncertainty at least +/-15% before any volume error)",
            "relative_only": "mass scales linearly with the volume proxy: "
            "a +X% proxy move implies a +X% mass-estimate move, nothing more.",
        }
    else:
        out["mass"] = {
            "label": "ESTIMATE ONLY - requires calibrated volume, which this "
            "script does not produce from pixels alone. Supply a calibrated "
            "volume_m3 to use this branch.",
            "height_m_assumed": args.height_m,
        }
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
