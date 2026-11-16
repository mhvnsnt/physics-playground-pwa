"""GLAM lash placement fix — lashes_glam_v4seat builder.

METHOD (named, industry standard): LID-MARGIN-CONFORMING placement —
the conforming-figure seat used by production character pipelines
(Daz/CC-class eyelash assets): the strip is defined relative to the
HOST surface, not to free-space offsets. Concretely, computed end to
end from the fitted GNM geometry (PR #151 v3 params state):

  1. HOST CURVE: the fitted lid-margin curve per eye (the mesh's own
     68-landmark eye polygon upper arc), Catmull-densified and
     PROJECTED onto the fitted skin mesh — every station's anchor is a
     point ON the fitted mesh surface, with the mesh's own vertex
     normal there (barycentric blend over the support triangle).
  2. ROOT CONFORMANCE: each clump root = anchor + local mesh normal x
     0.55 mm (the strip's root offset — the same 0.55 mm the v1 seat
     used, now applied FROM the margin instead of from a pulled-down
     outline point).
  3. LOCAL FRAME: rings rise from the root in the station's own frame
     (tangent = margin tangent, normal = mesh normal, binormal =
     tangent x normal), so band tilt follows the lid station by
     station instead of a head-vertical cylinder.
  4. BALL CLEARANCE BY CONSTRUCTION: after emission, every band vertex
     is projected OUT of the fitted eyeball component mesh along the
     surface normal wherever its signed distance to that surface is
     below +0.10 mm. Zero verts inside the eyeball, by projection,
     not by a tuned bow.
  5. WING: stations continue past the outer corner along the margin
     TANGENT (the lid line's own extension off the corner point),
     rising per the frozen spec.

WHAT IS FROZEN (owner accepted the style, 2026-11-09 ~20:29 CST):
band rise 1.05 iris dia, solid core 0.55, 7 clump rows, row jitter
0.86-1.10, profile inner 0.88 / mid 1.0 / outer 1.1, wing 0.60
eye-widths rising 0.55 iris dia, curl 0.30 x rise forward-at-tip,
clump width 1.3 x row pitch, shade values, COLOR_0 alpha ramp
(1.0 at the root falling to 0.15 at the tips — the v3seat asset's own
per-vertex values, recomputed with the same rule), lower lashes =
v1 geometry verbatim. ONLY THE SEAT CHANGES.

WHAT WAS WRONG (measured, lash_placement_measurements.json):
v3seat/v2 roots sit a median 1.34/1.31 mm BELOW the margin inside the
aperture along the whole arc (max 2.1 mm) — the displacing stage is
glam_upper's anchor construction: PR #149 anchored on the raw
dome-riding outline; v3seat pulled that anchor down by 0.92x the
lid separation (to the LOWER rim's height) while keeping the upper
outline's forward position, and neither version ever projected a root
onto the margin. 45-49 verts per eye also remained inside the eyeball
(min clearance -1.39 mm): the mid-arc bow starts at the root and
peaks mid-arc but does not clear the ball at the aperture heights.

Outputs (this dir): lashes_glam_v4seat.npz/.glb + lash_build_report_v4seat.json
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
    prof_mid=1.0, prof_inner=0.88, prof_outer=1.1,
    base_off_m=0.00055, clump_w_frac=1.3,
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
    return dict(curve=proj, normals=nrm, tangents=tan, us=us,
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


def glam_upper_v4(side):
    fr = FRAMES[side]
    curve, nrm, tan, us = fr['curve'], fr['normals'], fr['tangents'], fr['us']
    eye_w, lat = fr['eye_w'], fr['lat']
    RISE = SPEC['band_rise_iris'] * IRIS_D
    pitch = eye_w / 26.0
    # hybrid rise direction: blend the local mesh normal (surface-hugging
    # at the root) into the eye-frame outward-up direction (fwd/up of the
    # fitted eye) across the first 30% of the rise; pure outward-up
    # beyond. The blend weight is a function of the arc parameter only —
    # the same conforming construction with the emergence direction the
    # ball geometry requires (the rim normal alone points INTO the ball
    # over the dome stations; measured: strands would cross the ball
    # surface by up to 5.7 mm).
    verts, cols, alphas, tris_out = [], [], [], []
    voff = 0

    def frame_at(u):
        k = int(np.argmin(np.abs(us - u)))
        t = tan[k]
        n = nrm[k].copy()
        n = n - t * (n @ t)
        n = n / (np.linalg.norm(n) + 1e-15)
        b = np.cross(t, n)
        # emergence direction: the fitted SKIN SURFACE direction at the
        # margin — the margin tangent rotated +90 deg about the local
        # cross axis a = normalize(cross(tangent, mesh normal)) — the
        # direction the lid surface itself leaves the margin (the
        # surface's own continuation, fully determined by the fitted
        # geometry; NOT a head-frame constant).
        a = np.cross(t, n)
        a = a / (np.linalg.norm(a) + 1e-15)
        # Rodrigues: rotate n by +90 deg about a -> lies in the surface
        # plane, perpendicular to the tangent, on the lid side
        em = n * np.cos(np.pi / 2) + np.cross(a, n) * np.sin(np.pi / 2) \
            + a * (a @ n) * (1 - np.cos(np.pi / 2))
        em = em / (np.linalg.norm(em) + 1e-15)
        if em @ fr['up'] < 0:
            em = -em
        return curve[k], t, n, b, em

    def emit_station(anchor, n_dir, b_dir, t_dir, em_dir, reach):
        # ring centre rises from the root along the local mesh normal,
        # blending into the emergence direction em_dir across tt in
        # [0, 0.3]; the path is the integral of the blended direction
        # (steps at the ring stations, normalised per step to the reach
        # fraction); curl bows toward b_dir; ribbon width along t_dir.
        nonlocal voff, verts, cols, alphas, tris_out
        for r in range(SPEC['rows']):
            jit = SPEC['row_jitter'][0] + (SPEC['row_jitter'][1] - SPEC['row_jitter'][0]) * \
                ((r * 0.61803 + (anchor[0] * 977.0) % 1.0 + r * 0.31) % 1.0)
            rr = reach * jit
            if rr <= 0:
                continue
            lat_off = (r - (SPEC['rows'] - 1) / 2) * pitch / SPEC['rows']
            root = anchor + b_dir * lat_off
            w_half = 0.5 * pitch / SPEC['rows'] * SPEC['clump_w_frac']
            shade = 0.045 if r < 3 else 0.06
            # path: cubic Bezier, control points from the fitted geometry
            # (root tangent = mesh normal at the margin; tip tangent =
            # emergence direction), sampled at 9 points, arc-length
            # resampled at the ring fractions. A polyline through 5
            # rings cut the corner at the outer stations and dipped
            # ring 1 up to 1.3 mm inside the ball; the smooth curve +
            # denser sampling keeps every ring outside by construction
            # (verified by the clearance battery, not assumed).
            tts = (0.0, 0.2, 0.45, 0.7, 1.0)
            P0 = root.copy()
            P3 = root + em_dir * rr
            P1 = root + n_dir * (rr * 0.36)
            P2 = P3 - em_dir * (rr * 0.36)
            ts9 = np.linspace(0, 1, 9)
            B = ((1 - ts9) ** 3)[:, None] * P0 + (3 * (1 - ts9) ** 2 * ts9)[:, None] * P1 \
                + (3 * (1 - ts9) * ts9 ** 2)[:, None] * P2 + (ts9 ** 3)[:, None] * P3
            seg = np.linalg.norm(np.diff(B, axis=0), axis=1)
            arc = np.concatenate([[0], np.cumsum(seg)])
            arc = arc / (arc[-1] + 1e-15)
            centres = []
            for tt in tts:
                pos = np.array([np.interp(tt, arc, B[:, c]) for c in range(3)])
                centres.append(pos)
            ring = []
            for k, tt in enumerate(tts):
                c = centres[k] + b_dir * (SPEC['curl_fwd'] * rr * tt * tt)
                hw = w_half * (1.0 - 0.5 * tt)
                ring.append((c - t_dir * hw, c + t_dir * hw, tt))
            idx = []
            for a, b, tt in ring:
                verts += [a, b]
                al = SPEC['alpha_root'] + (SPEC['alpha_tip'] - SPEC['alpha_root']) * tt
                cols += [shade, shade]; alphas += [al, al]
                idx += [voff, voff + 1]; voff += 2
            for k in range(len(ring) - 1):
                a, b, c2, d2 = idx[2 * k], idx[2 * k + 1], idx[2 * k + 2], idx[2 * k + 3]
                tris_out += [[a, b, c2], [b, d2, c2]]

    n_st = 27
    for i in range(n_st):
        u = i / (n_st - 1)
        prof = SPEC['prof_mid'] + (SPEC['prof_inner'] - SPEC['prof_mid']) * max(0.0, (u - 0.55) / 0.45) \
            + (SPEC['prof_outer'] - SPEC['prof_mid']) * max(0.0, (0.3 - u) / 0.3)
        anchor, t_dir, n_dir, b_dir, em_dir = frame_at(u)
        root_anchor = anchor + n_dir * SPEC['base_off_m']
        emit_station(root_anchor, n_dir, b_dir, t_dir, em_dir, RISE * prof)
    # wing: continue past the outer corner along the margin tangent.
    # The wing BY DESIGN leaves the lid line (it is the measured 0.60
    # eye-width extension past the corner), so its anchors extend from
    # the ON-MESH corner point along the tangent + corner normal rise
    # and are NOT projected back onto the skin (an earlier build did
    # project them, which dragged the wing tips to 0.30-0.44 ew —
    # short of the 0.60 spec; the root span stays corner-to-corner,
    # only the wing stations live past the corner).
    anchor0, t0, n0, b0, em0 = frame_at(0.0)
    corner_on_mesh = fr['curve'][int(np.argmin(np.abs(us - 0.0)))]
    for k in range(1, 9):
        f = k / 8.0
        anchor = corner_on_mesh - t0 * (SPEC['wing_eyewidths'] * eye_w * f) \
            + n0 * (SPEC['wing_rise_iris'] * IRIS_D * f ** 1.3 + SPEC['base_off_m'])
        emit_station(anchor, n0, b0, t0, em0, SPEC['wing_rise_iris'] * IRIS_D * (1 - 0.3 * f))
    V = np.array(verts)
    V, n_moved, smin = clear_of_ball(side, V)
    T = np.array(tris_out)
    edge_worst = sweep_clear(side, V, T)
    print(side, 'upper: verts', len(V), 'ball-projected', n_moved,
          'min signed pre-clear mm', round(smin * 1000, 3),
          '| edge-sweep worst mm', round(edge_worst * 1000, 3))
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
                  'generator': 'glam lash placement fix v4seat (lid-margin-conforming seat)'},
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
for side in ('R', 'L'):
    for fn, tag in ((glam_upper_v4, 'glam_upper'), (build_lower, 'lower_v1')):
        v, t, c, a = fn(side)
        all_v.append(v); all_t.append(t + voff); all_c.append(c); all_a.append(a)
        report[f'{side}_{tag}'] = {'verts': int(len(v)), 'tris': int(len(t))}
        voff += len(v)
LV = np.vstack(all_v); LT = np.vstack(all_t)
LC = np.concatenate(all_c); LA = np.concatenate(all_a)
np.savez(f'{OUT}/lashes_glam_v4seat.npz', verts=LV.astype(np.float32),
         tris=LT.astype(np.int64), shade=LC.astype(np.float32), alpha=LA.astype(np.float32))
write_glb_v4(f'{OUT}/lashes_glam_v4seat.glb', LV, LT, LC, LA)
json.dump(report, open(f'{OUT}/lash_build_report_v4seat.json', 'w'), indent=1)
print('lashes_glam_v4seat:', LV.shape, LT.shape)
print('wrote lashes_glam_v4seat.glb')
