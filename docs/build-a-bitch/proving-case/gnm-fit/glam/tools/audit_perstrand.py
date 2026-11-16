"""PER-STRAND FLUSH AUDIT — every root, both rows (owner addendum
2026-11-10 ~06:37 CST: medians hide the defect; distributions only).

For each strand root (ring-0 centre):
  d = 3D distance to the fitted lid-margin curve of its row
      (upper: 'top' arc; lower: 'bot' arc — builder construction).
  decomposition at the nearest curve sample: off_n (along the
  oriented mesh normal), off_b (in-surface, off-lid direction),
  off_t (along the margin tangent).
Classification (stated thresholds):
  FLUSH  : d <= 0.15 mm — on the line (curve discretisation ~0.1 mm
           + projection residual class).
  OFF    : d > 0.15 mm. Sub-bands: 0.15-0.30 / 0.30-0.60 / > 0.60.
Outputs per row per eye: full per-root table (station, row/clump,
d, off_n/off_b/off_t), counts per band, worst 10 named.
Usage: python3 audit_perstrand.py <npz> <tag> <v6|v7>
(v7 layout = v6 layout: uppers 2450/eye with lowers interleaved.)
"""
import sys, json
sys.path.insert(0, '/home/hatch/workspace/_gnmfit-20261109/stage/docs/build-a-bitch/tools/gnm')
sys.path.insert(0, '/home/hatch/workspace/_gnmfit2-20261109/work')
sys.path.insert(0, '/home/hatch/workspace/_gnmglam-20261109/work/build')
sys.path.insert(0, '/home/hatch/workspace/_gnmglam-20261109/work/lashseat')
import numpy as np
from matched_camera_gate import load_container, forward, barycentric_points
from matched_camera_gate_v2 import place_eyeballs, vertex_normals

NPZ, TAG, LAYOUT = sys.argv[1], sys.argv[2], sys.argv[3]
OUTD = '/home/hatch/workspace/_gnmglam-20261109/work/lashseat'
C = '/home/hatch/workspace/_gnmfit-20261109/stage/docs/build-a-bitch/tools/gnm/assets/gnm_head_web.bin'
P3 = '/home/hatch/workspace/_gnmcomposite-20261109/repo/docs/build-a-bitch/proving-case/gnm-fit/angel-fernandez-gnm-params-v3.json'
FLUSH_MM = 0.15

meta, S = load_container(C)
idv = json.load(open(P3))['gnm']['identity']['coefficients']
template = forward(meta, S)
fitted = forward(meta, S, identity=idv)
placed, _off = place_eyeballs(fitted, template, S)
normals = vertex_normals(placed, S['triangles'].astype(np.int64))
lm = barycentric_points(S, placed)
tris_all = S['triangles'].astype(np.int64)
comp = S['component_id'].astype(int).ravel()
skin_tris = tris_all[(comp[tris_all] == 0).all(1)]
ball_tris = {1: tris_all[(comp[tris_all] == 1).all(1)], 2: tris_all[(comp[tris_all] == 2).all(1)]}


def nearest_on_mesh(P, V, tri_idx):
    A = V[tri_idx[:, 0]]; B = V[tri_idx[:, 1]]; Cc = V[tri_idx[:, 2]]
    AB, AC = B - A, Cc - A
    d00 = np.einsum('ij,ij->i', AB, AB); d01 = np.einsum('ij,ij->i', AB, AC)
    d11 = np.einsum('ij,ij->i', AC, AC)
    den = d00 * d11 - d01 * d01
    den = np.where(den == 0, 1e-30, den)
    best_d = np.full(len(P), 1e18); best_p = np.zeros_like(P)
    best_t = np.zeros(len(P), int); best_b = np.zeros((len(P), 3))
    for i, p in enumerate(P):
        AP = p - A
        d20 = np.einsum('ij,ij->i', AP, AB); d21 = np.einsum('ij,ij->i', AP, AC)
        v = np.clip((d11 * d20 - d01 * d21) / den, 0, 1)
        w = np.clip((d00 * d21 - d01 * d20) / den, 0, 1 - v)
        cand = A + AB * v[:, None] + AC * w[:, None]
        ddv = np.linalg.norm(cand - p, axis=1)
        k = int(np.argmin(ddv))
        best_d[i] = ddv[k]; best_p[i] = cand[k]; best_t[i] = k
        best_b[i] = (1 - v[k] - w[k], v[k], w[k])
    return best_p, best_d, best_t, best_b


