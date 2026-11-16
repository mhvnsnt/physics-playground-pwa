"""Perspective floor test (diagnostic 2).

Take a KNOWN wrapped head (Daldri), project its landmark vertices with a
simple PERSPECTIVE camera (phone-selfie-like), and fit that synthetic input
with the ORTHO fitter (fit.py). The fitted error is the error perspective
ALONE injects — the head is a perfect in-sample basis member, so any error
above the ortho-synthetic control is projection, not shape.

Camera (stated exactly):
  - image 480x480 px, focal length f = 500 px (1.042x image width)
  - camera on the face midline at (cx, cy - D, cz), looking along +Y
  - D = 0.5 template units (~0.5 m if 1 unit ~ 1 m; the template head is
    0.2011 units tall, a real head ~0.24 m, so units are ~metres)
  - face-centre depth = 0.50, nose-tip depth = 0.411, back-of-skull = 0.599
    -> nose is magnified 0.599/0.411 = 1.46x vs the back of the skull
  - projection: px = (x-cx)/depth*f + W/2 ; py = H/2 - (z-cz)/depth*f
  - MediaPipe z channel: true relative depth in fit.py's ortho units,
    pz = (y-cy)/ortho (GENEROS to the fitter — it gets true depth, so the
    measured error isolates the 2D perspective warp)
Control: same thing at D = 2.0 (far camera) — perspective error should
fall ~4x if perspective is the mechanism. And fit.py --synthetic Daldri
(ortho) is the zero-perspective baseline with the same map.
"""
import json, numpy as np, os
BASE = os.path.expanduser("~/workspace/likeness-pilot1")
DIAG = os.path.join(BASE, "diag")
b = np.load(f"{BASE}/basis/basis.npz")
cam = json.load(open(f"{BASE}/basis/template_cam.json"))
cx, cy, cz = cam["centre"]; ortho = cam["ortho_scale"]; Wd, Hd = cam["res"]
lmap = json.load(open(f"{BASE}/basis/landmark_map.json"))["map"]
vidx = np.array([lmap[str(i)]["vertex"] for i in range(468)])
W = np.load(f"{BASE}/basis/wrapped/Daldri_wrapped.npz")["verts"].astype(float).reshape(-1, 3)
L = W[vidx]  # Daldri's landmark vertices (468,3)
def persp_landmarks(D, f=500.0):
    cam_y = cy - D
    depth = L[:, 1] - cam_y          # distance from camera, per point
    px = (L[:, 0]-cx)/depth*f + Wd/2
    py = Hd/2 - (L[:, 2]-cz)/depth*f
    pz = (L[:, 1]-cy)/ortho         # true relative depth, ortho units
    P = np.stack([px/Wd, py/Hd, pz], axis=1)
    return P, depth
for D in (0.5, 2.0):
    P, depth = persp_landmarks(D)
    print(f"D={D}: depth range {depth.min():.3f}..{depth.max():.3f} "
          f"(nose {depth[np.argmin(np.abs(L[:,0]))]:.3f}) "
          f"px range {P[:,0].min()*Wd:.1f}..{P[:,0].max()*Wd:.1f} "
          f"py range {P[:,1].min()*Hd:.1f}..{P[:,1].max()*Hd:.1f}")
    out = {"landmarks": [[round(float(x), 6), round(float(y), 6), round(float(z), 6)]
                        for x, y, z in P],
           "source": f"Daldri_wrapped.npz, perspective camera f=500px, D={D} units, camera at (cx, cy-{D}, cz)",
           "camera": {"f_px": 500.0, "image": [480, 480], "distance_units": D,
                      "camera_pos": [cx, cy-D, cz], "depth_range": [round(float(depth.min()), 4), round(float(depth.max()), 4)],
                      "z_channel": "true relative depth (y-cy)/ortho, same units as fit.py ortho synthetic"}}
    with open(os.path.join(DIAG, f"persp_daldri_D{D}.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    print("  wrote", f"diag/persp_daldri_D{D}.json")
