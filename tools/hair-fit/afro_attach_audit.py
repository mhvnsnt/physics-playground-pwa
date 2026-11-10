"""Hair-part attachment audit (2026-11-10): measure a hair part placed on a body the way WH's stage
places it (rigid head-joint delta), WITHOUT fitting or moving anything. Instruments (all bind pose):
  - skull half-extents (body verts above Neck+0.06 m) and hair-mass outer extent per direction from
    the skull bbox centre (verts within 40 mm of each axis ray);
  - cap rim (lowest 3% of cap verts per 15-degree azimuth sector) gap to nearest body vertex;
  - hair verts on the inner side of the nearest body vertex normal (within 50 mm) by zone.
Usage: python3 tools/hair-fit/afro_attach_audit.py body.glb hair.glb out.json
Body positions are taken at the file's default morph weights (AngelBody=1 for the Angel builds)."""
import sys, json, numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, __file__.rsplit('/', 1)[0]); from glbpy import G
body, hair = G(sys.argv[1]), G(sys.argv[2])
n = body.j['nodes'][body.idx['Parvati Mesh']]; m = body.j['meshes'][n['mesh']]
sk = body.j['skins'][n['skin']]; I = body.acc(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); K = body.world(sk['joints'][0]) @ I[0]
P, T, off = [], [], 0
for p in m['primitives']:
    X = body.acc(p['attributes']['POSITION'])
    for ti, t in enumerate(p.get('targets', [])):
        w = (m.get('weights') or [0] * 999)[ti]
        if w and 'POSITION' in t: X = X + w * body.acc(t['POSITION'])
    X = (K @ np.c_[X, np.ones(len(X))].T).T[:, :3]
    T.append(body.acc(p['indices']).astype(int).reshape(-1, 3) + off); off += len(X); P.append(X)
P, T = np.vstack(P), np.vstack(T)
fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); N = np.zeros_like(P)
for k in range(3): np.add.at(N, T[:, k], fn)
N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
hb = body.world(body.idx['Head'])[:3, 3]; ha = hair.world(hair.idx['head'])[:3, 3]; d = hb - ha
neckY = body.world(body.idx['Neck'])[:3, 3][1]
H = P[P[:, 1] > neckY + 0.06]; c = (H.max(0) + H.min(0)) / 2
hn = next(i for i, x in enumerate(hair.j['nodes']) if 'mesh' in x and 'skin' in x)
hs = hair.j['skins'][hair.j['nodes'][hn]['skin']]; HI = hair.acc(hs['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); HK = hair.world(hs['joints'][0]) @ HI[0]
prims = [(HK @ np.c_[X, np.ones(len(X))].T).T[:, :3] + d for X in (hair.acc(p['attributes']['POSITION']) for p in hair.j['meshes'][hair.j['nodes'][hn]['mesh']]['primitives'])]
cap, mass = min(prims, key=len), max(prims, key=len)
out = {'body': sys.argv[1], 'hair': sys.argv[2], 'placement_delta_m': d.round(4).tolist(), 'body_head_joint': hb.round(4).tolist(),
       'hair_head_joint_bind': ha.round(4).tolist(), 'skull_half_extents_mm': ((H.max(0) - H.min(0)) / 2 * 1000).round(1).tolist(), 'extent_mm': {}}
for k, v in {'front': [0, 0, 1], 'back': [0, 0, -1], 'left': [1, 0, 0], 'right': [-1, 0, 0], 'crown': [0, 1, 0]}.items():
    v = np.array(v, float); r = mass - c; pr = r @ v; sel = np.linalg.norm(r - np.outer(pr, v), axis=1) < 0.04
    out['extent_mm'][k] = {'hair_mass': round(float(pr[sel].max()) * 1000, 1), 'skull': round(float(((H - c) @ v).max()) * 1000, 1)}
tree = cKDTree(P)
az = np.degrees(np.arctan2(cap[:, 0] - c[0], cap[:, 2] - c[2])); rim = []
for a0 in range(-180, 180, 15):
    s = np.where((az >= a0) & (az < a0 + 15))[0]
    if len(s): rim += list(s[np.argsort(cap[s, 1])[:max(1, int(len(s) * 0.03))]])
dr, _ = tree.query(cap[rim]); out['cap_rim_gap_mm'] = {'n': len(rim), 'p50': round(float(np.percentile(dr, 50)) * 1000, 1), 'max': round(float(dr.max()) * 1000, 1)}
for nm, A in [('cap', cap), ('mass', mass)]:
    dist, ii = tree.query(A); sd = np.einsum('ij,ij->i', A - P[ii], N[ii]); ins = (sd < 0) & (dist < 0.05)
    z = np.where(A[:, 1] > neckY + 0.06, 'head', np.where(A[:, 1] > neckY - 0.06, 'neck', 'shoulder_chest'))
    out['inside_' + nm] = {'verts': len(A), 'inside': int(ins.sum()), **{q: int((ins & (z == q)).sum()) for q in ['head', 'neck', 'shoulder_chest']}}
json.dump(out, open(sys.argv[3], 'w'), indent=1); print(json.dumps(out))