def mesh_normals_at(tri_ids, bary, tri_idx):
    n = (normals[tri_idx[tri_ids, 0]] * bary[:, 0:1] +
         normals[tri_idx[tri_ids, 1]] * bary[:, 1:2] +
         normals[tri_idx[tri_ids, 2]] * bary[:, 2:3])
    return n / (np.linalg.norm(n, axis=1)[:, None] + 1e-15)


def eye_parts(idxs):
    P = lm[idxs]
    best, pair = -1, None
    for i in range(6):
        for j in range(i + 1, 6):
            d = np.linalg.norm(P[i] - P[j])
            if d > best:
                best, pair = d, (i, j)
    c0, c1 = pair
    axis = P[c1] - P[c0]
    rest = [i for i in range(6) if i not in pair]
    top, bot = [], []
    for i in rest:
        t = ((P[i] - P[c0]) @ axis) / (axis @ axis)
        line_pt = P[c0] + t * axis
        (top if P[i][1] > line_pt[1] else bot).append(i)
    top.sort(key=lambda i: (P[i] - P[c0]) @ axis)
    bot.sort(key=lambda i: (P[i] - P[c0]) @ axis)
    centre = lm[27]
    outer, inner = (c0, c1) if abs(P[c0][0] - centre[0]) > abs(P[c1][0] - centre[0]) else (c1, c0)
    return dict(outer=idxs[outer], inner=idxs[inner],
                top=[idxs[i] for i in top], bot=[idxs[i] for i in bot])


eyes = {'R': eye_parts(list(range(36, 42))), 'L': eye_parts(list(range(42, 48)))}


def catmull(P, n_per=8):
    P = np.asarray(P, float)
    ext = np.vstack([P[0] + (P[0] - P[1]), P, P[-1] + (P[-1] - P[-2])])
    out = []
    for i in range(len(P) - 1):
        p0, p1, p2, p3 = ext[i], ext[i + 1], ext[i + 2], ext[i + 3]
        for t in np.linspace(0, 1, n_per, endpoint=False):
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t**2
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t**3))
    out.append(P[-1])
    return np.array(out)


def margin_frame(side, arc):
    e = eyes[side]
    corner_o, corner_i = lm[e['outer']], lm[e['inner']]
    pts_all = [lm[e['outer']]] + [lm[i] for i in e[arc]] + [lm[e['inner']]]
    axv = corner_i - corner_o
    key = lambda P: float(((P - corner_o) @ axv) / (axv @ axv))
    raw = catmull(np.array(sorted(pts_all, key=key)), 24)
    proj, proj_d, proj_t, bary = nearest_on_mesh(raw, placed, skin_tris)
    nrm = mesh_normals_at(proj_t, bary, skin_tris)
    tan = np.zeros_like(proj)
    for k in range(len(proj)):
        a = proj[max(k - 2, 0)]; b = proj[min(k + 2, len(proj) - 1)]
        t = b - a
        tan[k] = t / (np.linalg.norm(t) + 1e-15)
    bctrs = {cid: placed[np.unique(bt.ravel())].mean(0) for cid, bt in ball_tris.items()}
    bc = min(bctrs.values(), key=lambda c: np.linalg.norm(c - proj.mean(0)))
    flip = np.einsum('ij,ij->i', nrm, proj - bc) < 0
    nrm = np.where(flip[:, None], -nrm, nrm)
    lat = (corner_i - corner_o); lat = lat / np.linalg.norm(lat)
    upw = np.array([0.0, 1.0, 0.0]); upw = upw - lat * (upw @ lat); upw /= np.linalg.norm(upw)
    bdir = np.cross(tan, nrm)
    bdir = bdir / (np.linalg.norm(bdir, axis=1)[:, None] + 1e-15)
    ref = upw * (1.0 if arc == 'top' else -1.0)
    flipb = np.einsum('ij,ij->i', bdir, np.broadcast_to(ref, bdir.shape)) < 0
    bdir = np.where(flipb[:, None], -bdir, bdir)
    return dict(curve=proj, normals=nrm, tangents=tan, bdir=bdir, proj_d=proj_d)


