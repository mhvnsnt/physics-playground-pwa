"""Build the true front-view outer silhouette of the Kimiko template.

Method: rasterise all projected triangles into a mask (cv2.fillPoly),
take the largest external contour (cv2.findContours RETR_EXTERNAL) — this
is the outer outline only; eye-socket / mouth / neck-cut interior
boundaries are excluded by construction. Map each contour point to its
nearest template vertex in 2D px. Also re-run MediaPipe on the template
render to get the render landmark px positions (for honest pixel_dist).
"""
import json, numpy as np, os, cv2
BASE = os.path.expanduser("~/workspace/likeness-pilot1")
b = np.load(f"{BASE}/basis/basis.npz")
V = b["mean"].astype(float).reshape(-1, 3); F = b["faces"]
cam = json.load(open(f"{BASE}/basis/template_cam.json"))
cx, cy, cz = cam["centre"]; ortho = cam["ortho_scale"]; Wd, Hd = cam["res"]
S = 4  # supersample factor for the raster
W, H = Wd*S, Hd*S
px = ((V[:, 0]-cx)/ortho*W + W/2).astype(np.int32)
py = (H/2 - (V[:, 2]-cz)/ortho*H).astype(np.int32)
mask = np.zeros((H, W), dtype=np.uint8)
tris = np.stack([px[F[:, 0]], py[F[:, 0]], px[F[:, 1]], py[F[:, 1]],
                 px[F[:, 2]], py[F[:, 2]]], axis=1).reshape(-1, 3, 2)
# fillPoly in chunks to bound memory
for i in range(0, len(tris), 5000):
    cv2.fillPoly(mask, [t.reshape(-1, 1, 2) for t in tris[i:i+5000]], 1)
cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
cnts = sorted(cnts, key=cv2.contourArea, reverse=True)
print("external contours:", len(cnts), " largest area:", cv2.contourArea(cnts[0]),
      " 2nd:", cv2.contourArea(cnts[1]) if len(cnts) > 1 else None)
cnt = cnts[0][:, 0, :].astype(float) / S  # (N,2) in 480px coords, ordered loop
print("contour points:", len(cnt), " x range %.1f..%.1f  y range %.1f..%.1f" % (
    cnt[:, 0].min(), cnt[:, 0].max(), cnt[:, 1].min(), cnt[:, 1].max()))
# contour in template units: x -> world x, y -> world z
cnt_x = (cnt[:, 0]-Wd/2)/Wd*ortho + cx
cnt_z = cz - (cnt[:, 1]-Hd/2)/Hd*ortho
# nearest template vertex to each contour point (2D px)
Vpx = np.stack([(V[:, 0]-cx)/ortho*Wd + Wd/2, Hd/2-(V[:, 2]-cz)/ortho*Hd], axis=1)
# chunked nearest search
nearest = np.empty(len(cnt), dtype=int)
for i in range(0, len(cnt), 2000):
    d = ((Vpx[None, :, :] - cnt[i:i+2000, None, :])**2).sum(-1)
    nearest[i:i+2000] = d.argmin(1)
dmin = np.linalg.norm(Vpx[nearest]-cnt, axis=1)
print("contour->nearest-vert dist px: median %.2f p95 %.2f max %.2f" % (
    np.median(dmin), np.percentile(dmin, 95), dmin.max()))
np.savez(os.path.expanduser("~/workspace/likeness-pilot1/diag/silhouette_contour.npz"),
         cnt_px=cnt, cnt_x=cnt_x, cnt_z=cnt_z, nearest_vert=nearest,
         nearest_dist_px=dmin)
# MediaPipe landmarks on the template render (same call as map_landmarks.py)
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision as mp_vision
base = mp_python.BaseOptions(model_asset_path="/home/hatch/workspace/video-mocap/face-mocap/face_landmarker.task")
opts = mp_vision.FaceLandmarkerOptions(base_options=base, running_mode=mp_vision.RunningMode.IMAGE,
                                       num_faces=1, min_face_detection_confidence=0.3)
lm = mp_vision.FaceLandmarker.create_from_options(opts)
img = cv2.imread(os.path.join(BASE, "basis/template_front.png"))
rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
res = lm.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb))
pts = np.array([[p.x, p.y, p.z] for p in res.face_landmarks[0][:468]])
lm_px = pts[:, :2]*np.array([Wd, Hd])
print("render MediaPipe landmarks: x %.1f..%.1f y %.1f..%.1f" % (
    lm_px[:, 0].min(), lm_px[:, 0].max(), lm_px[:, 1].min(), lm_px[:, 1].max()))
jaw = [10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365,
       379, 378, 400, 377, 152, 148, 176, 149, 150, 136, 172, 58, 132, 93,
       234, 127, 162, 21, 54, 103, 67, 109]
for i in jaw:
    print(f"  render lm {i:3d} at ({lm_px[i,0]:6.1f},{lm_px[i,1]:6.1f})")
np.save(os.path.expanduser("~/workspace/likeness-pilot1/diag/render_lm_px.npy"), lm_px)
