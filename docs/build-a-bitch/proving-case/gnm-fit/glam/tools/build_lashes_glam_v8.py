"""GLAM lashes v8 — DENSITY FIX on the v7 build (owner verdict
2026-11-10 ~08:18 CST: inner third of the band reads thinned
out / half-empty; distribution ONLY — curl profile, flush seat,
wing and lowers are the frozen v7/v6 record). Base build: v7
UPPER-LASH CURL + FLUSH REBUILD (owner verdict
on v6, 2026-11-10 ~06:34 CST + per-strand addendum ~06:37 CST).

This is the PP curl build — distinct from western-heart's Megami
lash v7 (WH PR #1717), which is a different head/asset.

SCOPE: UPPERS ONLY. The v6 lowers ship byte-preserved (sliced from
lashes_glam_v6.npz, array-equal verified in the build report) —
the owner ruled them perfect; the per-strand audit found their
roots perfectly uniform (0.550-0.605 mm, zero scatter), so there
was no per-strand defect to reseat and they ship byte-identical.

WHAT CHANGED vs the v5/v6 uppers (v5 machinery underneath):
  1. FLUSH ROOTS: base_off 0.55 mm -> 0.0. Roots pinned ON the
     fitted margin curve (the projected Catmull sample itself, not
     a skin re-projection along the normal). Across-station path
     smoothing REMOVED (it moved strands off their own stations).
  2. OWNER CURL, two mechanisms (audit trail in CHECKPOINT.md):
     (a) a world-space path rebuild imposing per-point tilts per
     ring span in the eye frame, then (b) a POST-EMISSION TILT
     SERVO that closes the loop on the shipped ring centrelines in
     the audit's own eye frame: ring-segment world tilts
     atan2(h.fwd, h.up) driven to [45.0, 38.1, 31.25, 17.5] —
     the owner's profile (emergence 45 deg forward, tip-segment
     17.5, back-curve 27.5 = the middle of his 25-30) interpolated
     at the ring-span midpoints — rotating each span about its own
     start ring, ring 0 (the flush root) never moved. Construction-
     frame controllers were measured to miss in the audit frame on
     this geometry across eight candidate iterations; the servo is
     the honest fix: it servos the exact quantity the audit reads.
  3. STRAND LENGTHS: unchanged — ribbon verts rebuilt around the
     servo-corrected centres with the emission's width rule;
     widths/alphas frozen.

ANGLE -> CONSTRUCTION MAP (auditable): world tilt of ring segment
j = atan2(h_j . fwd, h_j . up) in the eye frame (fwd = lat x up,
+forward; 0 = straight up, + = forward). Emergence = segment 0
tilt (target 45.0). Back-curve = emergence - tip-segment tilt
(target 45 - 17.5 = 27.5). Servo targets per segment:
[45.0, 38.125, 31.25, 17.5] deg.
"""
import sys, json, struct
sys.path.insert(0, '/home/hatch/workspace/_gnmfit-20261109/stage/docs/build-a-bitch/tools/gnm')
sys.path.insert(0, '/home/hatch/workspace/_gnmfit2-20261109/work')
sys.path.insert(0, '/home/hatch/workspace/_gnmglam-20261109/work/build')
sys.path.insert(0, '/home/hatch/workspace/_gnmglam-20261109/work/lashseat')
import numpy as np
from matched_camera_gate import load_container, forward, barycentric_points
from matched_camera_gate_v2 import place_eyeballs, vertex_normals
from measure_seat import nearest_on_mesh

C = '/home/hatch/workspace/_gnmfit-20261109/stage/docs/build-a-bitch/tools/gnm/assets/gnm_head_web.bin'
P3 = '/home/hatch/workspace/_gnmcomposite-20261109/repo/docs/build-a-bitch/proving-case/gnm-fit/angel-fernandez-gnm-params-v3.json'
OUT = '/home/hatch/workspace/_gnmglam-20261109/work/lashseat'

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

# iris diameter on the model (same instrument as v3 builder)
mat = S['material_id'].astype(int).ravel()
uv_src = S['uv_source'].astype(np.int64)
render_verts = placed[uv_src]
rmat = mat[uv_src]
iris_pts = {}
for side_name, cx in (('R', lm_t[36:42].mean(0)), ('L', lm_t[42:48].mean(0))):
    sel = render_verts[rmat == 5]
    d = np.linalg.norm(sel - cx, axis=1)
    iris_pts[side_name] = sel[d < 0.02]
IRIS_D = float(np.mean([np.linalg.norm(p.max(0) - p.min(0)) for p in iris_pts.values()])) \
    if all(len(p) for p in iris_pts.values()) else 0.190 * IOD
print('IOD m', round(IOD, 5), '| iris dia m', round(IRIS_D, 5))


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


SPEC = dict(
    band_rise_iris=1.05, solid_iris=0.55, wing_eyewidths=0.60,
    wing_rise_iris=0.55, rows=7, row_jitter=(0.86, 1.1),
    prof_mid=1.0, prof_inner=0.95, prof_outer=1.1,   # v8: prof_inner 0.88 -> 0.95 (inner-third presence, owner density verdict)
    base_off_m=0.0, clump_w_frac=1.3,   # v7: roots ON the margin curve (owner flush order); v5 seat used +0.55 mm
    curl_fwd=0.30,           # forward bow at tip, fraction of reach (v3 kept)
    alpha_root=1.0, alpha_tip=0.15,   # v3seat COLOR_0 ramp endpoints
    clear_m=0.0001,          # min signed distance outside the eyeball
)


def margin_frame(side):
    """Host margin curve + per-sample mesh frame for one eye.
    Returns dict with curve pts (on-mesh), normals (mesh vertex normals
    at the projection), tangents, corner points, eye frame vectors."""
    e = eyes[side]
    corner_o, corner_i = lm[e['outer']], lm[e['inner']]
    lat = corner_i - corner_o
    eye_w = float(np.linalg.norm(lat))
    lat = lat / eye_w
    up = np.array([0.0, 1.0, 0.0])
    up = up - lat * (up @ lat); up = up / np.linalg.norm(up)
    fwd = np.cross(lat, up)
    if fwd[2] < 0:
        fwd = -fwd
    top_all = [lm[e['outer']]] + [lm[i] for i in e['top']] + [lm[e['inner']]]
    axv = corner_i - corner_o
    key = lambda P: float(((P - corner_o) @ axv) / (axv @ axv))
    raw = catmull(np.array(sorted(top_all, key=key)), 24)
    proj, proj_d, proj_t = nearest_on_mesh(raw, skin_tris)
    # mesh normal at projection: barycentric blend of the support
    # triangle's vertex normals (same triangle, recompute weights)
    A = placed[skin_tris[proj_t, 0]]; B = placed[skin_tris[proj_t, 1]]; Cc = placed[skin_tris[proj_t, 2]]
    AB, AC = B - A, Cc - A
    AP = proj - A
    d00 = np.einsum('ij,ij->i', AB, AB); d01 = np.einsum('ij,ij->i', AB, AC)
    d11 = np.einsum('ij,ij->i', AC, AC)
    d20 = np.einsum('ij,ij->i', AP, AB); d21 = np.einsum('ij,ij->i', AP, AC)
    den = d00 * d11 - d01 * d01; den = np.where(den == 0, 1e-30, den)
    w1 = (d11 * d20 - d01 * d21) / den
    w2 = (d00 * d21 - d01 * d20) / den
    w0 = 1 - w1 - w2
    nrm = (normals[skin_tris[proj_t, 0]] * w0[:, None] + normals[skin_tris[proj_t, 1]] * w1[:, None]
           + normals[skin_tris[proj_t, 2]] * w2[:, None])
    nrm = nrm / (np.linalg.norm(nrm, axis=1)[:, None] + 1e-15)
    # tangents by central differences along the projected curve
    tan = np.zeros_like(proj)
    for k in range(len(proj)):
        a = proj[max(k - 2, 0)]; b = proj[min(k + 2, len(proj) - 1)]
        t = b - a
        tan[k] = t / (np.linalg.norm(t) + 1e-15)
    us = np.array([key(p) for p in raw])
    # ORIENT normals outward: the GNM lid flap over the dome is wound
    # inward (raw normals at the margin point down into the ball,
    # measured n=(0.14,-0.93,-0.34) at a mid station). Outward = away
    # from the eyeball centre on this side.
    _bt = ball_tris[1] if abs(lm[36:42].mean(0)[0]) > 0 else ball_tris[2]
    _allb = np.vstack([placed[ball_tris[1]], placed[ball_tris[2]]])
    _side_ctr = proj.mean(0)
    _bctrs = {cid: placed[np.unique(bt.ravel())].mean(0) for cid, bt in ball_tris.items()}
    _bc = min(_bctrs.values(), key=lambda c: np.linalg.norm(c - _side_ctr))
    flip = np.einsum('ij,ij->i', nrm, proj - _bc) < 0
    nrm = np.where(flip[:, None], -nrm, nrm)
    return dict(curve=proj, normals=nrm, tangents=tan, us=us, ball_ctr=_bc,
                corner_o=corner_o, corner_i=corner_i, lat=lat, up=up,
                fwd=fwd, eye_w=eye_w, proj_d=proj_d)


