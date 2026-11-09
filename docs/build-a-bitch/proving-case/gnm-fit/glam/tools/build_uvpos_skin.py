"""Rebuild the UV position map from SKIN triangles only (tri_mat == 0).

The first version rasterised all 35,324 uv triangles; GNM's non-skin UV
islands (eyeballs, mouth interior) overlap the skin atlas and overwrote
skin texels with foreign 3D positions, so the painter laid liner colour
on jaw texels. Skin-only rasterisation removes the contested texels.
"""
import sys, json
sys.path.insert(0, '/home/hatch/workspace/_gnmfit-20261109/stage/docs/build-a-bitch/tools/gnm')
sys.path.insert(0, '/home/hatch/workspace/_gnmfit2-20261109/work')
import numpy as np
from matched_camera_gate import load_container, forward
from matched_camera_gate_v2 import place_eyeballs

C = '/home/hatch/workspace/_gnmfit-20261109/stage/docs/build-a-bitch/tools/gnm/assets/gnm_head_web.bin'
PARAMS = '/home/hatch/workspace/_gnmfit2-20261109/stage/docs/build-a-bitch/proving-case/gnm-fit/angel-fernandez-gnm-params-v2.json'
meta, S = load_container(C)
idv = json.load(open(PARAMS))['gnm']['identity']['coefficients']
template = forward(meta, S)
fitted = forward(meta, S, identity=idv)
placed, _ = place_eyeballs(fitted, template, S)
uv_src = S['uv_source'].astype(np.int64)
uvs = S['vertex_uvs'].astype(np.float64)
uv_tris = S['uv_triangles'].astype(np.int64)
mat_model = S['material_id'].astype(int).ravel()
tri_mat = mat_model[uv_src[uv_tris[:, 0]]]
verts_r = placed[uv_src]
H = W = 1024
posmap = np.zeros((H, W, 3), np.float32)
valid = np.zeros((H, W), bool)
pmin = np.full((H, W, 3), 1e9, np.float32)
pmax = np.full((H, W, 3), -1e9, np.float32)
uvpx = np.stack([uvs[:, 0] * (W - 1), uvs[:, 1] * (H - 1)], 1)
n_skin = 0
for ti, t in enumerate(uv_tris):
    if tri_mat[ti] != 0:
        continue
    n_skin += 1
    pts = uvpx[t]
    minx, maxx = max(int(np.floor(pts[:, 0].min())), 0), min(int(np.ceil(pts[:, 0].max())), W - 1)
    miny, maxy = max(int(np.floor(pts[:, 1].min())), 0), min(int(np.ceil(pts[:, 1].max())), H - 1)
    if minx > maxx or miny > maxy: continue
    (x0, y0), (x1, y1), (x2, y2) = pts
    den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
    if abs(den) < 1e-12: continue
    xs, ys = np.meshgrid(np.arange(minx, maxx + 1), np.arange(miny, maxy + 1))
    w0 = ((y1 - y2) * (xs - x2) + (x2 - x1) * (ys - y2)) / den
    w1 = ((y2 - y0) * (xs - x2) + (x0 - x2) * (ys - y2)) / den
    w2 = 1 - w0 - w1
    ins = (w0 >= -0.001) & (w1 >= -0.001) & (w2 >= -0.001)
    if not ins.any(): continue
    P = (w0[..., None] * verts_r[t[0]] + w1[..., None] * verts_r[t[1]] + w2[..., None] * verts_r[t[2]])
    sub = posmap[miny:maxy + 1, minx:maxx + 1]
    sub[ins] = P[ins]
    valid[miny:maxy + 1, minx:maxx + 1][ins] = True
    mn = pmin[miny:maxy + 1, minx:maxx + 1]
    mx = pmax[miny:maxy + 1, minx:maxx + 1]
    mn[ins] = np.minimum(mn[ins], P[ins])
    mx[ins] = np.maximum(mx[ins], P[ins])
spread = np.linalg.norm(np.where(valid[..., None], pmax - pmin, 0.0), axis=-1)
np.savez_compressed('/home/hatch/workspace/_gnmglam-20261109/work/build/uv_position.npz', pos=posmap, valid=valid, spread=spread.astype(np.float32))
print('skin tris:', n_skin, 'valid texels:', int(valid.sum()), 'contested (>2.5mm):', int((spread > 0.0025).sum()))
