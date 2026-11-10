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


SLICES = {'v6': {'R': (0, 2450), 'L': (2658, 5108)},
          'v7': {'R': (0, 2450), 'L': (2658, 5108)},
          'v8': {'R': (0, 2450), 'L': (2658, 5108)}}
# =====================================================================
# COVERAGE AUDIT (v8, NEW) — band coverage per THIRD of the upper lid.
# The v7 per-strand audit counted ROOTS; it never measured how much
# of the band each third actually carries. Owner verdict on v7
# (~08:18 CST): the inner edge reads thinned out / half-empty.
#
# Per eye, uppers only (lid stations 0..26; wing 27..34 separately):
#   * strand count per third (outer s0-8 / centre s9-17 / inner
#     s18-26 — the profile instrument's bands),
#   * total + mean ribbon centreline length per third (mm),
#   * FRONTAL PROJECTED COVERAGE per third: tris projected onto the
#     eye's frontal plane (h = along lat, outer corner -> inner
#     corner; w = along the lat-orthogonalised world up), rasterised
#     at 0.1 mm; a h-column counts covered if any projected tri cell
#     lands in it; coverage = covered columns / columns in the
#     third's h-range (third ranges split at midpoints between the
#     thirds' extreme root h values, span padded by half a station
#     pitch at both corners). Geometric (alpha not weighted).
# Usage: python3 measure_coverage.py <npz> <tag> <v6|v7|v8>
# =====================================================================
d = np.load(NPZ)
V = d['verts'].astype(np.float64)
TALL = d['tris'].astype(np.int64)
report = {'asset': TAG, 'npz': NPZ, 'iris_d_mm': round(IRIS_D * 1000, 3),
          'instrument': 'per-third strand count / centreline length / '
                        'frontal projected coverage (0.1 mm raster, '
                        'column = covered if any projected tri cell)'}
BIN = 0.0001  # 0.1 mm in metres