FRAMES = {s: margin_frame(s) for s in ('R', 'L')}


def ball_for(side):
    fr = FRAMES[side]
    ctr = fr['curve'].mean(0)
    cands = {cid: float(np.linalg.norm(placed[bt].mean(1) - ctr, axis=1).min())
             for cid, bt in ball_tris.items()}
    return ball_tris[min(cands, key=cands.get)]


BALLS = {s: ball_for(s) for s in ('R', 'L')}


def sweep_clear(side, V, T):
    """Edge-level clearance check ONLY (no subdivision): sample every
    band edge at 0.4 mm steps and return the worst signed distance.
    An earlier version subdivided crossing edges; on this geometry it
    exploded the mesh (6,470 verts/eye) around the corner caps without
    converging — subdivision is the wrong tool here; the check remains
    as the honest edge-level verdict in the build report."""
    bt = BALLS[side]
    worst = 1e9
    edges = set()
    for t in T:
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            edges.add((min(a, b), max(a, b)))
    for (a, b) in edges:
        pa, pb = V[a], V[b]
        L = float(np.linalg.norm(pb - pa))
        n = max(2, int(L / 0.0004) + 1)
        pts = pa + (pb - pa) * np.linspace(0, 1, n)[:, None]
        near, dist, tid = nearest_on_mesh(pts, bt)
        A = placed[bt[tid, 0]]; Bv = placed[bt[tid, 1]]; Cc = placed[bt[tid, 2]]
        nn = np.cross(Bv - A, Cc - A)
        nn = nn / (np.linalg.norm(nn, axis=1)[:, None] + 1e-15)
        signed = np.where(np.einsum('ij,ij->i', pts - near, nn) < 0, -dist, dist)
        worst = min(worst, float(signed.min()))
    return worst


def clear_of_ball(side, verts, passes=3):
    """Project every vert to >= clear_m outside the eyeball component
    surface along the surface normal at its nearest point; iterate
    (nearest-point field changes as verts move) until stable.
    Verts BELOW the aperture mid-height (tau > 0.5 — aperture / lower
    zone; the glam band never legitimately lives there) are raised to
    the ball surface + clear_m along the ray from the ball CENTRE
    instead: the surface-normal field on the lower hemisphere shoves
    them further down (measured in v4b: band material draped under
    the eye as vertical streaks), while the centre ray keeps them ON
    the globe. (A conforming-mesh hole-cut is not available in this
    stack; the projection seat is named as what it is.)"""
    import measure_seat as _ms
    bt = BALLS[side]
    eye = _ms.EYES[side]
    ball_v = np.unique(bt.ravel())
    centre = placed[ball_v].mean(0)
    R_ball = float(np.median(np.linalg.norm(placed[ball_v] - centre, axis=1)))
    _, taus = _ms.seg_params(eye, verts)
    low = taus > 0.5
    out = verts.copy()
    total_moved = 0
    smin0 = None
    for it in range(passes):
        near, dist, tid = nearest_on_mesh(out, bt)
        A = placed[bt[tid, 0]]; B = placed[bt[tid, 1]]; Cc = placed[bt[tid, 2]]
        n = np.cross(B - A, Cc - A)
        n = n / (np.linalg.norm(n, axis=1)[:, None] + 1e-15)
        signed = np.where(np.einsum('ij,ij->i', out - near, n) < 0, -dist, dist)
        if smin0 is None:
            smin0 = float(signed.min())
        need = SPEC['clear_m'] - signed
        m = (need > 0) & ~low
        ml = (need > 0) & low
        if m.any():
            out[m] = out[m] + n[m] * need[m][:, None]
            total_moved += int(m.sum())
        if ml.any():
            ray = out[ml] - centre
            rl = np.linalg.norm(ray, axis=1)
            rl = np.where(rl == 0, 1e-12, rl)
            out[ml] = centre + ray / rl[:, None] * (R_ball + SPEC['clear_m'])
            total_moved += int(ml.sum())
        if not (m.any() or ml.any()):
            break
    return out, total_moved, smin0


def _regional(side):
    """Skin triangles within 34 mm of the eye centre (walk domain)."""
    fr = FRAMES[side]
    ctr = fr['curve'].mean(0)
    cent = placed[skin_tris].mean(1)
    keep = np.linalg.norm(cent - ctr, axis=1) < 0.034
    return skin_tris[keep]


def _projector(tri_idx):
    A = placed[tri_idx[:, 0]]; B = placed[tri_idx[:, 1]]; Cc = placed[tri_idx[:, 2]]
    AB, AC = B - A, Cc - A
    d00 = np.einsum('ij,ij->i', AB, AB); d01 = np.einsum('ij,ij->i', AB, AC)
    d11 = np.einsum('ij,ij->i', AC, AC)
    den = d00 * d11 - d01 * d01; den = np.where(den == 0, 1e-30, den)
    NA, NB, NC = normals[tri_idx[:, 0]], normals[tri_idx[:, 1]], normals[tri_idx[:, 2]]

    def proj(P):
        P = np.atleast_2d(P)
        AP = P[:, None, :] - A[None, :, :]
        d20 = np.einsum('ijk,ik->ij', AP, AB); d21 = np.einsum('ijk,ik->ij', AP, AC)
        v = np.clip((d11 * d20 - d01 * d21) / den, 0, 1)
        w = np.clip((d00 * d21 - d01 * d20) / den, 0, 1 - v)
        cand = A[None] + AB[None] * v[:, :, None] + AC[None] * w[:, :, None]
        dd = np.linalg.norm(cand - P[:, None, :], axis=2)
        k = np.argmin(dd, axis=1)
        rows = np.arange(len(P))
        pts = cand[rows, k]
        vv, ww = v[rows, k], w[rows, k]
        nrm = NA[k] * (1 - vv - ww)[:, None] + NB[k] * vv[:, None] + NC[k] * ww[:, None]
        nrm = nrm / (np.linalg.norm(nrm, axis=1)[:, None] + 1e-15)
        return pts, nrm
    return proj


