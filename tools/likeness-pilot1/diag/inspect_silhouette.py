"""Silhouette analysis of the Kimiko template (mean head)."""
import json, numpy as np, os
from collections import defaultdict
BASE = os.path.expanduser("~/workspace/likeness-pilot1")
b = np.load(f"{BASE}/basis/basis.npz")
V = b["mean"].astype(float).reshape(-1, 3); F = b["faces"]
lmap = json.load(open(f"{BASE}/basis/landmark_map.json"))["map"]
cam = json.load(open(f"{BASE}/basis/template_cam.json"))
cx, cy, cz = cam["centre"]; ortho = cam["ortho_scale"]; Wd, Hd = cam["res"]
def proj(v):
    return np.stack([(v[:, 0]-cx)/ortho*Wd + Wd/2,
                     Hd/2 - (v[:, 2]-cz)/ortho*Hd], axis=1)
P2 = proj(V)
# face normals
tri = V[F]
n = np.cross(tri[:, 1]-tri[:, 0], tri[:, 2]-tri[:, 0])
n = n / np.linalg.norm(n, axis=1, keepdims=True)
# camera at -Y looking +Y: view dir (from surface toward camera) = -Y
# front-facing: normal.y < 0 (normal points toward -Y, toward camera)
front = n[:, 1] < 0
# silhouette edges: edge shared by one front and one back face, or boundary edge
edge_faces = defaultdict(list)
for fi, f in enumerate(F):
    for a, bb in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0])):
        edge_faces[(min(a, bb), max(a, bb))].append(fi)
sil_edges = []
for e, fl in edge_faces.items():
    if len(fl) == 1:
        sil_edges.append(e)  # boundary
    elif front[fl[0]] != front[fl[1]]:
        sil_edges.append(e)
sil_verts = sorted(set(v for e in sil_edges for v in e))
print("silhouette edges:", len(sil_edges), " sil verts:", len(sil_verts),
      " total verts:", len(V), " boundary-ish edges:", sum(1 for fl in edge_faces.values() if len(fl) == 1))
# depth (y) of silhouette verts vs all verts
print("sil vert y: min %.4f max %.4f median %.4f" % (V[sil_verts, 1].min(), V[sil_verts, 1].max(), np.median(V[sil_verts, 1])))
print("all vert y: min %.4f max %.4f" % (V[:, 1].min(), V[:, 1].max()))
# frontmost y at chin height z~1.61 and forehead z~1.73
for z0 in (1.608, 1.63, 1.66, 1.70, 1.73, 1.76):
    sel = np.abs(V[:, 2]-z0) < 0.005
    print(f"z~{z0}: n={sel.sum()} frontmost y={V[sel,1].min():.4f} "
          f"x range at frontmost: {V[sel][V[sel,1].argmin(),0]:.4f}  "
          f"x range all: {V[sel,0].min():.4f}..{V[sel,0].max():.4f}")
# jaw mapped verts: are they silhouette verts? distance to nearest sil vert (2D px)
jaw = [i for i in range(468) if lmap[str(i)]["region"] == "jaw_outline"]
S2 = P2[sil_verts]
for i in jaw:
    v = lmap[str(i)]["vertex"]
    d = np.linalg.norm(S2 - P2[v], axis=1)
    print(f"lm {i:3d} vert {v:5d} on_sil={v in set(sil_verts)} "
          f"nearest_sil {d.min():6.2f}px (silvert {sil_verts[int(d.argmin())]}) "
          f"y={V[v,1]:+.4f} z={V[v,2]:.4f} x={V[v,0]:+.4f} pxdist={lmap[str(i)]['pixel_dist']:.2f}")
# also: nose tip lm 1 and eye corners for depth reference
for i in (1, 33, 263, 133, 362):
    v = lmap[str(i)]["vertex"]
    print(f"ref lm {i:3d} vert {v} y={V[v,1]:+.4f} z={V[v,2]:.4f} x={V[v,0]:+.4f} region={lmap[str(i)]['region']}")
np.savez(os.path.expanduser("~/workspace/likeness-pilot1/diag/silhouette.npz"),
         sil_edges=np.array(sil_edges), sil_verts=np.array(sil_verts))
