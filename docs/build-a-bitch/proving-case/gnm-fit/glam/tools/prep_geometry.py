"""GLAM layer geometry prep: lash ribbons + lip-plump offsets + UV position map.

Everything is built on the LANDED v2 fit (PR #131 params, eyeball placement
as in matched_camera_gate_v2.place_eyeballs). Model units are metres.
Outputs (build/):
  lashes.npz        ribbon verts (render space) + tris + per-vertex shade
  lashes.glb        the same ribbons as a standalone toggleable GLB asset
  lip_plump_offsets.npz  model-vert indices + offsets (metres)
  uv_position.npz   1024x1024 UV-space 3D position map of the fitted head
                    (for the makeup painter) + validity mask
  anchors.json      3D anchor polylines (lid margins, brows, lips) + scales
"""
import sys, json, struct
sys.path.insert(0, '/home/hatch/workspace/_gnmfit-20261109/stage/docs/build-a-bitch/tools/gnm')
sys.path.insert(0, '/home/hatch/workspace/_gnmfit2-20261109/work')
import numpy as np
from matched_camera_gate import load_container, forward, barycentric_points
from matched_camera_gate_v2 import place_eyeballs, vertex_normals

C = '/home/hatch/workspace/_gnmfit-20261109/stage/docs/build-a-bitch/tools/gnm/assets/gnm_head_web.bin'
PARAMS = '/home/hatch/workspace/_gnmfit2-20261109/stage/docs/build-a-bitch/proving-case/gnm-fit/angel-fernandez-gnm-params-v2.json'
OUT = '/home/hatch/workspace/_gnmglam-20261109/work/build'

meta, S = load_container(C)
idv = json.load(open(PARAMS))['gnm']['identity']['coefficients']
template = forward(meta, S)
fitted = forward(meta, S, identity=idv)
placed, offsets_mm = place_eyeballs(fitted, template, S)
tris = S['triangles'].astype(np.int64)
normals = vertex_normals(placed, tris)
lm = barycentric_points(S, placed)
IOD = float(np.linalg.norm(lm[36:42].mean(0) - lm[42:48].mean(0)))
print('IOD m', IOD, 'eyeball offsets mm', offsets_mm)

# ---------------------------------------------------------------- anchors
def eye_parts(idxs):
    """Split a 6-point eye outline into corners/top/bottom from geometry."""
    P = lm[idxs]
    # corners: pair with max mutual distance
    best, pair = -1, None
    for i in range(6):
        for j in range(i + 1, 6):
            d = np.linalg.norm(P[i] - P[j])
            if d > best:
                best, pair = d, (i, j)
    c0, c1 = pair
    axis = P[c1] - P[c0]
    rest = [i for i in range(6) if i not in pair]
    # top = larger y than the corner line at same axis position
    top, bot = [], []
    for i in rest:
        t = ((P[i] - P[c0]) @ axis) / (axis @ axis)
        line_pt = P[c0] + t * axis
        (top if P[i][1] > line_pt[1] else bot).append(i)
    top.sort(key=lambda i: (P[i] - P[c0]) @ axis)
    bot.sort(key=lambda i: (P[i] - P[c0]) @ axis)
    # outer corner = farther from nose midline (x distance from head centre)
    centre = lm[27]
    outer, inner = (c0, c1) if abs(P[c0][0] - centre[0]) > abs(P[c1][0] - centre[0]) else (c1, c0)
    return dict(outer=idxs[outer], inner=idxs[inner],
                top=[idxs[i] for i in top], bot=[idxs[i] for i in bot])

eyes = {'R': eye_parts(list(range(36, 42))), 'L': eye_parts(list(range(42, 48)))}
for s, e in eyes.items():
    print(s, e)

def catmull(P, n_per=8):
    P = np.asarray(P, float)
    ext = np.vstack([P[0] + (P[0] - P[1]), P, P[-1] + (P[-1] - P[-2])])
    out = []
    for i in range(len(P) - 1):
        p0, p1, p2, p3 = ext[i], ext[i + 1], ext[i + 2], ext[i + 3]
        for t in np.linspace(0, 1, n_per, endpoint=False):
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t**2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t**3))
    out.append(P[-1])
    return np.array(out)

def nearest_normal(pt):
    i = int(np.argmin(((placed - pt) ** 2).sum(1)))
    return normals[i], i