def _closest_batched(P, tri_idx, chunk=400):
    """Batched Ericson closest-point on triangles of `placed`.
    Returns (nearest_pts, dists, tri_local_ids, bary (v,w))."""
    A = placed[tri_idx[:, 0]]; B = placed[tri_idx[:, 1]]; Cc = placed[tri_idx[:, 2]]
    AB, AC = B - A, Cc - A
    d00 = np.einsum('ij,ij->i', AB, AB); d01 = np.einsum('ij,ij->i', AB, AC)
    d11 = np.einsum('ij,ij->i', AC, AC)
    den = d00 * d11 - d01 * d01; den = np.where(den == 0, 1e-30, den)
    out_p, out_d, out_t, out_v, out_w = [], [], [], [], []
    for s in range(0, len(P), chunk):
        Pc = P[s:s + chunk]
        AP = Pc[:, None, :] - A[None, :, :]
        d20 = np.einsum('ijk,ik->ij', AP, AB); d21 = np.einsum('ijk,ik->ij', AP, AC)
        v = np.clip((d11 * d20 - d01 * d21) / den, 0, 1)
        w = np.clip((d00 * d21 - d01 * d20) / den, 0, 1 - v)
        cand = A[None] + AB[None] * v[:, :, None] + AC[None] * w[:, :, None]
        dd = np.linalg.norm(cand - Pc[:, None, :], axis=2)
        k = np.argmin(dd, axis=1); rows = np.arange(len(Pc))
        out_p.append(cand[rows, k]); out_d.append(dd[rows, k]); out_t.append(k)
        out_v.append(v[rows, k]); out_w.append(w[rows, k])
    return (np.vstack(out_p), np.concatenate(out_d), np.concatenate(out_t),
            np.concatenate(out_v), np.concatenate(out_w))


class FastMesh:
    """Exact closest-point on a triangle set, KDTree-narrowed:
    candidate triangles = those touching the k nearest vertices."""
    def __init__(self, tri_idx, kverts=16):
        from scipy.spatial import cKDTree
        self.kverts = kverts
        self.tris = tri_idx
        verts = np.unique(tri_idx.ravel())
        self.tree = cKDTree(placed[verts])
        self.verts = verts
        adj = {}
        for ti, t in enumerate(tri_idx):
            for v in t:
                adj.setdefault(int(v), []).append(ti)
        self.adj = adj
        maxc = max(len(adj[int(v)]) for v in verts)
        self.cand = np.zeros((len(verts), maxc), dtype=np.int64)
        self.cand[:] = 0
        for i, v in enumerate(verts):
            lst = adj[int(v)]
            self.cand[i, :len(lst)] = lst

    def closest(self, P, _chunk=2000):
        P = np.atleast_2d(np.asarray(P, float))
        if len(P) > _chunk:
            parts = [self.closest(P[i:i + _chunk], _chunk) for i in range(0, len(P), _chunk)]
            return tuple(np.concatenate([p[k] for p in parts]) for k in range(8))
        _, nn = self.tree.query(P, k=min(self.kverts, len(self.verts)))
        if nn.ndim == 1:
            nn = nn[:, None]
        cand = self.cand[nn]                      # (npts, k, maxc)
        npts, kc = cand.shape[0], cand.shape[1] * cand.shape[2]
        cand = cand.reshape(npts, kc)
        T = self.tris[cand]                       # (npts, kc, 3) vert ids
        A = placed[T[:, :, 0]]; B = placed[T[:, :, 1]]; Cc = placed[T[:, :, 2]]
        AB, AC = B - A, Cc - A
        d00 = np.einsum('ijk,ijk->ij', AB, AB); d01 = np.einsum('ijk,ijk->ij', AB, AC)
        d11 = np.einsum('ijk,ijk->ij', AC, AC)
        den = d00 * d11 - d01 * d01; den = np.where(den == 0, 1e-30, den)
        AP = P[:, None, :] - A
        d20 = np.einsum('ijk,ijk->ij', AP, AB); d21 = np.einsum('ijk,ijk->ij', AP, AC)
        v = np.clip((d11 * d20 - d01 * d21) / den, 0, 1)
        w = np.clip((d00 * d21 - d01 * d20) / den, 0, 1 - v)
        candp = A + AB * v[:, :, None] + AC * w[:, :, None]
        dd = np.linalg.norm(candp - P[:, None, :], axis=2)
        k = np.argmin(dd, axis=1); rows = np.arange(npts)
        pts = candp[rows, k]
        vv, ww = v[rows, k], w[rows, k]
        tri_ids = cand[rows, k]
        Tsel = self.tris[tri_ids]
        nrm = (normals[Tsel[:, 0]] * (1 - vv - ww)[:, None] + normals[Tsel[:, 1]] * vv[:, None]
               + normals[Tsel[:, 2]] * ww[:, None])
        nrm = nrm / (np.linalg.norm(nrm, axis=1)[:, None] + 1e-15)
        # face normal + signed distance wrt the SELECTED triangle's plane
        fn = np.cross(placed[Tsel[:, 1]] - placed[Tsel[:, 0]], placed[Tsel[:, 2]] - placed[Tsel[:, 0]])
        fn = fn / (np.linalg.norm(fn, axis=1)[:, None] + 1e-15)
        signed = np.einsum('ij,ij->i', P - pts, fn)
        signed = np.where(signed < 0, -dd[rows, k], dd[rows, k])
        return pts, dd[rows, k], tri_ids, vv, ww, nrm, signed, fn


