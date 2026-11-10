"""STEP-1 INSTRUMENT — glam UPPER strand profile + root flushness.

Measures, on any combined lash npz (layout v5 or v6):
  (a) PROFILE ANGLES per upper ribbon (lid stations, rows pooled):
      centreline c0..c4 (ring means); root frame from the FITTED
      lid-margin curve's nearest sample: t = margin tangent
      (outer->inner), n = oriented mesh normal (away from eyeball
      centre), b = t x n sign-checked toward the brow (in-surface
      off-lid direction). Segment heading h_j = c_{j+1}-c_j.
      theta_j = atan2(h_j.n, h_j.b) in degrees — the heading's tilt
      FORWARD from the lid surface tangent (b) toward the surface
      normal (n). Emergence = theta_0. Back-curve = theta_0 -
      theta_3 (positive = heading rotated back toward the surface
      along the strand). Aggregated per station band
      (outer s<=8 / centre 9..17 / inner s>=18) + wing separately.
  (b) ROOT FLUSHNESS: per-ribbon 3D distance from ring-0 centre to
      the fitted margin curve (nearest dense sample), decomposed
      into (n, b, t) offsets at that sample. Median/p90/max per eye
      and per band; worst stations named.
  (c) BALL CLEARANCE of all upper verts (signed distance to the
      eyeball component surface): non-root min, root min/counts.
  (d) WING tip extent (final_metrics instrument: ring-4 vert +8,
      extent along -lat from the outer corner / eye width).

Usage: python3 measure_upper_profile.py <npz_path> <tag> <v5|v6>
Writes upper_profile_<tag>.json next to this script.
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

meta, S = load_container(C)
idv = json.load(open(P3))['gnm']['identity']['coefficients']
template = forward(meta, S)
fitted = forward(meta, S, identity=idv)
placed, _off = place_eyeballs(fitted, template, S)
normals = vertex_normals(placed, S['triangles'].astype(np.int64))
lm = barycentric_points(S, placed)
lm_t = barycentric_points(S, template)
IOD = float(np.linalg.norm(lm[36:42].mean(0) - lm[42:48].mean(0)))
tris_all = S['triangles'].astype(np.int64)
comp = S['component_id'].astype(int).ravel()
skin_tris = tris_all[(comp[tris_all] == 0).all(1)]
ball_tris = {1: tris_all[(comp[tris_all] == 1).all(1)], 2: tris_all[(comp[tris_all] == 2).all(1)]}
mat = S['material_id'].astype(int).ravel()
uv_src = S['uv_source'].astype(np.int64)
render_verts = placed[uv_src]
rmat = mat[uv_src]
iris_pts = {}
for side_name, cx in (('R', lm_t[36:42].mean(0)), ('L', lm_t[42:48].mean(0))):
    sel = render_verts[rmat == 5]
    dd = np.linalg.norm(sel - cx, axis=1)
    iris_pts[side_name] = sel[dd < 0.02]
IRIS_D = float(np.mean([np.linalg.norm(p.max(0) - p.min(0)) for p in iris_pts.values()])) \
    if all(len(p) for p in iris_pts.values()) else 0.190 * IOD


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


def margin_frame(side):
    """Fitted UPPER lid-margin curve (v5/v6 builder method): landmarks
    densified, projected onto the fitted skin mesh; frames per sample:
    t (outer->inner), n (oriented away from ball centre), b = t x n
    sign-checked toward the brow point."""
    e = eyes[side]
    corner_o, corner_i = lm[e['outer']], lm[e['inner']]
    lat = corner_i - corner_o
    eye_w = float(np.linalg.norm(lat)); lat = lat / eye_w
    pts_all = [lm[e['outer']]] + [lm[i] for i in e['top']] + [lm[e['inner']]]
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
    brow_pt = np.mean([lm[i] for i in (range(17, 22) if side == 'R' else range(22, 27))], 0)
    bdir = np.cross(tan, nrm)
    bdir = bdir / (np.linalg.norm(bdir, axis=1)[:, None] + 1e-15)
    flipb = np.einsum('ij,ij->i', bdir, brow_pt[None, :] - proj) < 0
    bdir = np.where(flipb[:, None], -bdir, bdir)
    us = np.array([key(p) for p in raw])
    return dict(curve=proj, normals=nrm, tangents=tan, bdir=bdir, us=us,
                ball_ctr=bc, corner_o=corner_o, corner_i=corner_i,
                lat=lat, eye_w=eye_w, proj_d=proj_d)


def ball_for(fr):
    ctr = fr['curve'].mean(0)
    cands = {cid: float(np.linalg.norm(placed[bt].mean(1) - ctr, axis=1).min())
             for cid, bt in ball_tris.items()}
    return ball_tris[min(cands, key=cands.get)]


def signed_ball_dist(bt, P):
    near, dist, tid, _ = nearest_on_mesh(P, placed, bt)
    A = placed[bt[tid, 0]]; B = placed[bt[tid, 1]]; Cc = placed[bt[tid, 2]]
    n = np.cross(B - A, Cc - A)
    n = n / (np.linalg.norm(n, axis=1)[:, None] + 1e-15)
    ctr = placed[np.unique(bt.ravel())].mean(0)
    flip = np.einsum('ij,ij->i', n, near - ctr) < 0
    n = np.where(flip[:, None], -n, n)
    signed = np.where(np.einsum('ij,ij->i', P - near, n) < 0, -dist, dist)
    return signed


SLICES = {'v5': {'R': (0, 2450), 'L': (2600, 5050)},
          'v6': {'R': (0, 2450), 'L': (2658, 5108)},
          'v7': {'R': (0, 2450), 'L': (2658, 5108)}}
d = np.load(NPZ)
V = d['verts'].astype(np.float64)
report = {'asset': TAG, 'npz': NPZ, 'iris_d_mm': round(IRIS_D * 1000, 3),
          'instrument': 'theta = atan2(h.n, h.b) deg from lid surface tangent '
                        '(b, off-lid toward brow) toward surface normal (n); '
                        'frame at nearest fitted-margin sample to each root'}

for side in ('R', 'L'):
    fr = margin_frame(side)
    curve, N, T, B = fr['curve'], fr['normals'], fr['tangents'], fr['bdir']
    a, b_ = SLICES[LAYOUT][side]
    blk = V[a:b_]
    assert len(blk) == 2450, (side, len(blk))
    bt = ball_for(fr)
    ribbons = []  # per (station, row)
    for s in range(35):
        for r in range(7):
            base = s * 70 + r * 10
            cen = np.stack([blk[base + 2 * k: base + 2 * k + 2].mean(0) for k in range(5)])
            root = cen[0]
            dc = np.linalg.norm(curve - root[None, :], axis=1)
            k = int(np.argmin(dc))
            off = root - curve[k]
            H = np.diff(cen, axis=0)
            H = H / (np.linalg.norm(H, axis=1)[:, None] + 1e-15)
            th = np.degrees(np.arctan2(H @ N[k], H @ B[k]))
            oop = np.abs(H @ T[k])
            # world-frame companion: tilt from world-up toward the
            # eye's forward axis (interpretable where the local frame
            # spins, i.e. the canthus wrap)
            upw = np.array([0.0, 1.0, 0.0])
            upw = upw - fr['lat'] * (upw @ fr['lat']); upw = upw / np.linalg.norm(upw)
            fwdw = np.cross(fr['lat'], upw)
            if fwdw[2] < 0:
                fwdw = -fwdw
            thw = np.degrees(np.arctan2(H @ fwdw, H @ upw))
            ribbons.append(dict(station=s, row=r, u=s / 26.0, k=k,
                                root_dist_mm=float(dc[k] * 1000),
                                off_n_mm=float(off @ N[k] * 1000),
                                off_b_mm=float(off @ B[k] * 1000),
                                off_t_mm=float(off @ T[k] * 1000),
                                theta=[float(x) for x in th],
                                emergence=float(th[0]), tip=float(th[-1]),
                                backcurve=float(th[0] - th[-1]),
                                emergence_w=float(thw[0]), tip_w=float(thw[-1]),
                                backcurve_w=float(thw[0] - thw[-1]),
                                oop_max=float(oop.max()),
                                reach_mm=float(np.linalg.norm(np.diff(cen, axis=0), axis=1).sum() * 1000)))
    lid = [x for x in ribbons if x['station'] < 27]
    wing = [x for x in ribbons if x['station'] >= 27]

    def agg(rows, keys=('emergence', 'tip', 'backcurve', 'emergence_w', 'tip_w',
                        'backcurve_w', 'root_dist_mm', 'off_n_mm')):
        o = {}
        for key_ in keys:
            v = np.array([x[key_] for x in rows])
            o[key_] = dict(med=round(float(np.median(v)), 2), p10=round(float(np.percentile(v, 10)), 2),
                           p90=round(float(np.percentile(v, 90)), 2),
                           min=round(float(v.min()), 2), max=round(float(v.max()), 2))
        return o

    bands = {}
    for name, sel in (('outer', lambda s: s <= 8), ('centre', lambda s: 9 <= s <= 17),
                      ('inner', lambda s: s >= 18)):
        rows = [x for x in lid if sel(x['station'])]
        bands[name] = agg(rows)
    worst = sorted(lid, key=lambda x: -x['root_dist_mm'])[:8]
    # ball clearance: all upper verts; ring-0 verts = local idx % 10 < 2
    signed = signed_ball_dist(bt, blk)
    ring0 = (np.arange(len(blk)) % 10) < 2
    # wing tip extent (final_metrics instrument)
    wtips = np.array([blk[s * 70 + r * 10 + 8] for s in range(27, 35) for r in range(7)])
    rel_w = wtips - fr['corner_o']
    wing_ext = float(-(rel_w @ fr['lat']).min()) / fr['eye_w']
    report[side] = dict(
        eye_w_mm=round(fr['eye_w'] * 1000, 3),
        bands=bands,
        all_lid=agg(lid),
        wing=dict(n=len(wing), angles=agg(wing, ('emergence', 'tip', 'backcurve')),
                  tip_extent_ew=round(wing_ext, 3)),
        root_flush=dict(
            dist_mm=dict(med=round(float(np.median([x['root_dist_mm'] for x in lid])), 3),
                         p90=round(float(np.percentile([x['root_dist_mm'] for x in lid], 90)), 3),
                         max=round(float(np.max([x['root_dist_mm'] for x in lid])), 3)),
            worst_stations=[dict(station=x['station'], row=x['row'],
                                 dist_mm=round(x['root_dist_mm'], 3),
                                 off_n_mm=round(x['off_n_mm'], 3),
                                 off_b_mm=round(x['off_b_mm'], 3)) for x in worst]),
        ball_clearance_mm=dict(
            nonroot_min=round(float(signed[~ring0].min()) * 1000, 3),
            root_min=round(float(signed[ring0].min()) * 1000, 3),
            roots_inside=int((signed[ring0] < 0).sum()),
            nonroot_inside=int((signed[~ring0] < 0).sum())))

json.dump(report, open(f'{OUTD}/upper_profile_{TAG}.json', 'w'), indent=1)
for side in ('R', 'L'):
    r = report[side]
    print(f"== {side} (eye_w {r['eye_w_mm']} mm) ==")
    for bn, bd in r['bands'].items():
        print(f"  {bn:6s} emergence med {bd['emergence']['med']:7.2f} (p10 {bd['emergence']['p10']:.2f} "
              f"p90 {bd['emergence']['p90']:.2f}) | tip med {bd['tip']['med']:7.2f} | "
              f"backcurve med {bd['backcurve']['med']:7.2f} (p10 {bd['backcurve']['p10']:.2f} "
              f"p90 {bd['backcurve']['p90']:.2f})")
    print(f"  root flush dist mm: med {r['root_flush']['dist_mm']['med']} p90 "
          f"{r['root_flush']['dist_mm']['p90']} max {r['root_flush']['dist_mm']['max']}")
    print(f"  worst root stations: {[(w['station'], round(w['dist_mm'],2)) for w in r['root_flush']['worst_stations']]}")
    print(f"  ball: nonroot min {r['ball_clearance_mm']['nonroot_min']} mm, root min "
          f"{r['ball_clearance_mm']['root_min']} mm, roots inside {r['ball_clearance_mm']['roots_inside']}, "
          f"nonroot inside {r['ball_clearance_mm']['nonroot_inside']}")
    print(f"  wing: tip extent {r['wing']['tip_extent_ew']} ew, emergence med "
          f"{r['wing']['angles']['emergence']['med']}, backcurve med {r['wing']['angles']['backcurve']['med']}")
print('wrote', f'{OUTD}/upper_profile_{TAG}.json')