d = np.load(NPZ)
V = d['verts'].astype(np.float64)
# combined layout (v6 == v7): R upper 0:2450, R lower 2450:2658,
# L upper 2658:5108, L lower 5108:5316
BLOCKS = {'R': dict(upper=(0, 2450), lower=(2450, 2658)),
          'L': dict(upper=(2658, 5108), lower=(5108, 5316))}
report = {'asset': TAG, 'npz': NPZ, 'flush_threshold_mm': FLUSH_MM,
          'note': 'd = 3D distance ring-0 centre -> fitted margin curve '
                  '(nearest dense sample); bands: flush <=0.15, '
                  'off 0.15-0.30 / 0.30-0.60 / >0.60 mm'}


def audit_block(side, rowname, blk, fr):
    curve, N, T, B = fr['curve'], fr['normals'], fr['tangents'], fr['bdir']
    roots = []
    if rowname == 'upper':
        strands = [(s, r) for s in range(35) for r in range(7)]
        def root_of(s, r):
            base = s * 70 + r * 10
            return blk[base:base + 2].mean(0)
    else:
        strands = [(s, 0) for s in range(26)]
        def root_of(s, r):
            base = s * 8
            return blk[base:base + 2].mean(0)
    for (s, r) in strands:
        root = root_of(s, r)
        dc = np.linalg.norm(curve - root[None, :], axis=1)
        k = int(np.argmin(dc))
        off = root - curve[k]
        roots.append(dict(station=s, row=r, d_mm=round(float(dc[k] * 1000), 3),
                          off_n_mm=round(float(off @ N[k] * 1000), 3),
                          off_b_mm=round(float(off @ B[k] * 1000), 3),
                          off_t_mm=round(float(off @ T[k] * 1000), 3)))
    ds = np.array([x['d_mm'] for x in roots])
    bands = dict(flush=int((ds <= FLUSH_MM).sum()),
                 off_015_030=int(((ds > 0.15) & (ds <= 0.30)).sum()),
                 off_030_060=int(((ds > 0.30) & (ds <= 0.60)).sum()),
                 off_gt_060=int((ds > 0.60).sum()),
                 n=int(len(ds)))
    worst = sorted(roots, key=lambda x: -x['d_mm'])[:10]
    hist, edges = np.histogram(ds, bins=[0, 0.05, 0.10, 0.15, 0.20, 0.30, 0.40, 0.50, 0.60, 0.80, 1.0, 99])
    return dict(n=bands['n'], bands=bands,
                hist=dict(bins_mm=[float(x) for x in edges], counts=[int(x) for x in hist]),
                d_mm=dict(min=round(float(ds.min()), 3), max=round(float(ds.max()), 3)),
                worst10=worst, roots=roots)


for side in ('R', 'L'):
    fr_up = margin_frame(side, 'top')
    fr_lo = margin_frame(side, 'bot')
    a, b = BLOCKS[side]['upper']
    report[f'{side}_upper'] = audit_block(side, 'upper', V[a:b], fr_up)
    a, b = BLOCKS[side]['lower']
    report[f'{side}_lower'] = audit_block(side, 'lower', V[a:b], fr_lo)

json.dump(report, open(f'{OUTD}/perstrand_audit_{TAG}.json', 'w'), indent=1)
for side in ('R', 'L'):
    for row in ('upper', 'lower'):
        r = report[f'{side}_{row}']
        bd = r['bands']
        print(f"{side} {row}: n={bd['n']} flush={bd['flush']} | off 0.15-0.30: {bd['off_015_030']}, "
              f"0.30-0.60: {bd['off_030_060']}, >0.60: {bd['off_gt_060']} | d range "
              f"{r['d_mm']['min']}-{r['d_mm']['max']} mm")
        print(f"   worst10: {[(w['station'], w['row'], w['d_mm']) for w in r['worst10']]}")
print('wrote', f'{OUTD}/perstrand_audit_{TAG}.json')