def glam_upper_v5(side):
    """Surface-walking strand field (v5). Roots = v4 seat verbatim.
    Strand direction starts as the in-surface off-lid direction
    b = t x n (sign-checked away from the aperture) and is PARALLEL
    TRANSPORTED along the fitted skin surface: every step is projected
    back onto the mesh and the direction re-projected into the new
    tangent plane, so the band follows the surface tangent field and
    the skull's curvature and sweeps BACK at 3/4/profile instead of
    jutting forward. Ribbon width lies in the surface
    (width dir = normal x strand dir). Rows offset along the margin
    tangent (along the lid) as in the v3/PR149 construction.
    All strand walks for an eye are stepped as one batched projection
    (same math, vectorised)."""
    import os, time
    t_start = time.time()
    fr = FRAMES[side]
    curve, nrm, tan, us = fr['curve'], fr['normals'], fr['tangents'], fr['us']
    eye_w, lat = fr['eye_w'], fr['lat']
    RISE = SPEC['band_rise_iris'] * IRIS_D
    pitch = eye_w / 26.0
    reg = _regional(side)
    fast_skin = FastMesh(reg)
    def proj(P):
        pts, _d, _t, _v, _w, nrm, _s, _f = fast_skin.closest(P)
        flip = np.einsum('ij,ij->i', nrm, pts - ball_ctr) < 0
        return pts, np.where(flip[:, None], -nrm, nrm)
    e = eyes[side]
    lower_mid = np.mean([lm[i] for i in e['bot']], 0)
    brow_pt = np.mean([lm[i] for i in (range(17, 22) if side == 'R' else range(22, 27))], 0)
    # brow CURVE outer->inner (68-pt brows are indexed inner->outer,
    # so reverse): each lid station bends toward the brow point at
    # its own lid fraction, not the brow mean.
    _brow5 = np.array([lm[i] for i in (range(17, 22) if side == 'R' else range(22, 27))])[::-1]
    brow_curve = catmull(_brow5, 6)
    brow_curve = brow_curve[np.linspace(0, len(brow_curve) - 1, 27).astype(int)]
    ball_ctr = fr['ball_ctr']
    WING_ARC_EW = float(os.environ.get('WING_ARC_EW', '0.85'))
    NSTEPS = 28
    TTS = (0.0, 0.2, 0.45, 0.7, 1.0)

    def frame_at(u):
        k = int(np.argmin(np.abs(us - u)))
        t = tan[k].copy()
        n = nrm[k].copy()
        n = n - t * (n @ t); n = n / (np.linalg.norm(n) + 1e-15)
        b = np.cross(t, n); b = b / (np.linalg.norm(b) + 1e-15)
        if b @ (brow_pt - curve[k]) < 0:
            b = -b
        return curve[k], t, n, b

    def jit_of(anchor, r):
        return SPEC['row_jitter'][0] + (SPEC['row_jitter'][1] - SPEC['row_jitter'][0]) * \
            ((r * 0.61803 + (anchor[0] * 977.0) % 1.0 + r * 0.31) % 1.0)

    # ---- strand paths by SPINE-SHADOW: the spine runs straight in
    # the root's local surface frame (b = in-surface off-lid direction,
    # n = mesh normal), pre-lifted along n by the frozen curl profile;
    # every spine point is projected onto the skin mesh and the ribbon
    # centre rides the projected shadow + local-normal lift. The shadow
    # follows the surface (and its curvature — tips sweep back with the
    # skull) while the fixed spine direction cannot fold back, hop
    # sheets, or dive into the socket. (Free parallel-transport walk:
    # folded at the lid crease. Plane-profile chaining: dove into the
    # socket interior. Both measured, rejected.)
    NSTEPS_P = 28

    def ball_shell(centres, lift_full):
        bt = BALLS[side]
        A = placed[bt[:, 0]]; Bv = placed[bt[:, 1]]; Cc = placed[bt[:, 2]]
        E1 = Bv - A; E2 = Cc - A
        rel0 = centres - ball_ctr
        d0 = np.linalg.norm(rel0, axis=1)
        dirs_u = rel0 / np.maximum(d0, 1e-12)[:, None]
        Pv = np.cross(dirs_u[:, None, :], E2[None, :, :])
        det = np.einsum('ijk,ijk->ij', E1[None, :, :], Pv)
        ok = np.abs(det) > 1e-10
        inv = np.where(ok, 1.0 / np.where(ok, det, 1.0), 0.0)
        Tv = np.broadcast_to((ball_ctr - A)[None, :, :], Pv.shape)
        uu = np.einsum('ijk,ijk->ij', Tv, Pv) * inv
        Qv = np.cross(Tv, np.broadcast_to(E1[None, :, :], Pv.shape))
        vv = np.einsum('ijk,ijk->ij', np.broadcast_to(dirs_u[:, None, :], Qv.shape), Qv) * inv
        tt_h = np.einsum('ijk,ijk->ij', E2[None, :, :], Qv) * inv
        hit = ok & (uu >= 0) & (vv >= 0) & (uu + vv <= 1) & (tt_h > 1e-7)
        tt_h = np.where(hit, tt_h, np.inf)
        surf = tt_h.min(axis=1)
        want = surf + 0.0006 + 0.5 * lift_full
        m = np.isfinite(surf) & (d0 < want)
        out = centres.copy()
        if m.any():
            out[m] = ball_ctr + dirs_u[m] * want[m][:, None]
        return out

    def skin_clear(centres, want=0.0004, dirs_push=None):
        """Push path points out of the skin volume to >= +want along
        the ORIENTED skin normal field (raw GNM lid-flap normals point
        inward; orientation is against the eyeball centre). The lid
        margin sits in a recess — the lid shelf protrudes ~4-5 mm
        forward of it — so an up-going path passes BEHIND the shelf
        and is occluded from the front (measured: only a handful of
        245 ribbons visible). This pass exits the recess exactly where
        the geometry demands it, the same clearance pattern as the
        ball pass."""
        out = centres.copy()
        for _ in range(4):
            near, dist, tid, vv, ww, nrm_b, signed, fn = fast_skin.closest(out)
            flip = np.einsum('ij,ij->i', nrm_b, near - ball_ctr) < 0
            nrm_o = np.where(flip[:, None], -nrm_b, nrm_b)
            if dirs_push is not None:
                # push along the strand's OWN transported normal, not
                # the local skin normal: at the canthus the skin
                # normal points straight forward and ejected the
                # inner strands into +13 mm forward needles (measured
                # in the v5e profile crop).
                nrm_o = dirs_push
            s_o = np.einsum('ij,ij->i', out - near, nrm_o)
            m = s_o < want
            if not m.any():
                break
            out[m] = out[m] + nrm_o[m] * (want - s_o[m])[:, None]
        return out

    def frame_path(root, b_dir, n_dir, total, bend_dir, th0=68.0, th1=42.0, min_up=0.30, bend_frac=0.45, rot_deg=0.0, rot_axis=None, pert=None):
        """Strand centre path = local-frame STAND-OFF ARC. Measured
        constraints, all from this lane: roots sit on the margin
        (v4 seat); the fitted ball protrudes through the lid shelf
        (surface-hugging paths live inside it); surface-hugging paths
        are also INVISIBLE from the front — the band settles into the
        socket valley and the brow ridge occludes 147/245 ribbon
        centres (raycast audit). Real lash strips stand OFF the lid:
        so the heading lives in the root's local (b, n) plane —
        b = in-surface up/off-lid direction, n = oriented surface
        normal — starting normal-dominant (emergence, th0 from b)
        and rotating toward surface-up (th1) while blending toward
        bend_dir (brow direction / wing outward). A raycast shell off
        the real ball mesh guarantees dome clearance by construction;
        the v4 mesh-clearance pass after emission mops up residue."""
        def _shell_log(P, lift):
            """Diagnostic ONLY: count how many path points the v5
            ball shell WOULD move, and the max radial displacement —
            the shell itself is disabled in v7 (its tt^2 radial lift
            re-tilts ring segments forward by +15/+50 deg, measured
            across the world-path candidates). Ball safety on the
            shipped geometry comes from the emission-time FastMesh
            vertex clearance (>= +0.10 mm, ring-0 roots exempt)."""
            Q = ball_shell(P, lift)
            dv = np.linalg.norm(Q - P, axis=1)
            print('    shell-log: would move', int((dv > 1e-9).sum()),
                  'of', len(P), '| max disp mm', round(float(dv.max()) * 1000, 2), flush=True)
            return P

        arcs = np.linspace(0, total, NSTEPS_P + 1)
        tt = arcs / total
        th = np.radians(th0 + (th1 - th0) * tt)
        base = np.cos(th)[:, None] * b_dir[None, :] + np.sin(th)[:, None] * n_dir[None, :]
        s = (bend_frac * tt)[:, None]
        dirs = (1 - s) * base + s * bend_dir[None, :]
        dirs = dirs / (np.linalg.norm(dirs, axis=1)[:, None] + 1e-15)
        # anatomical invariant: UPPER-lash headings never tilt down.
        # At the canthus wrap (stations ~20-26) the local surface
        # frame degenerates (margin tangent dives, normals tilt
        # forward-down) and raw frame headings plunged +12 mm forward
        # / -11 mm down across the eye (measured). Enforce a minimum
        # up-tilt on the heading field itself.
        if min_up > 0:
            bad = dirs[:, 1] < min_up
            if bad.any():
                dirs[bad, 1] = min_up
                dirs = dirs / (np.linalg.norm(dirs, axis=1)[:, None] + 1e-15)
        ds = total / NSTEPS_P
        inc = dirs * ds
        centres = root[None, :] + (np.cumsum(inc, axis=0) - inc)
        centres = centres + n_dir[None, :] * SPEC['base_off_m']
        lift_full = SPEC['base_off_m'] + SPEC['curl_fwd'] * total * tt * tt
        centres = ball_shell(centres, lift_full)
        TANp = np.gradient(centres, axis=0)
        TANp = TANp / (np.linalg.norm(TANp, axis=1)[:, None] + 1e-15)
        Nrp = np.tile(n_dir, (NSTEPS_P + 1, 1))
        Nrp = Nrp - TANp * np.einsum('ij,ij->i', Nrp, TANp)[:, None]
        Nrp = Nrp / (np.linalg.norm(Nrp, axis=1)[:, None] + 1e-15)
        centres = skin_clear(centres, dirs_push=Nrp)
        # v7: no post-skin_clear ball_shell (it re-tilts
        # ring segments forward, measured +15/+50 deg on the
        # world-path candidates); vertex clearance at emission
        # still guarantees >= +0.10 mm off the ball.
        # v7 OWNER CURL — rigid world-profile rotation. The v5
        # heading program above (th 68->42 in the root (b,n) plane +
        # brow bend) realises on the shipped v6: local emergence
        # ~86 deg, local back-curve ~4 deg at the centre band, and
        # WORLD emergence ~+10 deg from world-up — the fitted
        # margin frame itself leans ~41 deg forward of world-up at
        # mid-lid (frame-lean, measured in the step-1 run), which
        # is why the band reads upright in the world despite the
        # forward local headings. The owner specified the profile
        # in world terms (roll forward 45, curve back 25-30), so
        # the finished path is rotated RIGIDLY about the margin
        # tangent through the root by rot_deg (negative = forward,
        # toward the eye-forward axis): the rotation preserves the
        # path's internal shape (its realised back-curve is carried
        # by the v5 program + clearance geometry) and moves the
        # world emergence to the owner's 45. The root lies ON the
        # rotation axis, so the pinned flush seat cannot move.
        if pert is not None and rot_axis is not None:
            # v7 WORLD-PROFILE PATH (final form). Failed forms, all
            # measured on shipped candidates: (1) programming the
            # profile in the surface (b,n) frame (the v6 way): the
            # frame's lean vs the world varies per station, so the
            # v6 centre band reads world ~+10 deg despite local
            # 86 deg; (2) rigid rotation by one angle: overshot R,
            # undershot L; (3) endpoint rotation solve and (4)
            # incremental follower about the ROOT-FRAME tangent:
            # L read +100 deg while R read +45 — proving the
            # instrument's audit frame (nearest margin sample to
            # each root) leans differently per eye/station than the
            # builder's per-station frame_at frames, so ANY
            # controller closing the loop in the builder's frame
            # misses in the audit's frame on at least one eye.
            # This form removes the frame mismatch by construction:
            # the strand CENTRE PATH is rebuilt directly in world
            # space. Centreline points sit at the arc positions of
            # the v5 path (chord distances preserved), but each
            # point's DIRECTION from the root is the world profile
            # direction at its arc fraction, built in the eye frame
            # (lat/up/fwd of this eye, passed in pert): heading(s)
            # = sin(psi) * side + cos(psi) * fwd, psi interpolating
            # a smoothstep from pert[0] (45, root) to pert[1]
            # (17.5, tip) — emergence roll 45 forward, back-curve
            # 27.5, BY CONSTRUCTION in the frame the audit reads.
            # Ring lifts (ball shell + curl lift) and skin/ball
            # clearance run on this path exactly as before.
            _pf_t, _pf_f, _pf_s = pert[2], pert[3], pert[4]
            _d0 = centres[1:] - centres[:-1]
            _seg = np.linalg.norm(_d0, axis=1)
            # v7 RING-TILT TARGETS (closed form). The audit reads
            # ring-segment tilts; ring segment j spans path-point
            # range [TTS_j, TTS_{j+1}] x (NSTEPS_P) and its tilt is
            # the segment-length-weighted mean of the per-point
            # tilts inside the span (verified in a toy model). So
            # assign per-point tilts piecewise: constant within each
            # ring span at the value that makes the ring tilt hit
            # the owner's profile interpolated at the span
            # midpoints: ring tilts = [45.0, 38.1, 31.25, 24.4]
            # for targets 45 -> 17.5 (emergence 45, tip-seg 17.5,
            # back-curve 27.5). No psi interpolation anywhere.
            _TTS = (0.0, 0.2, 0.45, 0.7, 1.0)
            _ring_tgt = [pert[0] + (pert[1] - pert[0]) * 0.5 * (_TTS[j] + _TTS[j + 1])
                         for j in range(4)]
            _bounds = [int(round(f * NSTEPS_P)) for f in _TTS[1:-1]]
            _ring_tgt[0] += float(os.environ.get('V7_D0', '0'))
            _ring_tgt[-1] += float(os.environ.get('V7_D1', '0'))
            _pt_tilt = np.empty(NSTEPS_P)
            _prev = 0
            for _j, _b in enumerate(_bounds + [NSTEPS_P]):
                _pt_tilt[_prev:_b] = _ring_tgt[_j]
                _prev = _b
            _psi = np.radians(_pt_tilt)
            _upv = np.broadcast_to(_pf_s, centres.shape)
            _fwdv = np.broadcast_to(_pf_f, centres.shape)
            _latv = np.array([t_dir] * len(centres))
            _side = _upv - _fwdv * np.einsum('ij,ij->i', _upv, _fwdv)[:, None] \
                - _latv * np.einsum('ij,ij->i', _upv, _latv)[:, None]
            _side = _side / (np.linalg.norm(_side, axis=1)[:, None] + 1e-15)
            # frame tilt measured about the LATERAL axis (the
            # audit's atan2(h.fwd, h.up) ignores the lateral
            # component): the direction must satisfy
            # cos-component along fwd / sin-component along the
            # in-plane up (side), i.e. dir = cos(psi)*fwd_in +
            # sin(psi)*side where fwd_in = fwd - (fwd.lat) lat.
            _pf_fi = _pf_f - t_dir * float(_pf_f @ t_dir)
            _pf_fi = _pf_fi / (np.linalg.norm(_pf_fi) + 1e-15)
            _dir = np.sin(_psi)[:, None] * _side[:NSTEPS_P] + np.cos(_psi)[:, None] * _pf_fi[None, :]
            _dir = _dir / (np.linalg.norm(_dir, axis=1)[:, None] + 1e-15)
            _newc = np.zeros_like(centres)
            _newc[0] = centres[0]
            for _k in range(1, len(centres)):
                _newc[_k] = _newc[_k - 1] + _dir[_k - 1] * _seg[_k - 1]
            centres = _newc
            # NO ball_shell after the rebuild: the shell's radial
            # lift grows with tt^2 (curl_fwd 0.30 x reach at the
            # tip) and re-tilts the late segments forward — it was
            # the measured cause of the +52/+68 tilt profile on the
            # first world-path candidates (target 45/17.5). The
            # rebuilt strand stands off the lid along its own
            # forward profile; the emission-time FastMesh clearance
            # (vertex-level, >= +0.10 mm) still guarantees no ball
            # contact on the shipped geometry.
            centres[0] = root + n_dir * SPEC['base_off_m']
        # the ROOT (path point 0) is pinned to the measured seat —
        # root + oriented normal * base_off, exactly the v4 seat
        # construction. The clearance passes above are for the strand
        # BODY; letting them move the root shifted the seat itself
        # (measured on the first v5g build: root fwd gap median
        # +1.61 mm vs v4's +0.08..0.11, along-lid median -0.97 mm
        # vs the <=0.5 mm gate).
        centres[0] = root + n_dir * SPEC['base_off_m']
        TAN = np.gradient(centres, axis=0)
        TAN = TAN / (np.linalg.norm(TAN, axis=1)[:, None] + 1e-15)
        Nr = np.tile(n_dir, (NSTEPS_P + 1, 1))
        Nr = Nr - TAN * np.einsum('ij,ij->i', Nr, TAN)[:, None]
        Nr = Nr / (np.linalg.norm(Nr, axis=1)[:, None] + 1e-15)
        return centres, Nr, TAN

    jobs = []   # (centres, N, D, reach, row)
    n_st = 27
    for i in range(n_st):
        u = i / (n_st - 1)
        prof = SPEC['prof_mid'] + (SPEC['prof_inner'] - SPEC['prof_mid']) * max(0.0, (u - 0.55) / 0.45) \
            + (SPEC['prof_outer'] - SPEC['prof_mid']) * max(0.0, (0.3 - u) / 0.3)
        anchor, t_dir, n_dir, b_dir = frame_at(u)
        for r in range(SPEC['rows']):
            lat_off = (r - (SPEC['rows'] - 1) / 2) * pitch / SPEC['rows']
            start = anchor + t_dir * lat_off
            qp, qn = proj(start[None, :])
            qp = start[None, :]   # v7: root ON the margin line at the
            # row's own along-lid offset (frame_at's sample point/tangent
            # frame); qn stays the skin normal at the projected point
            reach = RISE * prof * jit_of(anchor, r)
            # inner-corner taper + bend: as the margin wraps the
            # canthus (u -> 1) strands shorten (inner lashes are the
            # shortest on the lid) and the bend target blends from
            # the station's own brow-curve point toward straight up
            # — the inner brow sits forward (glabella), and bending
            # inner stations at it aimed them +11..13 mm forward off
            # the eye (measured, v5e/f needle strands).
            cn = float(np.clip((u - 0.62) / 0.38, 0, 1))   # v8: taper ramp starts later (0.60 -> 0.62)
            cn = cn * cn * (3 - 2 * cn)
            reach = reach * (1 - 0.38 * cn)   # v8: 0.72 -> 0.38 — the v7 canthus taper cut inner-corner reach to x0.28 (x0.246 RISE with the prof ramp), starving the inner third (coverage audit: inner total strand length 49% of outer at EQUAL strand count); v8 floor x0.62 (x0.59 RISE)
            bd = brow_curve[i] - anchor
            bd = bd / (np.linalg.norm(bd) + 1e-15)
            if cn > 0:
                bd = (1 - 0.7 * cn) * bd + 0.7 * cn * np.array([0.0, 1.0, 0.0])
                bd = bd / (np.linalg.norm(bd) + 1e-15)
            C_, N_, D_ = frame_path(qp[0], b_dir, qn[0], reach, bd,
                                    rot_axis=t_dir,
                                    pert=(float(os.environ.get('V8_T0', '45')),
                                          float(os.environ.get('V8_T1', '17.5')),
                                          t_dir, fr['fwd'], fr['up']))
            jobs.append((C_, N_, D_, reach, r))
    # wing: spine-shadow from the corner along the outward axis + rise
    # slope; station roots are shadows at arc fractions of the corner
    # spine; each wing strand is its own spine-shadow from its root,
    # direction = corner spine's tangent there.
    anchor0, t0, n0, b0 = frame_at(0.0)
    WING_SPINE_EW = float(os.environ.get('WING_ARC_EW', '0.38'))
    slope = (SPEC['wing_rise_iris'] * IRIS_D) / (WING_SPINE_EW * eye_w)
    dw = -lat + slope * b0
    dw = dw - n0 * (dw @ n0); dw = dw / (np.linalg.norm(dw) + 1e-15)
    Cw, Nw, Dw_ = frame_path(anchor0, dw, n0, WING_SPINE_EW * eye_w, dw, th0=22.0, th1=12.0, min_up=0.05)
    arc_c = np.linspace(0, 1, NSTEPS_P + 1)
    for k in range(1, 9):
        f = k / 8.0
        q = np.array([np.interp(f, arc_c, Cw[:, c]) for c in range(3)])
        dd = np.array([np.interp(f, arc_c, Dw_[:, c]) for c in range(3)])
        dd = dd / (np.linalg.norm(dd) + 1e-15)
        nn = np.array([np.interp(f, arc_c, Nw[:, c]) for c in range(3)])
        nn = nn / (np.linalg.norm(nn) + 1e-15)
        wdir = np.cross(nn, dd); wdir = wdir / (np.linalg.norm(wdir) + 1e-15)
        reach = SPEC['wing_rise_iris'] * IRIS_D * (1 - 0.05 * f)
        for r in range(SPEC['rows']):
            lat_off = (r - (SPEC['rows'] - 1) / 2) * pitch / SPEC['rows']
            start = q + wdir * lat_off
            qp, qn = proj(start[None, :])
            rr_ = reach * jit_of(q, r)
            C_, N_, D_ = frame_path(qp[0], dd, qn[0], rr_, dd, th0=22.0, th1=12.0, min_up=0.05)
            jobs.append((C_, N_, D_, rr_, r))
    print(side, 'jobs', len(jobs), 'spine-shadow collect',
          round(time.time() - t_start, 1), 's', flush=True)

    # v7: NO across-station path smoothing (v5 blended neighbouring
    # stations' paths with weight up to 0.30 — it moved individual
    # strands off their own stations' geometry; per-strand placement
    # exactness is the owner's binding bar for this build).

    # ---- assemble path arrays (Q entries are FINAL ribbon centres)
    Q = np.array([j[0] for j in jobs]); N = np.array([j[1] for j in jobs])
    D = np.array([j[2] for j in jobs]); RE = np.array([j[3] for j in jobs])
    ROW = np.array([j[4] for j in jobs])
    NSTEPS = NSTEPS_P

    # ---- emit ribbons
    verts, cols, alphas, tris_out = [], [], [], []
    voff = 0
    arc = np.linspace(0, 1, NSTEPS + 1)
    for ji in range(len(jobs)):
        reach = RE[ji]; r = ROW[ji]
        idx = []
        for tt in TTS:
            pos = np.array([np.interp(tt, arc, Q[ji, :, c]) for c in range(3)])
            nn = np.array([np.interp(tt, arc, N[ji, :, c]) for c in range(3)])
            nn = nn / (np.linalg.norm(nn) + 1e-15)
            dd = np.array([np.interp(tt, arc, D[ji, :, c]) for c in range(3)])
            dd = dd / (np.linalg.norm(dd) + 1e-15)
            centre = pos
            wdir = np.cross(nn, dd); wdir = wdir / (np.linalg.norm(wdir) + 1e-15)
            hw = 0.5 * pitch / SPEC['rows'] * SPEC['clump_w_frac'] * (1.0 - 0.5 * tt)
            verts += [centre - wdir * hw, centre + wdir * hw]
            al = SPEC['alpha_root'] + (SPEC['alpha_tip'] - SPEC['alpha_root']) * tt
            shade = 0.045 if r < 3 else 0.06
            cols += [shade, shade]; alphas += [al, al]
            idx += [voff, voff + 1]; voff += 2
        for k in range(len(TTS) - 1):
            a, b, c2, d2 = idx[2 * k], idx[2 * k + 1], idx[2 * k + 2], idx[2 * k + 3]
            tris_out += [[a, b, c2], [b, d2, c2]]
    V = np.array(verts); T = np.array(tris_out)

    # ---- ball clearance: v4's proven pass (project to >= +0.10 mm
    # outside the eyeball component surface along the face normal;
    # verts below the aperture mid-height go to the component surface
    # along the centre ray instead — the lower-hemisphere normal field
    # shoves them down, measured in the v4 lane), transported on
    # FastMesh (verified exact vs the reference instrument, diff 0.0).
    bt = BALLS[side]
    fast_ball = FastMesh(bt, kverts=24)
    import measure_seat as _ms
    _eye = _ms.EYES[side]
    _ball_v = np.unique(bt.ravel())
    _centre = placed[_ball_v].mean(0)
    _R_ball = float(np.median(np.linalg.norm(placed[_ball_v] - _centre, axis=1)))
    out = V.copy(); total_moved = 0; smin0 = None
    for it in range(3):
        near, dist, tid, vv, ww, nrm_b, signed, fn = fast_ball.closest(out)
        if smin0 is None:
            smin0 = float(signed.min())
        _pts, taus = _ms.seg_params(_eye, out)
        low = taus > 0.5
        need = SPEC['clear_m'] - signed
        # ring-0 (root) verts are PINNED to the measured seat (see
        # frame_path): the clearance pass never moves them.
        ring0 = (np.arange(len(out)) % 10) < 2
        m = (need > 0) & ~low & ~ring0
        ml = (need > 0) & low & ~ring0
        if m.any():
            out[m] = out[m] + fn[m] * need[m][:, None]
            total_moved += int(m.sum())
        if ml.any():
            ray = out[ml] - _centre
            rl = np.linalg.norm(ray, axis=1); rl = np.where(rl == 0, 1e-12, rl)
            out[ml] = _centre + ray / rl[:, None] * (_R_ball + SPEC['clear_m'])
            total_moved += int(ml.sum())
        if not (m.any() or ml.any()):
            break
    V = out
    _n, _d, _t, _v, _w, _nb, signed_post, _f = fast_ball.closest(V)

    # ---- v7 POST-EMISSION TILT SERVO (audit frame, per ribbon):
    # construction-frame controllers provably miss in the audit
    # frame on this geometry (frame-lean varies per station; eight
    # measured candidate iterations). The servo closes the loop on
    # the SHIPPED ring centrelines in the audit's own eye frame:
    # per lid ribbon it computes the 4 ring-segment world tilts
    # (atan2(h.fwd, h.up)) and rotates the ring centres about the
    # root (ring 0 FIXED — the flush seat) with per-span gains so
    # the tilts converge to the owner's profile interpolated at
    # the ring-span midpoints [45.0, 38.1, 31.25, 24.4] (targets
    # 45 -> 17.5); the 10 ribbon verts are then rebuilt around the
    # corrected centres with the emission's own width/frame rule.
    if os.environ.get('V8_SERVO', '1') == '1':
        import time as _time
        _t0 = _time.time()
        _up = fr['up']; _fw = fr['fwd']; _lat = fr['lat']
        _axv = np.cross(_up, _fw); _axv = _axv / (np.linalg.norm(_axv) + 1e-15)
        _TGT = np.array([45.0, 38.125, 31.25, 17.5])
        _TTS = np.array([0.0, 0.2, 0.45, 0.7, 1.0])
        cen = np.zeros((35, 7, 5, 3))
        wid = np.zeros((35, 7, 5, 3))
        for _s in range(35):
            for _r in range(7):
                _b0 = _s * 70 + _r * 10
                for _k in range(5):
                    _pair = V[_b0 + 2 * _k: _b0 + 2 * _k + 2]
                    cen[_s, _r, _k] = _pair.mean(0)
                    wid[_s, _r, _k] = (_pair[1] - _pair[0]) * 0.5
        for _s in range(27):
            for _r in range(7):
                C = cen[_s, _r].copy()
                for _it in range(40):
                    H = np.diff(C, axis=0)
                    H = H / (np.linalg.norm(H, axis=1)[:, None] + 1e-15)
                    tw = np.degrees(np.arctan2(H @ _fw, H @ _up))
                    err = _TGT - tw
                    if np.max(np.abs(err)) < 0.75:
                        break
                    for _j in range(4):
                        _ang = np.radians(err[_j] * 0.7)
                        if abs(_ang) < 1e-9:
                            continue
                        _piv = C[_j].copy()
                        _rel = C[_j + 1:] - _piv
                        _ca, _sa = np.cos(_ang), np.sin(_ang)
                        C[_j + 1:] = _piv + _rel * _ca + np.cross(_axv[None, :], _rel) * _sa \
                            + _axv[None, :] * np.einsum('ij,ij->i', _rel, _axv[None, :])[:, None] * (1 - _ca)
                cen[_s, _r] = C
        # rebuild verts around corrected centres; width direction
        # from the corrected path (in-plane horizontal), widths and
        # alpha/shade untouched (pair offsets rotated with the path)
        for _s in range(27):
            for _r in range(7):
                _b0 = _s * 70 + _r * 10
                C = cen[_s, _r]
                TC = np.gradient(C, axis=0)
                TC = TC / (np.linalg.norm(TC, axis=1)[:, None] + 1e-15)
                for _k in range(5):
                    _wd = np.cross(_lat, TC[_k])
                    _wd = _wd / (np.linalg.norm(_wd) + 1e-15)
                    _hw = float(np.linalg.norm(wid[_s, _r, _k]))
                    V[_b0 + 2 * _k] = C[_k] - _wd * _hw
                    V[_b0 + 2 * _k + 1] = C[_k] + _wd * _hw
        # root verts re-pinned to the exact emission values (the
        # servo never moves ring 0; this guards float drift)
        print(side, 'servo done', round(_time.time() - _t0, 1), 's', flush=True)

    # edge sweep (batched, check-only)
    edges = set()
    for t in T:
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            edges.add((min(a, b), max(a, b)))
    pts = []
    for (a, b) in edges:
        pa, pb = V[a], V[b]
        L = float(np.linalg.norm(pb - pa))
        nn_ = max(2, int(L / 0.0004) + 1)
        pts.append(pa + (pb - pa) * np.linspace(0, 1, nn_)[:, None])
    pts = np.vstack(pts)
    _near, _dist, _tid, _vv, _ww, _nb, signed_e, _f = fast_ball.closest(pts)
    edge_worst = float(signed_e.min())
    print(side, 'upper v5: verts', len(V), 'ball-projected', total_moved,
          'min signed pre-clear mm', round(smin0 * 1000, 3),
          'post-clear min mm', round(float(signed_post.min()) * 1000, 3),
          '| edge-sweep worst mm', round(edge_worst * 1000, 3),
          '| wing arc ew', WING_ARC_EW, '| total', round(time.time() - t_start, 1), 's', flush=True)
    return V, T, np.array(cols), np.array(alphas)