for side in ('R', 'L'):
    fr = margin_frame(side)
    lat = fr['lat']
    up = np.array([0.0, 1.0, 0.0]); up = up - lat * (up @ lat)
    up = up / np.linalg.norm(up)
    org = fr['corner_o']
    a, b_ = SLICES[LAYOUT][side]
    blk = V[a:b_]
    tris = TALL[(TALL >= a).all(1) & (TALL < b_).all(1)] - a
    rib = {}
    for s in range(35):
        for r in range(7):
            base = s * 70 + r * 10
            cen = np.stack([blk[base + 2 * k: base + 2 * k + 2].mean(0) for k in range(5)])
            rib[(s, r)] = dict(root=cen[0], cen=cen,
                               length=float(np.linalg.norm(np.diff(cen, axis=0), axis=1).sum()))
    root_h = {s: float(np.mean([rib[(s, r)]['root'] for r in range(7)], 0) @ lat - org @ lat)
              for s in range(27)}
    hs = np.array([root_h[s] for s in range(27)])
    edge_lo = hs[0] - (hs[1] - hs[0]) / 2
    edge_hi = hs[26] + (hs[26] - hs[25]) / 2
    b1 = (hs[8] + hs[9]) / 2
    b2 = (hs[17] + hs[18]) / 2
    thirds = {'outer': (edge_lo, b1, range(0, 9)),
              'centre': (b1, b2, range(9, 18)),
              'inner': (b2, edge_hi, range(18, 27))}
    lid_tris = tris[(tris < 27 * 70).all(1)]
    P = blk[lid_tris]
    H = (P - org) @ lat; W = (P - org) @ up
    wlo, whi = W.min() - 0.001, W.max() + 0.001
    ncol = int(np.ceil((edge_hi - edge_lo) / BIN))
    nrow = int(np.ceil((whi - wlo) / BIN))
    covered = np.zeros((nrow, ncol), bool)
    heights = np.zeros(ncol)          # max tri top (w) per column
    tops = np.full(ncol, -1e9)
    for t in range(len(lid_tris)):
        cc = np.clip(((H[t].max() + H[t].min()) / 2 - edge_lo) / BIN, 0, ncol - 1).astype(int)
        tops[cc] = max(tops[cc], W[t].max())
    # baseline w per column: the LID line (margin curve) itself,
    # projected the same way — root w follows the stations' own
    # along-lid offsets, the margin is the anatomical zero
    curve_h = (fr['curve'] - org) @ lat
    curve_w = (fr['curve'] - org) @ up
    _o = np.argsort(curve_h)
    base_at = np.interp(edge_lo + (np.arange(ncol) + 0.5) * BIN,
                        curve_h[_o], curve_w[_o])
    for t in range(len(lid_tris)):
        hh = H[t]; ww = W[t]
        c0 = max(int((hh.min() - edge_lo) / BIN), 0); c1 = min(int((hh.max() - edge_lo) / BIN) + 1, ncol)
        r0 = max(int((ww.min() - wlo) / BIN), 0); r1 = min(int((ww.max() - wlo) / BIN) + 1, nrow)
        if c1 <= c0 or r1 <= r0:
            continue
        gx = edge_lo + (np.arange(c0, c1) + 0.5) * BIN
        gy = wlo + (np.arange(r0, r1) + 0.5) * BIN
        GX, GY = np.meshgrid(gx, gy)
        (x0, y0), (x1, y1), (x2, y2) = [(hh[i], ww[i]) for i in range(3)]
        den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(den) < 1e-30:
            continue
        l0 = ((y1 - y2) * (GX - x2) + (x2 - x1) * (GY - y2)) / den
        l1 = ((y2 - y0) * (GX - x2) + (x0 - x2) * (GY - y2)) / den
        l2 = 1 - l0 - l1
        inside = (l0 >= -1e-9) & (l1 >= -1e-9) & (l2 >= -1e-9)
        covered[r0:r1, c0:c1] |= inside
    row_w = (wlo + (np.arange(nrow) + 0.5) * BIN)[:, None]
    reach_grid = covered & (row_w >= (base_at[None, :] + 0.006))
    # TIP-REACH variant (the honest 'filled' read): coverage by a
    # third's OWN strands — columns where that third's ribbons reach
    # >= +6 mm over the margin. Strands leaning across third borders
    # (the centre band sweeping over the inner columns) do not count
    # toward a third they do not belong to.
    lid_tris_by_third = {}
    for _nm, (_lo, _hi, _st) in thirds.items():
        _ss = set(_st)
        lid_tris_by_third[_nm] = np.array([t for t in range(len(lid_tris))
                                           if int(lid_tris[t][0]) // 70 in _ss])
    rcol_covered = reach_grid.any(0)
    col_covered = covered.any(0)
    owncov = {}
    for _nm, _idxs in lid_tris_by_third.items():
        if len(_idxs) == 0:
            owncov[_nm] = np.zeros(ncol, bool); continue
        _P = blk[lid_tris[_idxs]]
        _H = (_P - org) @ lat; _W = (_P - org) @ up
        _mine = np.zeros(ncol, bool)
        for t in range(len(_idxs)):
            hh = _H[t]; ww = _W[t]
            c0 = max(int((hh.min() - edge_lo) / BIN), 0); c1 = min(int((hh.max() - edge_lo) / BIN) + 1, ncol)
            if c1 <= c0:
                continue
            gx = edge_lo + (np.arange(c0, c1) + 0.5) * BIN
            top = np.interp(gx, hh[np.argsort(hh)], ww[np.argsort(hh)]) if hh.max() > hh.min() else np.full(c1 - c0, ww.max())
            top = np.maximum(top, ww.max() - 0.0002)
            base_c = base_at[c0:c1]
            _mine[c0:c1] |= (top >= base_c + 0.006)
        owncov[_nm] = _mine
    # DENSITY-depth per column: projected length of a strand's shadow
    # at column x is ~ its length x sin(angle to the view ray); the
    # band's visual mass over a column is the covered HEIGHT there.
    # colmass[c] = covered height (mm) in column c; band mass per
    # third = mean colmass over the third's columns. This is the
    # number that separates a full third from a half-empty one when
    # strand counts are equal but lengths are not.
    colmass = covered.sum(0) * BIN * 1000.0
    side_rep = {}
    for name, (lo, hi, stations) in thirds.items():
        c_lo = max(int((lo - edge_lo) / BIN), 0); c_hi = min(int(np.ceil((hi - edge_lo) / BIN)), ncol)
        lens = np.array([rib[(s, r)]['length'] for s in stations for r in range(7)])
        side_rep[name] = dict(
            strands=int(len(lens)),
            total_length_mm=round(float(lens.sum() * 1000), 2),
            mean_length_mm=round(float(lens.mean() * 1000), 2),
            median_length_mm=round(float(np.median(lens) * 1000), 2),
            h_range_mm=[round(float(lo * 1000), 2), round(float(hi * 1000), 2)],
            coverage=round(float(col_covered[c_lo:c_hi].mean()), 3),
            coverage_at_6mm=round(float(rcol_covered[c_lo:c_hi].mean()), 3),
            own_coverage_at_6mm=round(float(owncov[name][c_lo:c_hi].mean()), 3),
            mean_colmass_mm=round(float(colmass[c_lo:c_hi].mean()), 2),
            total_mass_mm2=round(float(colmass[c_lo:c_hi].sum() * BIN * 1000.0), 2),
            proj_area_mm2=round(float(covered[:, c_lo:c_hi].sum() * (BIN * 1000) ** 2), 2))
    wlens = np.array([rib[(s, r)]['length'] for s in range(27, 35) for r in range(7)])
    side_rep['wing'] = dict(strands=int(len(wlens)),
                            total_length_mm=round(float(wlens.sum() * 1000), 2),
                            mean_length_mm=round(float(wlens.mean() * 1000), 2))
    side_rep['station_mean_len_mm'] = [round(float(np.mean([rib[(s, r)]['length'] for r in range(7)]) * 1000), 2)
                                       for s in range(27)]
    report[side] = side_rep
    print(side, {k: (v['strands'], v['total_length_mm'], v['mean_length_mm'], v.get('own_coverage_at_6mm'), v.get('mean_colmass_mm'))
                 for k, v in side_rep.items() if k != 'station_mean_len_mm'})
    print(side, 'station mean len mm:', side_rep['station_mean_len_mm'])

json.dump(report, open(f'{OUTD}/coverage_{TAG}.json', 'w'), indent=1)
print('wrote', f'{OUTD}/coverage_{TAG}.json')
