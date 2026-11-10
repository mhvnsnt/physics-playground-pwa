#!/usr/bin/env python3
"""SIDE-BY-SIDE + SOLO encodes — Adri waddle v5.
Panel rows are the v5 truth set: pelvis traces from the shipped
(anim2-verbatim) drive, the turn yaw the v4 gain stage destroyed,
and the tissue offsets the DERIVED/PUBLISHED parameters produce.
Outputs:
  ~/workspace/your_files/adri-waddle-sidebyside-v5-20261109.mp4
  ~/workspace/your_files/adri-waddle-v5-solo-20261109.mp4
"""
import json, subprocess, sys, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

W5 = "/home/hatch/workspace/_adri-waddle-v5-20261109"
REEL = "/home/hatch/workspace/_glute-study-20261108/frames"
OUT = "/home/hatch/workspace/your_files"
N = 188

SL = json.load(open(W5 + "/solve_log5.json"))
A5 = json.load(open(W5 + "/anim5.json"))["frames"]
Lp = np.array([f["pelvis"]["L"] for f in A5]); Fp = np.array([f["pelvis"]["F"] for f in A5])
root = np.array([f["root"] for f in A5])
roll = -np.degrees(np.arcsin(np.clip(Lp[:, 1], -1, 1)))
yaw = np.degrees(np.unwrap(np.arctan2(Fp[:, 0], Fp[:, 2]))); yaw -= yaw[0]
SS = json.load(open("/home/hatch/workspace/_adri-waddle-v2-20261109/solve_series.json"))

def curve_panel(i):
    fig, axes = plt.subplots(6, 1, figsize=(14.4, 4.4), dpi=100)
    fig.patch.set_facecolor("#14161a")
    x = np.arange(N)
    cv = np.array([e["surfVertL"] * 100 for e in SL])
    cd = np.array([(e["surfVertL"] - e["surfVertR"]) * 100 for e in SL])
    bv = np.array([e["breastOffYL"] * 100 for e in SL])
    rows = [
        ("pelvis sway, hip centre (cm)", np.array(SS["sway_lat_m"]) * 100, None, "source track (= drive)"),
        ("pelvis roll (deg) — render 8.3 p2p vs image GT 10.7 (under, never beyond)", roll, np.array(SS["roll_deg"]), "render v5", "source solve"),
        ("pelvis bounce (cm)", root[:, 1] * 100, np.array(SS["bounce_m"]) * 100, "render v5", "source image"),
        ("pelvis yaw (deg) — sweep -183 (study -182)", yaw, None, "render v5"),
        ("cheek tissue offset L + L/R diff (cm) — DERIVED envelope params, audited drive", cv, cd, "offset L", "differential"),
        ("breast tissue offset L (cm) — Cai 2018 constants at measured mass", bv, None, "render v5"),
    ]
    for ax, (title, a, b, la, *rest) in zip(axes, rows):
        ax.set_facecolor("#14161a")
        ax.plot(x, a, color="#ffb454", lw=1.6, label=la)
        if b is not None:
            ax.plot(x, b, color="#57c7ff", lw=1.2, label=rest[0] if rest else "")
        ax.axvline(i, color="#ff5470", lw=1.4)
        ax.set_xlim(0, N - 1)
        ax.set_title(title, color="#e8e8e8", fontsize=9, loc="left")
        ax.tick_params(colors="#9aa0a6", labelsize=7)
        for sp in ax.spines.values(): sp.set_color("#3a3f46")
        ax.legend(loc="upper right", fontsize=7, facecolor="#1d2026", edgecolor="#3a3f46", labelcolor="#e8e8e8")
    fig.tight_layout(pad=0.4)
    p = f"/tmp/wv5_panel_{i:04d}.png"
    fig.savefig(p, facecolor=fig.get_facecolor())
    plt.close(fig)
    return p

def run(cmd):
    print("+", " ".join(cmd[:6]), "...")
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr[-2500:]); sys.exit(1)

os.makedirs(OUT, exist_ok=True)
run(["ffmpeg", "-y", "-v", "error", "-framerate", "30000/1001",
     "-i", W5 + "/frames_adri5/f%04d.png",
     "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17",
     OUT + "/adri-waddle-v5-solo-20261109.mp4"])
print("solo done")
for i in range(N):
    curve_panel(i)
    if i % 60 == 0: print("panels", i)
run(["ffmpeg", "-y", "-v", "error",
     "-framerate", "30000/1001", "-start_number", "1", "-i", REEL + "/f%04d.png",
     "-framerate", "30000/1001", "-i", W5 + "/frames_adri5/f%04d.png",
     "-framerate", "30000/1001", "-i", "/tmp/wv5_panel_%04d.png",
     "-filter_complex",
     "[0:v]scale=720:1280,setsar=1[l];[1:v]scale=720:1280,setsar=1[r];"
     "[l][r]hstack[top];[2:v]scale=1440:440,setsar=1[p];[top][p]vstack,"
     "pad=ceil(iw/2)*2:ceil(ih/2)*2,format=yuv420p[v]",
     "-map", "[v]", "-c:v", "libx264", "-crf", "17",
     OUT + "/adri-waddle-sidebyside-v5-20261109.mp4"])
print("side-by-side done")