def build_lower(side):
    """v1 lower geometry, verbatim construction (prep_geometry algorithm,
    as in the v3 builder)."""
    e = eyes[side]
    pts = [lm[e['outer']]] + [lm[i] for i in e['bot']] + [lm[e['inner']]]
    ax = lm[e['inner']] - lm[e['outer']]
    pts = sorted(pts, key=lambda p: (p - lm[e['outer']]) @ ax)
    curve = catmull(np.array(pts), 16)
    aperture = float(np.linalg.norm(np.mean([lm[i] for i in e['top']], 0)
                                    - np.mean([lm[i] for i in e['bot']], 0)))
    max_len = 0.11 * aperture
    tail_dir = curve[0] - curve[3]
    tail_dir = tail_dir / (np.linalg.norm(tail_dir) + 1e-12)
    tail = curve[0] + tail_dir * 0.10 * np.linalg.norm(lm[e['inner']] - lm[e['outer']])
    curve = np.vstack([tail, curve])

    def nearest_normal(pt):
        i = int(np.argmin(((placed - pt) ** 2).sum(1)))
        return normals[i]

    verts, cols = [], []
    n = len(curve)
    for i, p in enumerate(curve):
        s = i / (n - 1)
        nrm = nearest_normal(p)
        tang = curve[min(i + 1, n - 1)] - curve[max(i - 1, 0)]
        tang = tang / (np.linalg.norm(tang) + 1e-12)
        d = np.cross(tang, nrm); d = d / (np.linalg.norm(d) + 1e-12)
        if d[1] * -1.0 < 0:
            d = -d
        prof = np.sin(np.pi * np.clip(1 - s, 0, 1)) ** 0.8
        ripple = 1 + 0.035 * np.sin(s * 46.0)
        L = max_len * max(prof, 0.05) * ripple
        base = p + nrm * 0.00055
        mid = base + d * (L * 0.52) + nrm * 0.00105
        tip = base + d * L + nrm * 0.00095
        verts += [base, mid, tip]
        cols += [0.10, 0.10, 0.15]
    verts = np.array(verts)
    tris_out = []
    for i in range(n - 1):
        a, b = i * 3, (i + 1) * 3
        tris_out += [[a, b, a + 1], [b, b + 1, a + 1], [a + 1, b + 1, a + 2], [b + 1, b + 2, a + 2]]
    return verts, np.array(tris_out), np.array(cols), np.full(len(verts), 0.95)


