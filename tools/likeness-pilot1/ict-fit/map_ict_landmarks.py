"""Run MediaPipe Face Landmarker on the ICT template render and map each of
the 468 landmarks to the nearest front-facing ICT vertex (orthographic
projection from ict_template_cam.json). Writes ict_landmark_map.json + a
debug overlay. Adapted from the house-basis map_landmarks.py (same method,
same region lists); ICT axes are X left-right, Y up, Z forward (camera at
+Z), units cm.
Candidate verts are restricted to the outer head surface (indices
0:11248 = face + head/neck) — the mouth socket, teeth, gums, eyeballs and
lash strips are interior/detail parts and must never receive landmarks.
"""
import numpy as np, json, os
import cv2

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(BASE, "ict_template_front.png")
CAM = json.load(open(os.path.join(BASE, "ict_template_cam.json")))
MODEL = "/home/hatch/workspace/video-mocap/face-mocap/face_landmarker.task"

import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision as mp_vision

base = mp_python.BaseOptions(model_asset_path=MODEL)
opts = mp_vision.FaceLandmarkerOptions(
    base_options=base, running_mode=mp_vision.RunningMode.IMAGE,
    num_faces=1, min_face_detection_confidence=0.3)
lm = mp_vision.FaceLandmarker.create_from_options(opts)
img = cv2.imread(IMG)
rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
mp_img = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
res = lm.detect(mp_img)
assert res.face_landmarks, "NO FACE DETECTED in ICT template render"
pts = np.array([[p.x, p.y, p.z] for p in res.face_landmarks[0][:468]], dtype=np.float64)
assert len(pts) == 468, "expected 468 face-mesh landmarks"
print(f"landmarks: {len(pts)}  x range {pts[:,0].min():.3f}-{pts[:,0].max():.3f}  "
      f"y range {pts[:,1].min():.3f}-{pts[:,1].max():.3f}")

W, H = CAM["res"]
cx, cy, cz = CAM["centre"]
ortho = CAM["ortho_scale"]
b = np.load(os.path.join(BASE, "ict_basis.npz"))
mean = b["mean"].astype(np.float64).reshape(-1, 3)
faces = b["faces"]
px = (mean[:, 0] - cx) / ortho * W + W / 2
py = H / 2 - (mean[:, 1] - cy) / ortho * H
# front-facing verts: normal with +Z component (facing the camera at +Z)
nrm = np.zeros_like(mean)
for tri in faces:
    a, bb, cc = mean[tri[0]], mean[tri[1]], mean[tri[2]]
    n = np.cross(bb - a, cc - a)
    for i in tri:
        nrm[i] += n
nrm /= (np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-12)
outer = np.arange(len(mean)) < 11248  # face + head/neck only
front = (nrm[:, 2] > 0.15) & outer
print(f"front-facing outer verts: {front.sum()}/{len(mean)}")

lm_px = pts[:, :2] * np.array([W, H])
cand = np.where(front)[0]
cxp, cyp = px[cand], py[cand]
mapping = {}
dists = []
for i, (lx, ly) in enumerate(lm_px):
    d2 = (cxp - lx) ** 2 + (cyp - ly) ** 2
    j = int(np.argmin(d2))
    dist = float(np.sqrt(d2[j]))
    dists.append(dist)
    mapping[str(i)] = {"vertex": int(cand[j]), "pixel_dist": round(dist, 2),
                       "weight": 1.0 if dist <= 3.0 else (0.5 if dist <= 8.0 else 0.25)}
dists = np.array(dists)
print(f"landmark->vertex pixel dist: median {np.median(dists):.2f}  "
      f"p95 {np.percentile(dists, 95):.2f}  max {dists.max():.2f}  "
      f"n>8px: {(dists > 8).sum()}")

FACE_OVAL = [10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397,
             365, 379, 378, 400, 377, 152, 148, 176, 149, 150, 136, 172, 58,
             132, 93, 234, 127, 162, 21, 54, 103, 67, 109]
LEFT_EYE = [33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160,
            161, 246]
RIGHT_EYE = [263, 249, 390, 373, 374, 380, 381, 382, 362, 398, 384, 385, 386,
             387, 388, 466]
LEFT_BROW = [70, 63, 105, 66, 107, 55, 65, 52, 53, 46]
RIGHT_BROW = [336, 296, 334, 293, 300, 285, 295, 282, 283, 276]
LIPS = [61, 185, 40, 39, 37, 0, 267, 269, 270, 409, 291, 375, 321, 405, 314,
        17, 84, 181, 91, 146, 78, 95, 88, 178, 87, 14, 317, 402, 318, 324,
        308, 415, 310, 311, 312, 13, 82, 81, 80, 191]
# nose tip from the ICT geometry itself (most forward midline vertex in the
# mid-face band), in cm.
_h = mean.max(0)[1] - mean.min(0)[1]
_m = ((mean[:, 1] > cy - 0.08 * _h) & (mean[:, 1] < cy + 0.08 * _h)
      & (np.abs(mean[:, 0] - cx) < 1.0))
NOSE_TIP = mean[_m][np.argmax(mean[_m][:, 2])]
print("nose tip from geometry (cm):", np.round(NOSE_TIP, 3))

def region2(i, vert_idx):
    if i in FACE_OVAL:
        return "jaw_outline"
    if i in LEFT_EYE or i in RIGHT_EYE:
        return "eyes"
    if i in LEFT_BROW or i in RIGHT_BROW:
        return "brows"
    if i in LIPS:
        return "lips"
    if np.linalg.norm(mean[vert_idx] - NOSE_TIP) < 3.0:  # cm
        return "nose"
    return "face_other"

from collections import Counter
cov = Counter(region2(i, mapping[str(i)]["vertex"]) for i in range(468))
print("coverage by region:", dict(cov))
with open(os.path.join(BASE, "ict_landmark_map.json"), "w") as f:
    json.dump({"source_render": "ict_template_front.png",
               "model": "ICT-FaceKit Light (MIT)",
               "n_landmarks": 468, "mapped": len(mapping),
               "median_pixel_dist": round(float(np.median(dists)), 2),
               "p95_pixel_dist": round(float(np.percentile(dists, 95)), 2),
               "max_pixel_dist": round(float(dists.max()), 2),
               "coverage": dict(cov),
               "map": {k: {**v, "region": region2(int(k), v["vertex"])} for k, v in mapping.items()}}, f, indent=1)

ov = img.copy()
for (lx, ly) in lm_px.astype(int):
    cv2.circle(ov, (lx, ly), 2, (0, 255, 0), -1)
for v in mapping.values():
    i = v["vertex"]
    cv2.circle(ov, (int(px[i]), int(py[i])), 1, (0, 0, 255), -1)
cv2.imwrite(os.path.join(BASE, "ict_landmark_map_overlay.png"), ov)
print("wrote ict_landmark_map.json + ict_landmark_map_overlay.png")