# ---------------------------------------------------------------- lashes
def build_lash(side, upper=True):
    e = eyes[side]
    if upper:
        idxs = [e['outer']] + e['top'][::-1] + [e['inner']] if (lm[e['top'][0]][0] - lm[e['outer']][0]) * (lm[e['inner']][0] - lm[e['outer']][0]) < 0 else [e['outer']] + e['top'] + [e['inner']]
        # order outer -> inner along the top
        pts = [lm[e['outer']]] + [lm[i] for i in e['top']] + [lm[e['inner']]]
        # ensure sorted outer->inner by axis projection
        ax = lm[e['inner']] - lm[e['outer']]
        pts = sorted(pts, key=lambda p: (p - lm[e['outer']]) @ ax)
        curve = catmull(np.array(pts), 16)
        aperture = float(np.linalg.norm(np.mean([lm[i] for i in e['top']], 0) - np.mean([lm[i] for i in e['bot']], 0)))
        max_len = 0.40 * aperture          # band+fiber reach up the lid
        up_sign = 1.0
    else:
        pts = [lm[e['outer']]] + [lm[i] for i in e['bot']] + [lm[e['inner']]]
        ax = lm[e['inner']] - lm[e['outer']]
        pts = sorted(pts, key=lambda p: (p - lm[e['outer']]) @ ax)
        curve = catmull(np.array(pts), 16)
        aperture = float(np.linalg.norm(np.mean([lm[i] for i in e['top']], 0) - np.mean([lm[i] for i in e['bot']], 0)))
        max_len = 0.11 * aperture
        up_sign = -1.0
    # extend slightly past the outer corner (lash flare tail)
    tail_dir = curve[0] - curve[3]
    tail_dir = tail_dir / (np.linalg.norm(tail_dir) + 1e-12)
    tail = curve[0] + tail_dir * 0.10 * np.linalg.norm(lm[e['inner']] - lm[e['outer']])
    curve = np.vstack([tail, curve])
    verts, cols = [], []
    n = len(curve)
    for i, p in enumerate(curve):
        s = i / (n - 1)                    # 0 at outer tail, 1 at inner corner
        nrm, _ = nearest_normal(p)
        tang = curve[min(i + 1, n - 1)] - curve[max(i - 1, 0)]
        tang = tang / (np.linalg.norm(tang) + 1e-12)
        d = np.cross(tang, nrm)
        d = d / (np.linalg.norm(d) + 1e-12)
        if d[1] * up_sign < 0:
            d = -d
        prof = (np.sin(np.pi * np.clip(1 - s, 0, 1)) ** 0.65) if upper else (np.sin(np.pi * np.clip(1 - s, 0, 1)) ** 0.8)
        ripple = 1 + 0.035 * np.sin(s * 46.0)
        L = max_len * max(prof, 0.05) * ripple
        base = p + nrm * 0.00055
        mid = base + d * (L * 0.52) + nrm * 0.00105
        tip = base + d * L + nrm * (0.00155 if upper else 0.00095)
        verts += [base, mid, tip]
        shade = 0.05 if upper else 0.10
        cols += [shade, shade, min(shade + 0.05, 1.0)]
    verts = np.array(verts)
    tris_out = []
    for i in range(n - 1):
        a, b = i * 3, (i + 1) * 3
        tris_out += [[a, b, a + 1], [b, b + 1, a + 1], [a + 1, b + 1, a + 2], [b + 1, b + 2, a + 2]]
    return verts, np.array(tris_out), np.array(cols)

all_v, all_t, all_c = [], [], []
voff = 0
lash_meta = {}
for side in ('R', 'L'):
    for upper in (True, False):
        v, t, c = build_lash(side, upper)
        all_v.append(v); all_t.append(t + voff); all_c.append(c)
        lash_meta[f'{side}_{"upper" if upper else "lower"}'] = {'verts': len(v), 'tris': len(t)}
        voff += len(v)
LV = np.vstack(all_v); LT = np.vstack(all_t); LC = np.concatenate(all_c)
np.savez(f'{OUT}/lashes.npz', verts=LV.astype(np.float32), tris=LT.astype(np.int64), shade=LC.astype(np.float32))
print('lashes:', LV.shape, LT.shape, lash_meta)

