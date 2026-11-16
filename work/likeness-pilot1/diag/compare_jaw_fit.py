"""Per-landmark fit error, baseline map vs re-mapped map, replicating fit.py's
image-space error computation for each run's own map + fitted head."""
import json, numpy as np, os
BASE = os.path.expanduser("~/workspace/likeness-pilot1")
b = np.load(f"{BASE}/basis/basis.npz")
mean = b["mean"].astype(float).reshape(-1, 3)
cam = json.load(open(f"{BASE}/basis/template_cam.json"))
cx, cy, cz = cam["centre"]; ortho = cam["ortho_scale"]; Wd, Hd = cam["res"]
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
    return s, R, mu_d-s*R@mu_s
def errors(map_path, fitted_path):
    lmap = json.load(open(map_path))["map"]
    vidx = np.array([lmap[str(i)]["vertex"] for i in range(468)])
    T = mean[vidx]
    Tpx = (T[:, 0]-cx)/ortho*Wd + Wd/2; Tpy = Hd/2-(T[:, 2]-cz)/ortho*Hd
    T2 = np.stack([Tpx/Wd, Tpy/Hd], axis=1)
    s, R, t = umeyama_2d(P[:, :2], T2)
    Pa = (s*(P[:, :2]@R.T))+t
    fit = np.load(fitted_path)["verts"].astype(float).reshape(-1, 3)[vidx]
    fpx = (fit[:, 0]-cx)/ortho*Wd + Wd/2
    fpy = Hd/2-(fit[:, 2]-cz)/ortho*Hd
    err_px = np.sqrt((fpx-Pa[:, 0]*Wd)**2 + (fpy-Pa[:, 1]*Hd)**2)
    fw = Tpx.max()-Tpx.min()
    return err_px/fw*100.0
e_old = errors(f"{BASE}/diag/landmark_map_orig.json", f"{BASE}/fit_real/fitted_head.npz")
e_new = errors(f"{BASE}/basis/landmark_map.json", f"{BASE}/diag/fit_jaw_remap/fitted_head.npz")
REM = [361, 288, 397, 365, 379, 378, 400, 377, 152, 148, 176, 149, 150, 136, 172, 58, 132]
JAW = [i for i in range(468) if json.load(open(f"{BASE}/diag/landmark_map_orig.json"))["map"][str(i)]["region"] == "jaw_outline"]
for name, sel in [("remapped 17", REM), ("jaw unchanged 19", [i for i in JAW if i not in REM]),
                  ("jaw all 36", JAW), ("forehead arc 5", [10, 338, 297, 332, 284]),
                  ("all 468", list(range(468)))]:
    sel = np.array(sel)
    print(f"{name:18s}: old mean {e_old[sel].mean():6.2f}  new mean {e_new[sel].mean():6.2f}  "
          f"delta {e_new[sel].mean()-e_old[sel].mean():+6.2f}  old max {e_old[sel].max():6.2f} new max {e_new[sel].max():6.2f}")
print("\nper-landmark, remapped 17 (old -> new):")
for i in REM:
    print(f"  lm {i:3d}: {e_old[i]:6.2f} -> {e_new[i]:6.2f}  ({e_new[i]-e_old[i]:+6.2f})")
print("n improved among 17:", int((e_new[REM] < e_old[REM]).sum()))
