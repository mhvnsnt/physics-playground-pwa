#!/usr/bin/env python3
import numpy as np, cv2, glob, json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

base = "/home/hatch/workspace/_glute-study-20261108"
d = np.load(f"{base}/series2.npz")
D = json.load(open(f"{base}/landmarks.json")); F = D["frames"]; fps = D["fps"]
t = np.arange(188) / fps
fig = plt.figure(figsize=(14, 11))
gs = fig.add_gridspec(4, 1, height_ratios=[1, 1, 1, 1.15], hspace=0.45)

ax = fig.add_subplot(gs[0])
ax.plot(t, d["hipy_px_s"], lw=1.2, color="#7a3b00")
ax.axvspan(30/fps, 85/fps, color="#3b7a00", alpha=0.12, label="frontal waddle window f30-84")
ax.axvspan(144/fps, 188/fps, color="#003b7a", alpha=0.10, label="back 3/4 turn f144-187")
ax.set_ylabel("hip-mid y (px)\nlower = hips higher")
ax.set_ylim(1545, 1455); ax.set_title("Glute-motion study — reel 2430215264052490 — MediaPipe Pose (heavy), 188/188 frames tracked")
ax.legend(fontsize=8, loc="lower left"); ax.set_xlim(0, 188/fps)

ax = fig.add_subplot(gs[1])
m = (np.arange(188) >= 30) & (np.arange(188) <= 84)
ax.plot(t[m], d["tilt_s"][m], lw=1.4, color="#7a003b", label="pelvis tilt (deg, frontal-valid)")
ax.plot(t[m], d["diff_y"][m], lw=1.0, color="#007a6e", label="L-R hip vertical diff (px)")
ax.axhline(0, color="gray", lw=0.6)
ax.set_ylabel("deg / px"); ax.legend(fontsize=8); ax.set_title("Frontal window: pelvis tilt range 10.0 deg (p5-p95); L-R diff 15.3 px p2p (±14 mm/hip)")

ax = fig.add_subplot(gs[2])
ax.plot(t[m], d["sway_hip"][m], lw=1.4, color="#7a3b00", label="hip-mid sway rel. ankles (px) — 35.1 px p2p = 6.6 cm")
ax.plot(t[m], d["sway_sh"][m], lw=1.0, color="#555555", label="shoulder-mid sway rel. ankles (px) — 56.8 px p2p = 10.6 cm")
ax.axhline(0, color="gray", lw=0.6)
ax.set_ylabel("px"); ax.legend(fontsize=8); ax.set_title("Frontal window: shoulder sway EXCEEDS hip sway here (ratio 0.62) — arms-flexed posing segment")

# annotated frame strip
files = sorted(glob.glob(f"{base}/frames/f*.png"))
picks = [36, 48, 60, 72, 81, 150]
ax0 = fig.add_subplot(gs[3]); ax0.axis("off")
for j, fi in enumerate(picks):
    img = cv2.cvtColor(cv2.imread(files[fi]), cv2.COLOR_BGR2RGB)
    lm = F[fi]["landmarks"]
    def pt(i): return (lm[i]["x"]*1440, lm[i]["y"]*2560)
    for i, c in [(23, (255,0,0)), (24, (0,80,255)), (11, (0,180,0)), (12, (0,180,0)), (27, (255,180,0)), (28, (255,180,0)), (25, (200,0,200)), (26, (200,0,200))]:
        x, y = pt(i); cv2.circle(img, (int(x), int(y)), 26, c, -1)
    (x1, y1), (x2, y2) = pt(23), pt(24)
    cv2.line(img, (int(x1), int(y1)), (int(x2), int(y2)), (255, 255, 0), 10)
    sub = fig.add_axes([0.045 + j*0.158, 0.015, 0.145, 0.185])
    sub.imshow(img); sub.axis("off"); sub.set_title(f"f{fi} t={fi/fps:.2f}s", fontsize=8)
ax0.set_title("Annotated frames (red/blue = L/R hip joints, yellow = pelvis line, green = shoulders, orange = ankles, magenta = knees)", fontsize=9, loc="left")
fig.savefig(f"{base}/proof-chart.png", dpi=110)
print("wrote proof-chart.png")
