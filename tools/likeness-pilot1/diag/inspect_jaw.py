"""Inspect jaw-outline map: pixel dists, projected template positions,
identity landmarks (aligned like fit.py does), and the true silhouette."""
import json, numpy as np, os
BASE = os.path.expanduser("~/workspace/likeness-pilot1")
b = np.load(f"{BASE}/basis/basis.npz")
mean = b["mean"].astype(float); faces = b["faces"]
lmap = json.load(open(f"{BASE}/basis/landmark_map.json"))["map"]
cam = json.load(open(f"{BASE}/basis/template_cam.json"))
cx, cy, cz = cam["centre"]; ortho = cam["ortho_scale"]; Wd, Hd = cam["res"]
vidx = np.array([lmap[str(i)]["vertex"] for i in range(468)])
T = mean.reshape(-1, 3)[vidx]
Tpx = (T[:, 0]-cx)/ortho*Wd + Wd/2
Tpy = Hd/2 - (T[:, 2]-cz)/ortho*Hd
# identity landmarks, aligned by fit.py's Umeyama (copy of its code)
def load_lm(p):
    d = json.load(open(p)); lm = d.get("landmarks", d)
    if isinstance(lm, list) and lm and isinstance(lm[0], dict):
        lm = [[e["x"], e["y"], e["z"]] for e in lm]
    return np.array(lm, float)
P = load_lm(f"{BASE}/landmarks/identity_landmarks.json")
def umeyama_2d(src, dst):
    mu_s, mu_d = src.mean(0), dst.mean(0)
    X, Y = src-mu_s, dst-mu_d
    cov = X.T@Y/len(src); U, S, Vt = np.linalg.svd(cov)
    D = np.diag([1, np.linalg.det(Vt.T@U.T)]); R = Vt.T@D@U.T
    s = len(src)*(S*np.diag(D)).sum()/(X**2).sum()
    return s, R, mu_d - s*R@mu_s
T2 = np.stack([Tpx/Wd, Tpy/Hd], axis=1)
s, R, t = umeyama_2d(P[:, :2], T2)
Pa = (s*(P[:, :2]@R.T))+t
Pa_px = np.stack([Pa[:, 0]*Wd, Pa[:, 1]*Hd], axis=1)

jaw = [i for i in range(468) if lmap[str(i)]["region"] == "jaw_outline"]
print("jaw n =", len(jaw))
print("jaw indices (map order):", jaw)
pd = np.array([lmap[str(i)]["pixel_dist"] for i in jaw])
print("jaw pixel_dist: median %.2f p90 %.2f max %.2f  >20px: %d  >8px: %d" % (
    np.median(pd), np.percentile(pd, 90), pd.max(), (pd > 20).sum(), (pd > 8).sum()))
# distance from identity landmark (aligned) to its mapped vertex, in px
d_id = np.linalg.norm(Pa_px - np.stack([Tpx, Tpy], axis=1), axis=1)
print("identity->mapped-vertex dist (aligned px): jaw median %.2f p90 %.2f max %.2f" % (
    np.median(d_id[jaw]), np.percentile(d_id[jaw], 90), d_id[jaw].max()))
print("all-landmark identity->mapped dist: median %.2f p90 %.2f max %.2f" % (
    np.median(d_id), np.percentile(d_id, 90), d_id.max()))
for i in jaw:
    print(f"  lm {i:3d} map_pxdist {lmap[str(i)]['pixel_dist']:6.2f} "
          f"id->mapvert {d_id[i]:6.2f}px  Tpx=({Tpx[i]:6.1f},{Tpy[i]:6.1f}) "
          f"Pa=({Pa_px[i,0]:6.1f},{Pa_px[i,1]:6.1f}) vert={vidx[i]} "
          f"vert3d=({T[i,0]:.4f},{T[i,1]:.4f},{T[i,2]:.4f})")
# Face width in px (template projected): Tpx range
print("template projected face width px (all lm):", Tpx.max()-Tpx.min())
print("template projected x range:", Tpx.min(), Tpx.max(), " y range:", Tpy.min(), Tpy.max())
# Where are jaw landmarks in identity frame? y range etc.
print("jaw Pa y range:", Pa_px[jaw, 1].min(), Pa_px[jaw, 1].max(),
      " x range:", Pa_px[jaw, 0].min(), Pa_px[jaw, 0].max())
# Template mesh projected extent
allpx = (mean.reshape(-1,3)[:,0]-cx)/ortho*Wd + Wd/2
allpy = Hd/2 - (mean.reshape(-1,3)[:,2]-cz)/ortho*Hd
print("template mesh projected x range:", allpx.min(), allpx.max(),
      " y range:", allpy.min(), allpy.max())
# How many template verts project within 5px of each jaw landmark?
Vpx = np.stack([allpx, allpy], axis=1)
for i in jaw:
    dd = np.linalg.norm(Vpx - Pa_px[i], axis=1)
    print(f"  lm {i:3d} nearest ANY template vert to identity point: {dd.min():.2f}px "
          f"(vert {dd.argmin()}), 2nd {np.sort(dd)[1]:.2f}px")