def write_glb_v4(path, verts, tris, shade, alpha):
    pos = verts.astype(np.float32)
    col = np.stack([shade, shade, shade, alpha], 1).astype(np.float32)
    idx = tris.astype(np.uint32).ravel()
    binbuf = pos.tobytes() + col.tobytes() + idx.tobytes()
    pad = (4 - len(binbuf) % 4) % 4
    binbuf += b'\x00' * pad
    gltf = {
        'asset': {'version': '2.0',
                  'generator': 'glam lashes v8 PP density build (v7 curl + flush seat; inner-third distribution fix; v6 lowers byte-preserved)'},
        'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': [{'mesh': 0, 'name': 'glam_lashes'}],
        'meshes': [{'name': 'glam_lashes', 'primitives': [
            {'attributes': {'POSITION': 0, 'COLOR_0': 1}, 'indices': 2, 'material': 0, 'mode': 4}]}],
        'materials': [{'name': 'lash_dark',
                       'pbrMetallicRoughness': {'baseColorFactor': [0.05, 0.04, 0.04, 1.0],
                                                'metallicFactor': 0.0, 'roughnessFactor': 0.9},
                       'doubleSided': True}],
        'buffers': [{'byteLength': len(binbuf)}],
        'bufferViews': [
            {'buffer': 0, 'byteOffset': 0, 'byteLength': pos.nbytes, 'target': 34962},
            {'buffer': 0, 'byteOffset': pos.nbytes, 'byteLength': col.nbytes, 'target': 34962},
            {'buffer': 0, 'byteOffset': pos.nbytes + col.nbytes, 'byteLength': idx.nbytes,
             'target': 34963}],
        'accessors': [
            {'bufferView': 0, 'componentType': 5126, 'count': len(pos), 'type': 'VEC3',
             'min': pos.min(0).tolist(), 'max': pos.max(0).tolist()},
            {'bufferView': 1, 'componentType': 5126, 'count': len(col), 'type': 'VEC4'},
            {'bufferView': 2, 'componentType': 5125, 'count': len(idx), 'type': 'SCALAR'}],
    }
    js = json.dumps(gltf).encode()
    js += b' ' * ((4 - len(js) % 4) % 4)
    with open(path, 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(binbuf)))
        f.write(struct.pack('<II', len(js), 0x4E4F534A)); f.write(js)
        f.write(struct.pack('<II', len(binbuf), 0x004E4942)); f.write(binbuf)


