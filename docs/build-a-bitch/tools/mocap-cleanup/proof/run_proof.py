#!/usr/bin/env python3
"""Proof run for the mocap cleanup stack on a real tracked clip.

Usage: python3 run_proof.py <body-solve.json> <outdir>

Writes into <outdir>:
  metrics_before_after.json  — full metric tables, raw vs cleaned, plus a
                               filter bake-off (One Euro vs Savitzky-Golay
                               vs smoothing spline, filter stage only)
  cleaned.json               — the cleaned clip, same schema as the input
  fig_traces.png             — ankle + head traces, before/after
  fig_jitter_zoom.png        — 60-frame zoom: the jitter itself, visible
  fig_sticks.png             — tracked lower-leg segments, before/after
  proof_before_after.mp4     — animated before/after the owner can watch
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import cleanup_pipeline as cp
import filters
import jitter_metrics as jm

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, FFMpegWriter


def stack(frames, key):
    return np.array([f[key] for f in frames], dtype=float)


def bakeoff(doc):
    """Filter stage alone on the worst signals — which smoother earns it?"""
    fps = float(doc["fps"])
    out = {}
    for name, fn in [
        ("one_euro", lambda x: filters.one_euro(x, fps)),
        ("savgol", lambda x: filters.savgol(x, fps)),
        ("spline", lambda x: filters.spline_fit(x, fps, filters.estimate_noise_std(x))),
    ]:
        row = {}
        for key in ("ankL", "ankR", "kneeL", "kneeR"):
            x = stack(doc["frames"], key)
            row[key] = jm.signal_metrics(fn(x), fps)["jerk_rms"]
        F = np.array([f["head"]["F"] for f in doc["frames"]], dtype=float)
        row["head.F"] = jm.basis_metrics(fn(F), fps)["jerk_rms"]
        out[name] = row
    raw = {}
    for key in ("ankL", "ankR", "kneeL", "kneeR"):
        raw[key] = jm.signal_metrics(stack(doc["frames"], key), fps)["jerk_rms"]
    F = np.array([f["head"]["F"] for f in doc["frames"]], dtype=float)
    raw["head.F"] = jm.basis_metrics(F, fps)["jerk_rms"]
    out["raw"] = raw
    return out


def main():
    src, outdir = sys.argv[1], sys.argv[2]
    os.makedirs(outdir, exist_ok=True)
    doc = json.load(open(src))
    fps = float(doc["fps"])
    frames = doc["frames"]

    before = cp.measure(frames, fps)
    cleaned, report = cp.clean(doc)
    cframes = cleaned["frames"]
    after = cp.measure(cframes, fps)

    payload = {"clip": os.path.basename(src), "fps": fps, "frames": len(frames),
               "before": before, "after": after, "gapfill_report": report,
               "amplitude": cp.amplitude_check(doc, cleaned),
               "filter_bakeoff_jerk_rms": bakeoff(doc)}
    json.dump(payload, open(os.path.join(outdir, "metrics_before_after.json"), "w"), indent=1)
    json.dump(cleaned, open(os.path.join(outdir, "cleaned.json"), "w"))

    t = np.arange(len(frames)) / fps
    ankL_b, ankL_a = stack(frames, "ankL"), stack(cframes, "ankL")
    ankR_b, ankR_a = stack(frames, "ankR"), stack(cframes, "ankR")

    def angle_series(fr):
        F = np.array([f["head"]["F"] for f in fr], dtype=float)
        F = F / np.linalg.norm(F, axis=1, keepdims=True)
        m = F.mean(0); m /= np.linalg.norm(m)
        return np.degrees(np.arccos(np.clip(F @ m, -1, 1)))

    # --- fig 1: traces ---
    fig, ax = plt.subplots(3, 1, figsize=(9, 6), sharex=True)
    ax[0].plot(t, ankL_b[:, 0], "r-", lw=0.7, label="raw")
    ax[0].plot(t, ankL_a[:, 0], "g-", lw=1.0, label="cleaned")
    ax[0].set_ylabel("ankL x (m)"); ax[0].legend(loc="upper right"); ax[0].grid(alpha=0.3)
    ax[0].set_title("Mocap cleanup proof — same clip, raw vs cleaned")
    ax[1].plot(t, ankR_b[:, 1], "r-", lw=0.7)
    ax[1].plot(t, ankR_a[:, 1], "g-", lw=1.0)
    ax[1].set_ylabel("ankR height (m)"); ax[1].grid(alpha=0.3)
    ax[2].plot(t, angle_series(frames), "r-", lw=0.7)
    ax[2].plot(t, angle_series(cframes), "g-", lw=1.0)
    ax[2].set_ylabel("head facing dev (deg)"); ax[2].set_xlabel("seconds"); ax[2].grid(alpha=0.3)
    fig.tight_layout(); fig.savefig(os.path.join(outdir, "fig_traces.png"), dpi=110); plt.close(fig)

    # --- fig 2: jitter zoom (2 s window on the front-facing gait section) ---
    s, e = 45, 105
    fig, ax = plt.subplots(figsize=(9, 3))
    ax.plot(t[s:e], ankR_b[s:e, 0], "ro-", ms=2.5, lw=0.7, label="raw ankR x")
    ax.plot(t[s:e], ankR_a[s:e, 0], "go-", ms=2.5, lw=1.1, label="cleaned ankR x")
    ax.set_xlabel("seconds"); ax.set_ylabel("m"); ax.grid(alpha=0.3); ax.legend()
    ax.set_title("Jitter zoom — 2 s of right-ankle horizontal travel")
    fig.tight_layout(); fig.savefig(os.path.join(outdir, "fig_jitter_zoom.png"), dpi=110); plt.close(fig)

    # --- fig 3: tracked lower-leg segments at 3 frames ---
    fig, axes = plt.subplots(2, 3, figsize=(9, 5))
    for row, (fr, name) in enumerate([(frames, "raw"), (cframes, "cleaned")]):
        for col, fi in enumerate((48, 60, 72)):
            ax = axes[row][col]
            for side, c in (("L", "tab:blue"), ("R", "tab:orange")):
                k = np.array(fr[fi]["knee" + side]); a = np.array(fr[fi]["ank" + side])
                ax.plot([k[0], a[0]], [k[1], a[1]], "o-", c=c, lw=2, label=side)
            ax.set_xlim(-0.6, 0.3); ax.set_ylim(-0.05, 0.75)
            ax.set_title(f"{name} f{fi}"); ax.grid(alpha=0.3)
    fig.tight_layout(); fig.savefig(os.path.join(outdir, "fig_sticks.png"), dpi=110); plt.close(fig)

    # --- mp4: animated shanks, raw top / cleaned bottom ---
    fig, axes = plt.subplots(1, 2, figsize=(8, 3.6))
    lines = []
    for ax, name in zip(axes, ("RAW tracked", "CLEANED")):
        ax.set_xlim(-0.6, 0.3); ax.set_ylim(-0.05, 0.75)
        ax.set_title(name); ax.grid(alpha=0.3)
        ln = {}
        for side, c in (("L", "tab:blue"), ("R", "tab:orange")):
            ln[side], = ax.plot([], [], "o-", c=c, lw=2)
        lines.append(ln)

    def upd(i):
        for ax_i, fr in enumerate((frames, cframes)):
            for side in ("L", "R"):
                k = fr[i]["knee" + side]; a = fr[i]["ank" + side]
                lines[ax_i][side].set_data([k[0], a[0]], [k[1], a[1]])
        fig.suptitle(f"frame {i}")
        return []

    anim = FuncAnimation(fig, upd, frames=len(frames), interval=1000 / fps, blit=False)
    anim.save(os.path.join(outdir, "proof_before_after.mp4"),
              writer=FFMpegWriter(fps=30, bitrate=900))
    plt.close(fig)
    print("proof written to", outdir)


if __name__ == "__main__":
    main()