# GLB export (positions + indices, one dark material, double-sided)
def write_glb(path, verts, tris):
    pos = verts.astype(np.float32)
    idx = tris.astype(np.uint32).ravel()
    binbuf = pos.tobytes() + idx.tobytes()
    pad = (4 - len(binbuf) % 4) % 4
    binbuf += b'\x00' * pad
    gltf = {
        'asset': {'version': '2.0', 'generator': 'glam-layer prep_geometry.py'},
        'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': [{'mesh': 0, 'name': 'glam_lashes'}],
        'meshes': [{'name': 'glam_lashes', 'primitives': [{'attributes': {'POSITION': 0}, 'indices': 1, 'material': 0, 'mode': 4}]}],
        'materials': [{'name': 'lash_dark', 'pbrMetallicRoughness': {'baseColorFactor': [0.05, 0.04, 0.04, 1.0], 'metallicFactor': 0.0, 'roughnessFactor': 0.9}, 'doubleSided': True}],
        'buffers': [{'byteLength': len(binbuf)}],
        'bufferViews': [
            {'buffer': 0, 'byteOffset': 0, 'byteLength': pos.nbytes, 'target': 34962},
            {'buffer': 0, 'byteOffset': pos.nbytes, 'byteLength': idx.nbytes, 'target': 34963}],
        'accessors': [
            {'bufferView': 0, 'componentType': 5126, 'count': len(pos), 'type': 'VEC3',
             'min': pos.min(0).tolist(), 'max': pos.max(0).tolist()},
            {'bufferView': 1, 'componentType': 5125, 'count': len(idx), 'type': 'SCALAR'}],
    }
    js = json.dumps(gltf).encode()
    js += b' ' * ((4 - len(js) % 4) % 4)
    with open(path, 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(binbuf)))
        f.write(struct.pack('<II', len(js), 0x4E4F534A)); f.write(js)
        f.write(struct.pack('<II', len(binbuf), 0x004E4942)); f.write(binbuf)
write_glb(f'{OUT}/lashes.glb', LV, LT)
print('wrote lashes.glb')

# ---------------------------------------------------------------- lip plump
# Presentation delta (see GLAM.md): vermilion +0.020 IOD total
# (upper +0.008 / lower +0.012), forward projection 0.8 mm.
lip_lm = lm[48:68]
centre = lm[60:68].mean(0)
cornerL, cornerR = lm[48], lm[54]
d2 = ((placed[:, None, :] - lip_lm[None, :, :]) ** 2).sum(-1)
dmin = np.sqrt(d2.min(1))
mat = S['material_id'].astype(int).ravel()
region = (dmin < 0.013) & (mat == 0)
idxs = np.where(region)[0]
off = np.zeros((len(idxs), 3))
d_up, d_lo, d_proj = 0.008 * IOD, 0.012 * IOD, 0.0008
for k, vi in enumerate(idxs):
    p = placed[vi]
    fall = max(0.0, 1.0 - dmin[vi] / 0.013) ** 1.5
    dy = p[1] - centre[1]
    exp_h = (d_up if dy > 0 else d_lo) * fall * min(abs(dy) / (0.35 * (d_up + d_lo) + 1e-9), 1.0)
    off[k] = normals[vi] * (d_proj * fall) + np.array([0.0, np.sign(dy) * exp_h, 0.0])
np.savez(f'{OUT}/lip_plump_offsets.npz', indices=idxs.astype(np.int32), offsets=off.astype(np.float32))
print('lip plump: verts', len(idxs), 'max |off| mm', float(np.abs(off).max() * 1000))

# verify: vermilion height after offsets (landmark recomputation on displaced anchors is
# approximate -- instead measure displaced lip-landmark vertex neighbourhood)
lm_after = lm.copy()
for k, vi in enumerate(idxs):
    pass  # landmarks are barycentric; recompute properly below
placed_p = placed.copy(); placed_p[idxs] += off
lm_p = barycentric_points(S, placed_p)
def verm(l):
    up = np.linalg.norm(l[51] - l[62]) / IOD; lo = np.linalg.norm(l[66] - l[57]) / IOD
    return up, lo
print('vermilion before (IOD):', np.round(verm(lm), 3), 'after plump:', np.round(verm(lm_p), 3))

# ---------------------------------------------------------------- UV position map
uv_src = S['uv_source'].astype(np.int64)
uvs = S['vertex_uvs'].astype(np.float64)
uv_tris = S['uv_triangles'].astype(np.int64)
verts_r = placed[uv_src]
H = W = 1024
posmap = np.zeros((H, W, 3), np.float32)
valid = np.zeros((H, W), bool)
uvpx = np.stack([uvs[:, 0] * (W - 1), (1 - uvs[:, 1]) * (H - 1)], 1)
for t in uv_tris:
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
np.savez_compressed(f'{OUT}/uv_position.npz', pos=posmap, valid=valid)
print('uv position map: valid texels', int(valid.sum()))

anchors = {
    'iod_m': IOD,
    'eyes': {s: {k: (lm[v].tolist() if not isinstance(v, list) else [lm[i].tolist() for i in v]) for k, v in e.items()} for s, e in eyes.items()},
    'brows': {'R': [lm[i].tolist() for i in range(17, 22)], 'L': [lm[i].tolist() for i in range(22, 27)]},
    'lips_outer': [lm[i].tolist() for i in range(48, 60)],
    'lips_inner': [lm[i].tolist() for i in range(60, 68)],
    'lip_centre': centre.tolist(),
}
json.dump(anchors, open(f'{OUT}/anchors.json', 'w'), indent=1)
print('anchors written')
