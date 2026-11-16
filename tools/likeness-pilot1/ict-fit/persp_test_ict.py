"""Perspective floor test for the ICT fit (adapted from the house-basis
persp_test.py). Take a KNOWN ICT identity (sample coefficients), project its
landmark vertices with a PERSPECTIVE camera (phone-selfie-like), and fit
that synthetic input with the ORTHO fitter (fit_ict.py). The fitted error
is the error perspective ALONE injects — the head is a perfect in-sample
ICT member, so any error above the ortho-synthetic control is projection,
not shape.
Camera (stated exactly, ICT cm units):
  - image 480x480 px, focal length f = 500 px
  - camera on the face midline at (cx, cy, cz + D), looking along -Z
  - D = 50 cm (~phone selfie distance; the house test used 0.5 units where
    1 unit ~ 1 m) and D = 200 cm (far control)
  - projection: px = (x-cx)/depth*f + W/2 ; py = H/2 - (y-cy)/depth*f
  - MediaPipe z channel: pz = -(z-cz)/ortho (nose most negative, same as
    the fitter's convention)
"""
import json, numpy as np, os

BASE = os.path.dirname(os.path.abspath(__file__))
b = np.load(os.path.join(BASE, "ict_basis.npz"))
mean = b["mean"].astype(float)
comps = b["components"].astype(float)
cam = json.load(open(os.path.join(BASE, "ict_template_cam.json")))
cx, cy, cz = cam["centre"]
ortho = cam["ortho_scale"]
Wd, Hd = cam["res"]
lmap = json.load(open(os.path.join(BASE, "ict_landmark_map.json")))["map"]
vidx = np.array([lmap[str(i)]["vertex"] for i in range(468)])
# the known identity: sample coefficients (same as the synthetic control)
s = json.load(open(os.path.join(os.path.dirname(BASE), "ict-facekit",
                                "sample_data", "sample_identity_coeffs.json")))
w_true = np.array(s["identity_coefficients"][:100], dtype=float)
W = mean + (w_true[:, None, None] * comps).sum(axis=0)
L = W[vidx]  # the identity's landmark vertices (468,3)

def persp_landmarks(D, f=500.0):
    cam_z = cz + D
    depth = cam_z - L[:, 2]           # distance from camera, per point
    px = (L[:, 0] - cx) / depth * f + Wd / 2
    py = Hd / 2 - (L[:, 1] - cy) / depth * f
    pz = -(L[:, 2] - cz) / ortho     # MediaPipe z convention
    P = np.stack([px / Wd, py / Hd, pz], axis=1)
    return P, depth

for D in (50.0, 200.0):
    P, depth = persp_landmarks(D)
    print(f"D={D}cm: depth range {depth.min():.1f}..{depth.max():.1f} "
          f"px range {P[:,0].min()*Wd:.1f}..{P[:,0].max()*Wd:.1f} "
          f"py range {P[:,1].min()*Hd:.1f}..{P[:,1].max()*Hd:.1f}")
    out = {"landmarks": [{"index": i, "x": round(float(x), 6),
                          "y": round(float(y), 6), "z": round(float(z), 6)}
                         for i, (x, y, z) in enumerate(P)],
           "source": f"ICT sample identity, perspective camera f=500px, D={D}cm",
           "camera": {"f_px": 500.0, "image": [480, 480], "distance_cm": D,
                      "camera_pos": [cx, cy, cz + D],
                      "depth_range": [round(float(depth.min()), 2),
                                      round(float(depth.max()), 2)]}}
    with open(os.path.join(BASE, f"persp_ict_D{int(D)}.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    print("  wrote", f"persp_ict_D{int(D)}.json")
