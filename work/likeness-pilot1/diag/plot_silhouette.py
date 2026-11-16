"""Plot: template projected mesh outline, outer contour, current jaw verts,
identity jaw points, render MediaPipe jaw points. For deciding the jaw chain."""
import json, numpy as np, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
BASE = os.path.expanduser("~/workspace/likeness-pilot1")
b = np.load(f"{BASE}/basis/basis.npz")
V = b["mean"].astype(float).reshape(-1, 3); F = b["faces"]
lmap = json.load(open(f"{BASE}/basis/landmark_map.json"))["map"]
cam = json.load(open(f"{BASE}/basis/template_cam.json"))
cx, cy, cz = cam["centre"]; ortho = cam["ortho_scale"]; Wd, Hd = cam["res"]
Vpx = np.stack([(V[:, 0]-cx)/ortho*Wd + Wd/2, Hd/2-(V[:, 2]-cz)/ortho*Hd], axis=1)
c = np.load(os.path.expanduser("~/workspace/likeness-pilot1/diag/silhouette_contour.npz"))
cnt = c["cnt_px"]; near = c["nearest_vert"]
render_lm = np.load(os.path.expanduser("~/workspace/likeness-pilot1/diag/render_lm_px.npy"))
# identity aligned Pa_px (same code as inspect_jaw)
def load_lm(p):
    d = json.load(open(p)); lm = d.get("landmarks", d)
    if isinstance(lm, list) and lm and isinstance(lm[0], dict):
        lm = [[e["x"], e["y"], e["z"]] for e in lm]
    return np.array(lm, float)
P = load_lm(f"{BASE}/landmarks/identity_landmarks.json")
vidx = np.array([lmap[str(i)]["vertex"] for i in range(468)])
T = V[vidx]
Tpx = (T[:, 0]-cx)/ortho*Wd + Wd/2; Tpy = Hd/2-(T[:, 2]-cz)/ortho*Hd
def umeyama_2d(src, dst):
    mu_s, mu_d = src.mean(0), dst.mean(0)
    X, Y = src-mu_s, dst-mu_d
    cov = X.T@Y/len(src); U, S, Vt = np.linalg.svd(cov)
    D = np.diag([1, np.linalg.det(Vt.T@U.T)]); R = Vt.T@D@U.T
    s = len(src)*(S*np.diag(D)).sum()/(X**2).sum()
    return s, R, mu_d-s*R@mu_s
T2 = np.stack([Tpx/Wd, Tpy/Hd], axis=1)
s, R, t = umeyama_2d(P[:, :2], T2)
Pa = (s*(P[:, :2]@R.T))+t
Pa_px = np.stack([Pa[:, 0]*Wd, Pa[:, 1]*Hd], axis=1)
jaw = [10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365,
       379, 378, 400, 377, 152, 148, 176, 149, 150, 136, 172, 58, 132, 93,
       234, 127, 162, 21, 54, 103, 67, 109]
fig, ax = plt.subplots(figsize=(8, 8))
ax.triplot(Vpx[:, 0], Vpx[:, 1], F, lw=0.05, color="#bbbbbb")
ax.plot(cnt[:, 0], cnt[:, 1], color="red", lw=1.2, label="outer contour")
ax.scatter(Tpx[jaw], Tpy[jaw], s=28, color="blue", label="current mapped jaw verts", zorder=5)
ax.scatter(Pa_px[jaw, 0], Pa_px[jaw, 1], s=28, color="green", marker="x",
           label="identity jaw (aligned)", zorder=5)
ax.scatter(render_lm[jaw, 0], render_lm[jaw, 1], s=20, color="orange", marker="+",
           label="render MediaPipe jaw", zorder=5)
for i in jaw:
    ax.annotate(str(i), (Tpx[i], Tpy[i]), fontsize=6, color="blue")
ax.set_xlim(60, 420); ax.set_ylim(480, 30); ax.set_aspect("equal")
ax.legend(fontsize=8); ax.set_title("Template front: outer contour (red), current jaw map (blue), identity jaw (green x), render MP jaw (orange +)")
plt.tight_layout()
plt.savefig(os.path.expanduser("~/workspace/likeness-pilot1/diag/silhouette_plot.png"), dpi=130)
print("saved silhouette_plot.png")
# ear check: contour x-extremes per y band
for y0 in range(200, 440, 20):
    sel = (cnt[:, 1] >= y0) & (cnt[:, 1] < y0+20)
    if sel.sum():
        print(f"contour y {y0}-{y0+20}: x min {cnt[sel,0].min():.1f} max {cnt[sel,0].max():.1f} n={sel.sum()}")