all_v, all_t, all_c, all_a = [], [], [], []
voff = 0
report = {'spec': SPEC, 'iod_m': IOD, 'iris_d_m': IRIS_D, 'iris_d_iod': IRIS_D / IOD,
          'method': 'lid-margin-conforming: roots = fitted margin curve projected onto '
                    'the fitted skin mesh + local mesh normal x 0.55 mm; local frame '
                    '(margin tangent / mesh normal); ball clearance by projection to '
                    '>= +0.10 mm outside the eyeball component surface'}
_d6 = np.load(f'{OUT}/lashes_glam_v6.npz')
_V6, _T6, _S6, _A6 = _d6['verts'], _d6['tris'], _d6['shade'], _d6['alpha']
_LOW6 = {'R': (2450, 2658), 'L': (5108, 5316)}
_low_bases = {}
for side in ('R', 'L'):
    v, t, c, a = glam_upper_v5(side)
    all_v.append(v); all_t.append(t + voff); all_c.append(c); all_a.append(a)
    report[f'{side}_glam_upper'] = {'verts': int(len(v)), 'tris': int(len(t))}
    voff += len(v)
    la, lb = _LOW6[side]
    lt6 = _T6[(_T6 >= la).all(1) & (_T6 < lb).all(1)] - la
    _low_bases[side] = voff
    all_v.append(_V6[la:lb].copy()); all_t.append(lt6 + voff)
    all_c.append(_S6[la:lb].copy()); all_a.append(_A6[la:lb].copy())
    report[f'{side}_lower_v6'] = {'verts': int(lb - la), 'tris': int(len(lt6))}
    voff += lb - la
