#!/usr/bin/env python3
"""SIDE-BY-SIDE + SOLO encodes — Adri waddle v3 (finisher compose).

Outputs:
  ~/workspace/your_files/adri-waddle-sidebyside-v3-20261109.mp4
      LEFT  = source reel frames (720x1280)
      RIGHT = Adri v3 render frames (720x1280)
      BELOW = live curve panel: pelvis sway / roll / bounce (render vs
              source) + cheek vertical tissue offset, playhead.
  ~/workspace/your_files/adri-waddle-v3-solo-20261109.mp4

Frames: reel f0001..f0188 (1-indexed == solve frame+1); Adri
frames_adri3/f0000..f0187. 30000/1001 fps (reel native rate).
Panel series: delta_series3.json in the v3 workdir (computed by the
finisher scoring pass from anim2.json / solve_log3.json / reel landmarks).
"""
import json, subprocess, sys, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

W3 = "/home/hatch/workspace/_adri-waddle-v3-20261109"
REEL = "/home/hatch/workspace/_glute-study-20261108/frames"
OUT = "/home/hatch/workspace/your_files"
N = 188
FR0, FR1 = 30, 85  # frontal window in DS3 (55 samples)

DS = json.load(open(W3 + "/delta_series3.json"))
SL = json.load(open(W3 + "/solve_log3.json"))

def arr(key, scale=100.0):
    a = np.full(N, np.nan)
    a[FR0:FR1] = np.array(DS[key], float) * (scale / 100.0)
    return a

def curve_panel(i):
    fig, axes = plt.subplots(4, 1, figsize=(14.4, 3.0), dpi=100)
    fig.patch.set_facecolor("#14161a")
    x = np.arange(N)
    cv = np.array([e["surfVertL"] * 100 for e in SL])
    rows = [
        ("pelvis sway, hip centre (cm)", arr("sway3"), arr("sway_src"), "render v3", "source track"),
        ("pelvis roll (deg)", arr("roll3", 1.0), None, "render v3 (image gt 10.7)", None),
        ("pelvis bounce (cm)", arr("bounce3"), arr("bounce_src"), "render v3", "source image"),
        ("cheek vertical tissue offset L (cm)", cv, None, "render v3 (fitted springs)", None),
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
    p = f"/tmp/wv3_panel_{i:04d}.png"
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
     "-i", W3 + "/frames_adri3/f%04d.png",
     "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17",
     OUT + "/adri-waddle-v3-solo-20261109.mp4"])
print("solo done")

for i in range(N):
    curve_panel(i)
    if i % 60 == 0: print("panels", i)

run(["ffmpeg", "-y", "-v", "error",
     "-framerate", "30000/1001", "-start_number", "1", "-i", REEL + "/f%04d.png",
     "-framerate", "30000/1001", "-i", W3 + "/frames_adri3/f%04d.png",
     "-framerate", "30000/1001", "-i", "/tmp/wv3_panel_%04d.png",
     "-filter_complex",
     "[0:v]scale=720:1280,setsar=1[l];[1:v]scale=720:1280,setsar=1[r];"
     "[l][r]hstack[top];[2:v]scale=1440:300,setsar=1[p];[top][p]vstack,"
     "pad=ceil(iw/2)*2:ceil(ih/2)*2,format=yuv420p[v]",
     "-map", "[v]", "-c:v", "libx264", "-crf", "17",
     OUT + "/adri-waddle-sidebyside-v3-20261109.mp4"])
print("side-by-side done")
