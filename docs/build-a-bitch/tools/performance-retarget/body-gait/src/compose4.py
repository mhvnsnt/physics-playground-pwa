#!/usr/bin/env python3
"""SIDE-BY-SIDE + SOLO encodes — Adri waddle v4.
Same format as v3 (reel left / render right / curve panel below),
panel extended per the v4 brief: breast offset trace + pelvis-drive
(giration oscillation) trace added; cheek row now shows both the
offset and the L/R differential.
Outputs:
  ~/workspace/your_files/adri-waddle-sidebyside-v4-20261109.mp4
  ~/workspace/your_files/adri-waddle-v4-solo-20261109.mp4
"""
import json, subprocess, sys, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

W4 = "/home/hatch/workspace/_adri-waddle-v4-20261109"
REEL = "/home/hatch/workspace/_glute-study-20261108/frames"
OUT = "/home/hatch/workspace/your_files"
N = 188
FR0, FR1 = 30, 85

DS = json.load(open(W4 + "/delta_series4.json"))
SL = json.load(open(W4 + "/solve_log4.json"))

def arr(key, scale=100.0):
    a = np.full(N, np.nan)
    a[FR0:FR1] = np.array(DS[key], float) * (scale / 100.0)
    return a

def curve_panel(i):
    fig, axes = plt.subplots(6, 1, figsize=(14.4, 4.4), dpi=100)
    fig.patch.set_facecolor("#14161a")
    x = np.arange(N)
    cv = np.array([e["surfVertL"] * 100 for e in SL])
    cd = np.array([(e["surfVertL"] - e["surfVertR"]) * 100 for e in SL])
    bv = np.array([e["breastOffYL"] * 100 for e in SL])
    rows = [
        ("pelvis sway, hip centre (cm)", arr("sway4"), arr("sway_src"), "render v4", "source track"),
        ("pelvis roll (deg)", arr("roll4", 1.0), arr("roll_src", 1.0), "render v4 (drive repaired)", "source solve"),
        ("pelvis bounce (cm)", arr("bounce4"), arr("bounce_src"), "render v4", "source image"),
        ("giration osc, image est (deg)", arr("gir4", 1.0), None, "injected drive (frontal gate)", None),
        ("cheek tissue offset L + L/R diff (cm)", cv, cd, "offset L", "differential"),
        ("breast tissue offset L (cm)", bv, None, "render v4 (re-fit springs)", None),
    ]
    for ax, (title, a, b, la, lb) in zip(axes, rows):
        ax.set_facecolor("#14161a")
        ax.plot(x, a, color="#ffb454", lw=1.6, label=la)
        if b is not None:
            ax.plot(x, b, color="#57c7ff", lw=1.2, label=lb)
        ax.axvline(i, color="#ff5470", lw=1.4)
        ax.set_xlim(0, N - 1)
        ax.set_title(title, color="#e8e8e8", fontsize=9, loc="left")
        ax.tick_params(colors="#9aa0a6", labelsize=7)
        for s in ax.spines.values(): s.set_color("#3a3f46")
        ax.legend(loc="upper right", fontsize=7, facecolor="#1d2026", edgecolor="#3a3f46", labelcolor="#e8e8e8")
    fig.tight_layout(pad=0.4)
    p = f"/tmp/wv4_panel_{i:04d}.png"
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
     "-i", W4 + "/frames_adri4/f%04d.png",
     "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17",
     OUT + "/adri-waddle-v4-solo-20261109.mp4"])
print("solo done")
for i in range(N):
    curve_panel(i)
    if i % 60 == 0: print("panels", i)
run(["ffmpeg", "-y", "-v", "error",
     "-framerate", "30000/1001", "-start_number", "1", "-i", REEL + "/f%04d.png",
     "-framerate", "30000/1001", "-i", W4 + "/frames_adri4/f%04d.png",
     "-framerate", "30000/1001", "-i", "/tmp/wv4_panel_%04d.png",
     "-filter_complex",
     "[0:v]scale=720:1280,setsar=1[l];[1:v]scale=720:1280,setsar=1[r];"
     "[l][r]hstack[top];[2:v]scale=1440:440,setsar=1[p];[top][p]vstack,"
     "pad=ceil(iw/2)*2:ceil(ih/2)*2,format=yuv420p[v]",
     "-map", "[v]", "-c:v", "libx264", "-crf", "17",
     OUT + "/adri-waddle-sidebyside-v4-20261109.mp4"])
print("side-by-side done")
