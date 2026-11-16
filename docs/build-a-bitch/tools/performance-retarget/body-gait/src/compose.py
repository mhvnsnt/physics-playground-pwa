#!/usr/bin/env python3
"""SIDE-BY-SIDE + SOLO encodes — Adri waddle v2.

Outputs:
  ~/workspace/your_files/adri-waddle-sidebyside-v2-20261109.mp4
      LEFT  = source reel frames (resized to 720x1280)
      RIGHT = Adri render frames (720x1280)
      BELOW = live curve panel (pelvis sway / roll / bounce, source vs
              render, playhead) rendered per frame from delta_series.json
  ~/workspace/your_files/adri-waddle-v2-solo-20261109.mp4
      Adri render alone.

Reel frames are the study's extracted PNGs (f0001..f0188, 1-indexed:
reel f0001 == solve frame 0). Adri frames are frames_adri/f0000..f0187.
Both play at 30000/1001 fps, the reel's native rate.
"""
import json, subprocess, sys, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

W2 = "/home/hatch/workspace/_adri-waddle-v2-20261109"
REEL = "/home/hatch/workspace/_glute-study-20261108/frames"
OUT = "/home/hatch/workspace/your_files"
N = 188
PANEL_H = 300

DS = json.load(open(W2 + "/delta_series.json"))

def curve_panel(i):
    """One PNG of the 3-curve panel with playhead at frame i."""
    fig, axes = plt.subplots(3, 1, figsize=(14.4, 3.0), dpi=100)
    fig.patch.set_facecolor("#14161a")
    x = np.arange(N)
    series = [
        ("pelvis sway over feet (cm)", DS["root_x"], DS["sway_world"], "render", "source track"),
        ("pelvis roll (deg, frontal is meaningful)", DS["roll_solve"], DS["roll_image"], "solved", "source image"),
        ("pelvis bounce (cm)", DS["bounce"], None, "render root (image)", None),
    ]
    for ax, (title, a, b, la, lb) in zip(axes, series):
        ax.set_facecolor("#14161a")
        av = np.array([np.nan if v is None else v for v in a], float)
        ax.plot(x, av * (100 if "cm" in title else 1), color="#ffb454", lw=1.6, label=la)
        if b is not None:
            bv = np.array([np.nan if v is None else v for v in b], float)
            ax.plot(x, bv * (100 if "cm" in title else 1), color="#57c7ff", lw=1.2, label=lb)
        ax.axvline(i, color="#ff5470", lw=1.4)
        ax.set_xlim(0, N - 1)
        ax.set_title(title, color="#e8e8e8", fontsize=9, loc="left")
        ax.tick_params(colors="#9aa0a6", labelsize=7)
        for s in ax.spines.values(): s.set_color("#3a3f46")
        ax.legend(loc="upper right", fontsize=7, facecolor="#1d2026", edgecolor="#3a3f46", labelcolor="#e8e8e8")
    fig.tight_layout(pad=0.4)
    p = f"/tmp/wv2_panel_{i:04d}.png"
    fig.savefig(p, facecolor=fig.get_facecolor())
    plt.close(fig)
    return p

def run(cmd):
    print("+", " ".join(cmd[:6]), "...")
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr[-2500:]); sys.exit(1)

os.makedirs(W2 + "/frames_sbs", exist_ok=True)
os.makedirs(OUT, exist_ok=True)

# ---- solo ----
run(["ffmpeg", "-y", "-v", "error", "-framerate", "30000/1001",
     "-i", W2 + "/frames_adri/f%04d.png",
     "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17",
     OUT + "/adri-waddle-v2-solo-20261109.mp4"])
print("solo done")

# ---- curve panels (only every frame; reused by ffmpeg image seq) ----
for i in range(N):
    curve_panel(i)
    if i % 60 == 0: print("panels", i)

# ---- side by side ----
# reel frames are 1-indexed: use start_number 1
run(["ffmpeg", "-y", "-v", "error",
     "-framerate", "30000/1001", "-start_number", "1", "-i", REEL + "/f%04d.png",
     "-framerate", "30000/1001", "-i", W2 + "/frames_adri/f%04d.png",
     "-framerate", "30000/1001", "-i", "/tmp/wv2_panel_%04d.png",
     "-filter_complex",
     "[0:v]scale=720:1280,setsar=1[l];[1:v]scale=720:1280,setsar=1[r];"
     "[l][r]hstack[top];[2:v]scale=1440:300,setsar=1[p];[top][p]vstack,"
     "pad=ceil(iw/2)*2:ceil(ih/2)*2,format=yuv420p[v]",
     "-map", "[v]", "-c:v", "libx264", "-crf", "17",
     OUT + "/adri-waddle-sidebyside-v2-20261109.mp4"])
print("side-by-side done")