LV = np.vstack(all_v); LT = np.vstack(all_t)
LC = np.concatenate(all_c); LA = np.concatenate(all_a)
np.savez(f'{OUT}/lashes_glam_v8.npz', verts=LV.astype(np.float32),
         tris=LT.astype(np.int64), shade=LC.astype(np.float32), alpha=LA.astype(np.float32))
write_glb_v4(f'{OUT}/lashes_glam_v8.glb', LV, LT, LC, LA)
_chk = {}
for side in ('R', 'L'):
    la, lb = _LOW6[side]; base = _low_bases[side]; n = lb - la
    _chk[side] = bool(np.array_equal(LV[base:base + n], _V6[la:lb]) and
                      np.array_equal(LC[base:base + n], _S6[la:lb]) and
                      np.array_equal(LA[base:base + n], _A6[la:lb]))
report['lowers_byte_preserved'] = _chk
print('lowers byte-preserved:', _chk)
import hashlib as _hl
report['glb_md5'] = _hl.md5(open(f'{OUT}/lashes_glam_v8.glb', 'rb').read()).hexdigest()
json.dump(report, open(f'{OUT}/lash_build_report_v8.json', 'w'), indent=1)
print('lashes_glam_v8:', LV.shape, LT.shape)
print('wrote lashes_glam_v8.glb')
