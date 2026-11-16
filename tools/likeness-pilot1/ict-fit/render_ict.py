"""Render the ICT-FaceKit neutral head (front, orthographic, flat-shaded)
for the MediaPipe landmark-mapping step. Pure numpy + cv2 — no Blender,
no lock needed. Saves ict_template_front.png + ict_template_cam.json
(centre/ortho/res) so the mapper can project ICT verts to the same pixels.
Framing mirrors the house-basis render_template.py: orthographic, centred
on the face bbox, ortho_scale = face height * 1.25.
ICT axes: X left-right, Y up, Z forward (nose toward +Z); camera sits at
+Z looking toward -Z. Image u = model x, v = model y (up).
"""
import numpy as np, cv2, json, os

BASE = os.path.dirname(os.path.abspath(__file__))
b = np.load(os.path.join(BASE, "ict_basis.npz"))
verts, faces = b["mean"].astype(np.float64), b["faces"]

# face area only for framing (verts 0:9409 = face; the full mesh includes
# teeth/eyes/neck which would pull the framing down)
face = verts[:9409]
c = (face.min(0) + face.max(0)) / 2
height = face.max(0)[1] - face.min(0)[1]
ortho = height * 1.25
W = H = 480
print("face bbox min", np.round(face.min(0), 3), "max", np.round(face.max(0), 3))
print("centre", np.round(c, 3), "height", round(float(height), 3), "ortho", round(float(ortho), 3))

# project all verts to pixels (orthographic)
px = (verts[:, 0] - c[0]) / ortho * W + W / 2
py = H / 2 - (verts[:, 1] - c[1]) / ortho * H
pz = verts[:, 2]  # depth: larger z = closer to camera (+Z)

# per-triangle Lambert shading: light from front-top-left
tri = verts[faces]  # (F,3,3)
e1 = tri[:, 1] - tri[:, 0]
e2 = tri[:, 2] - tri[:, 0]
nrm = np.cross(e1, e2)
nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-12
light = np.array([-0.35, 0.55, 0.75])
light /= np.linalg.norm(light)
lam = np.clip((nrm * light).sum(axis=1), 0, 1)
# skin tone * (0.35 ambient + 0.65 diffuse)
base = np.array([0.72, 0.48, 0.38])  # RGB
shade = 0.35 + 0.65 * lam
col = np.clip(base[None, :] * shade[:, None], 0, 1)
# BGR uint8 for cv2
col_bgr = (col[:, ::-1] * 255).astype(np.uint8)

# painter's algorithm: far-to-near by mean triangle depth (z)
depth = tri[:, :, 2].mean(axis=1)
order = np.argsort(depth)  # ascending z = far first
img = np.full((H, W, 3), (235, 235, 240), dtype=np.uint8)  # light grey bg
pts = np.stack([px, py], axis=1).astype(np.int32)
for i in order:
    tri_pts = pts[faces[i]]
    # skip triangles fully off-frame
    if (tri_pts[:, 0].max() < 0 or tri_pts[:, 0].min() >= W or
            tri_pts[:, 1].max() < 0 or tri_pts[:, 1].min() >= H):
        continue
    cv2.fillPoly(img, [tri_pts], color=tuple(int(x) for x in col_bgr[i]),
                 lineType=cv2.LINE_8)
out_png = os.path.join(BASE, "ict_template_front.png")
cv2.imwrite(out_png, img)
with open(os.path.join(BASE, "ict_template_cam.json"), "w") as f:
    json.dump({"centre": [float(x) for x in c], "height": float(height),
               "ortho_scale": float(ortho), "res": [W, H],
               "facing": "+Z (nose toward +Z, camera at +Z)",
               "units": "cm"}, f, indent=1)
print("wrote", out_png, "+ ict_template_cam.json")
