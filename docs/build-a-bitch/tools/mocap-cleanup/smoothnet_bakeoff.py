#!/usr/bin/env python3
"""Filter bake-off — One Euro vs Savitzky-Golay vs SmoothNet (W5 / R4 §5).

Rule (from the repo's own bake-off in mocap-PROOF.md): whichever method
gives the lowest jerk at >= 0.90 amplitude retention wins that clip.
The waddle proof already ran One Euro vs SavGol once (One Euro won on
ankles 104/61 vs 144/85 and knees 8/8 vs 15/15; the spline barely touched
the ankles — measured negative result). This harness re-runs that bake-off
on any clip, and adds SmoothNet when its checkpoint + torch are present.

SmoothNet status (verified by the W5 lane, 2026-11-16):
  - Repo: https://github.com/cure-lab/SmoothNet (Apache-2.0, commit
    c03e93e8a14f55b9aa087dced2751a7a5e2d50b0).
  - Checkpoint: AIST-VIBE-3D window-32, Google Drive file
    101TH_Z8uiXD58d_xkuFTh5bI4NtRm_cK — DOWNLOAD VERIFIED this lane
    (direct uc?export=download, no login): 11,103,523 bytes, sha256
    e466a6a697709a0b1c8644467f99de3b2923b09a8d889316b5c25a7daa297635,
    valid PyTorch zip archive (data.pkl + encoder weights). The R4
    "Drive-gated — download unverified" note is now SUPERSEDED for this
    checkpoint; the other two checkpoints (3DPW-SPIN, H36M-FCN) were not
    re-checked here.
  - The checkpoint is NOT vendored in the repo (11 MB upstream weights;
    fetch it with the command in adapters/SMOOTHNET.md). Pass
    --smoothnet-ckpt <path> to include it in the bake-off; without torch
    or without the checkpoint the harness runs One Euro vs SavGol and
    reports SmoothNet as BLOCKED with the exact reason — never faked.
  - SmoothNet runs through smoothnet_run.py (thin wrapper over the
    upstream lib: temporal-only FC refinement, window 32, CPU-feasible).

Usage:
  smoothnet_bakeoff.py <body-solve.json> [--smoothnet-ckpt PATH]
      [--torch-python PATH]
Writes <body-solve.json>.bakeoff.json with per-method, per-signal jerk /
accel / HF ratio / amplitude retention and the winner per signal.
"""
import json
import subprocess
import sys

import numpy as np

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import filters
import jitter_metrics as jm

POS_KEYS = ["root", "ankL", "ankR", "kneeL", "kneeR"]


def _stack(frames, key):
    return np.array([f[key] for f in frames], dtype=float)


def _score(x, fps):
    return jm.signal_metrics(np.asarray(x, dtype=float), fps)


def _retention(before, after):
    ret = jm.amplitude_retention(before, after)
    return float(min(ret))


def run_bakeoff(doc, smoothnet_ckpt=None, torch_python=None):
    fps = float(doc["fps"])
    frames = doc["frames"]
    results = {"fps": fps, "methods": {}, "winners": {}}
    methods = {}
    # One Euro, per-joint profiles (the pipeline default).
    oe = {}
    for k in POS_KEYS:
        prof = filters.SIGNAL_PROFILES.get(k, "limb")
        oe[k] = filters.one_euro_profile(_stack(frames, k), fps, prof)
    methods["one_euro"] = oe
    # Savitzky-Golay (zero-phase offline second opinion).
    sg = {k: filters.savgol(_stack(frames, k), fps) for k in POS_KEYS}
    methods["savgol"] = sg
    # SmoothNet (learned de-jitter), only when checkpoint + torch exist.
    sn_status = {"status": "BLOCKED", "reason": ""}
    if smoothnet_ckpt:
        import os
        if not os.path.exists(smoothnet_ckpt):
            sn_status["reason"] = f"checkpoint not found: {smoothnet_ckpt}"
        else:
            try:
                import smoothnet_run
                sn = smoothnet_run.smooth_positions(
                    {k: _stack(frames, k) for k in POS_KEYS},
                    smoothnet_ckpt, torch_python=torch_python)
                methods["smoothnet"] = sn
                sn_status = {"status": "RAN",
                             "checkpoint": smoothnet_ckpt}
            except Exception as e:  # noqa: BLE001 — report, don't crash
                sn_status["reason"] = f"{type(e).__name__}: {e}"
    else:
        sn_status["reason"] = "no --smoothnet-ckpt given (fetch per " \
            "adapters/SMOOTHNET.md; checkpoint download verified, " \
            "inference needs torch)"
    results["smoothnet"] = sn_status
    for name, series in methods.items():
        entry = {}
        for k in POS_KEYS:
            before = _stack(frames, k)
            after = series[k]
            entry[k] = {"jerk_rms": _score(after, fps)["jerk_rms"],
                        "accel_rms": _score(after, fps)["accel_rms"],
                        "hf_ratio": _score(after, fps)["hf_ratio"],
                        "amplitude_retention": _retention(before, after)}
        results["methods"][name] = entry
    # Winner per signal: lowest jerk among methods with retention >= 0.90.
    for k in POS_KEYS:
        cands = [(m, v[k]["jerk_rms"]) for m, v in results["methods"].items()
                 if v[k]["amplitude_retention"] >= 0.90]
        if cands:
            results["winners"][k] = min(cands, key=lambda c: c[1])[0]
        else:
            results["winners"][k] = None
    return results


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("--smoothnet-ckpt", default=None)
    ap.add_argument("--torch-python", default=None)
    a = ap.parse_args()
    doc = json.load(open(a.src))
    res = run_bakeoff(doc, a.smoothnet_ckpt, a.torch_python)
    out_path = a.src + ".bakeoff.json"
    json.dump(res, open(out_path, "w"), indent=1)
    print(f"bake-off -> {out_path}")
    print("winners:", json.dumps(res["winners"]))
    print("smoothnet:", json.dumps(res["smoothnet"]))
    for m, v in res["methods"].items():
        jk = {k: round(x["jerk_rms"], 1) for k, x in v.items()}
        rt = {k: round(x["amplitude_retention"], 3) for k, x in v.items()}
        print(f"  {m}: jerk={jk} retention={rt}")
