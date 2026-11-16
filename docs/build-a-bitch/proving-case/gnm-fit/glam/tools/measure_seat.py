"""LASH SEAT MEASUREMENT — root-line vs fitted lid margin, per eye, full arc.

Geometry state = the PR #151 composite state: v3 identity params
(angel-fernandez-gnm-params-v3.json) + place_eyeballs, exactly as
render_composite.py / build_lashes_glam_v3.py build it.

Definitions (all computed from the fitted mesh, nothing hand-set):
  * LID MARGIN curve (per eye): the fitted GNM 68-landmark eye polygon
    (36-41 / 42-47) split into upper arc (corner->top->corner) and lower
    arc, Catmull-densified, every sample PROJECTED onto the fitted skin
    mesh surface (nearest point on skin triangles). The mesh's own
    aperture margin: the landmarks are barycentric points of this mesh,
    so the projected curve is the margin the mesh itself carries.
  * EYE FRAME (per eye): lat = inner-corner minus outer-corner (unit),
    up = head-up orthogonalised against lat, fwd = lat x up.
  * STATION PARAM u in [0,1]: 0 = outer corner, 1 = inner corner, by
    projection onto the corner chord (builders' convention).
  * ROOT RING of an asset: its ring-0 vertices (first ring emitted per
    station x row), recovered from the asset's own vertex ORDER
    (builders emit stations sequentially; counts verified against the
    builders' station/row structure; wing stations have u < 0).
  * SIGNED ROOT GAP at a root vertex: (root - margin(u_root)) decomposed
    in the eye frame: vertical (up, + = rides above the margin),
    forward (fwd, + = in front of the margin), lateral residual.
    |3D| = total distance to the margin curve at the same u.
  * ROOT TILT: angle between the margin tangent at u and the band's
    ring0->ring1 direction, projected into the (up, fwd) plane.
  * BALL CLEARANCE: signed distance of every upper-band vertex to the
    fitted eyeball component mesh (negative = inside the eyeball).
  * V1 NATURAL set measured the same way (contrast).

Usage: python3 measure_seat.py ASSET.npz [ASSET2.npz ...]
Writes lash_placement_measurements.json next to this script.
"""
import sys, json, struct
sys.path.insert(0, '/home/hatch/workspace/_gnmfit-20261109/stage/docs/build-a-bitch/tools/gnm')
sys.path.insert(0, '/home/hatch/workspace/_gnmfit2-20261109/work')
sys.path.insert(0, '/home/hatch/workspace/_gnmglam-20261109/work/build')
import numpy as np
from matched_camera_gate import load_container, forward, barycentric_points
from matched_camera_gate_v2 import place_eyeballs, vertex_normals

C = '/home/hatch/workspace/_gnmfit-20261109/stage/docs/build-a-bitch/tools/gnm/assets/gnm_head_web.bin'
P3 = '/home/hatch/workspace/_gnmcomposite-20261109/repo/docs/build-a-bitch/proving-case/gnm-fit/angel-fernandez-gnm-params-v3.json'
MM = 1000.0

meta, S = load_container(C)
idv = json.load(open(P3))['gnm']['identity']['coefficients']
template = forward(meta, S)
fitted = forward(meta, S, identity=idv)
placed, _off = place_eyeballs(fitted, template, S)
lm = barycentric_points(S, placed)
lm_t = barycentric_points(S, template)
IOD = float(np.linalg.norm(lm[36:42].mean(0) - lm[42:48].mean(0)))
tris = S['triangles'].astype(np.int64)
comp = S['component_id'].astype(int).ravel()
skin_tris = tris[(comp[tris] == 0).all(1)]
ball_tris = {1: tris[(comp[tris] == 1).all(1)], 2: tris[(comp[tris] == 2).all(1)]}
skin_normals = vertex_normals(placed, tris)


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


def nearest_on_mesh(P, tri_idx):
    """Nearest point on the given triangles of `placed` for each point in P.
    Returns (nearest_pts, dists, tri_ids). Vectorised barycentric closest
    point (Ericson RTCD 5.1.5) over all triangles at once."""
    A = placed[tri_idx[:, 0]]; B = placed[tri_idx[:, 1]]; Cc = placed[tri_idx[:, 2]]
    AB, AC = B - A, Cc - A
    d00 = np.einsum('ij,ij->i', AB, AB); d01 = np.einsum('ij,ij->i', AB, AC)
    d11 = np.einsum('ij,ij->i', AC, AC)
    den = d00 * d11 - d01 * d01
    den = np.where(den == 0, 1e-30, den)
    best_d = np.full(len(P), 1e18); best_p = np.zeros_like(P); best_t = np.zeros(len(P), int)
    for i, p in enumerate(P):
        AP = p - A
        d20 = np.einsum('ij,ij->i', AP, AB); d21 = np.einsum('ij,ij->i', AP, AC)
        v = np.clip((d11 * d20 - d01 * d21) / den, 0, 1)
        w = np.clip((d00 * d21 - d01 * d20) / den, 0, 1 - v)
        cand = A + AB * v[:, None] + AC * w[:, None]
        dd = np.linalg.norm(cand - p, axis=1)
        k = int(np.argmin(dd))
        best_d[i] = dd[k]; best_p[i] = cand[k]; best_t[i] = k
    return best_p, best_d, best_t


class Eye:
    def __init__(self, side, idxs):
        self.side = side
        e = eye_parts(idxs)
        self.e = e
        self.corner_o = lm[e['outer']]
        self.corner_i = lm[e['inner']]
        lat = self.corner_i - self.corner_o
        self.eye_w = float(np.linalg.norm(lat))
        self.lat = lat / self.eye_w
        up = np.array([0.0, 1.0, 0.0])
        up = up - self.lat * (up @ self.lat)
        self.up = up / np.linalg.norm(up)
        fwd = np.cross(self.lat, self.up)
        if fwd[2] < 0:
            fwd = -fwd
        self.fwd = fwd
        top_all = [lm[e['outer']]] + [lm[i] for i in e['top']] + [lm[e['inner']]]
        bot_all = [lm[e['outer']]] + [lm[i] for i in e['bot']] + [lm[e['inner']]]
        axv = self.corner_i - self.corner_o
        key = lambda P: float(((P - self.corner_o) @ axv) / (axv @ axv))
        self.top_curve_raw = catmull(np.array(sorted(top_all, key=key)), 24)
        self.bot_curve_raw = catmull(np.array(sorted(bot_all, key=key)), 24)
        # margin = densified landmark curve projected onto the fitted skin mesh
        self.top_curve, self.top_proj_d, _ = nearest_on_mesh(self.top_curve_raw, skin_tris)
        self.bot_curve, self.bot_proj_d, _ = nearest_on_mesh(self.bot_curve_raw, skin_tris)
        # mesh-native margin: nearest skin-mesh VERTEX to each landmark
        # (barycentric landmarks sit on their support triangles, so this
        # distance is the mesh's own discretisation scale near the eye)
        lm_all = [lm[e['outer']]] + [lm[i] for i in e['top']] + [lm[e['inner']]] \
            + [lm[i] for i in e['bot']]
        dv = np.linalg.norm(placed[None, :, :] - np.array(lm_all)[:, None, :], axis=2)
        self.mesh_margin_scale_mm = float(dv.min(1).max()) * MM
        # ball component for this eye (assign by proximity to eye centroid)
        ctr = lm[idxs].mean(0)
        cands = {}
        for cid, bt in ball_tris.items():
            cents = placed[bt].mean(1)
            cands[cid] = float(np.linalg.norm(cents - ctr, axis=1).min())
        self.ball_cid = min(cands, key=cands.get)
        self.ball_tris = ball_tris[self.ball_cid]
        ball_v = np.unique(self.ball_tris.ravel())
        self.ball_ctr = placed[ball_v].mean(0)
        # iris diameter from this eye's iris-material verts (render space)
        mat = S['material_id'].astype(int).ravel()
        uv_src = S['uv_source'].astype(np.int64)
        rv = placed[uv_src]; rm = mat[uv_src]
        sel = rv[rm == 5]
        d = np.linalg.norm(sel - lm_t[idxs].mean(0), axis=1)
        ip = sel[d < 0.02]
        self.iris_d = float(np.linalg.norm(ip.max(0) - ip.min(0))) if len(ip) else 0.19 * IOD

    def u_of(self, P):
        axv = self.corner_i - self.corner_o
        return float(((P - self.corner_o) @ axv) / (axv @ axv))

    def margin_at(self, u):
        """Upper margin curve point at chord-param u (curve arrays are
        arc-uniform enough: index by nearest chord-param sample)."""
        us = np.array([self.u_of(p) for p in self.top_curve])
        return self.top_curve[int(np.argmin(np.abs(us - u)))], us

    def margin_tangent(self, u):
        pts, us = self.top_curve, np.array([self.u_of(p) for p in self.top_curve])
        k = int(np.argmin(np.abs(us - u)))
        a = pts[max(k - 2, 0)]; b = pts[min(k + 2, len(pts) - 1)]
        t = b - a
        return t / (np.linalg.norm(t) + 1e-15)


EYES = {'R': Eye('R', list(range(36, 42))), 'L': Eye('L', list(range(42, 48)))}


def parse_glb(path):
    raw = open(path, 'rb').read()
    jl = struct.unpack('<I', raw[12:16])[0]
    gltf = json.loads(raw[20:20 + jl])
    off = 20 + jl
    bl = struct.unpack('<I', raw[off:off + 4])[0]
    binbuf = raw[off + 8:off + 8 + bl]
    acc = {name: i for i, a in enumerate(gltf['accessors']) for name in [a.get('name', '')]}
    prim = gltf['meshes'][0]['primitives'][0]
    attrs = prim['attributes']
    def read(ai, ncomp, dt):
        a = gltf['accessors'][ai]
        bv = gltf['bufferViews'][a['bufferView']]
        o = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
        return np.frombuffer(binbuf[o:o + a['count'] * ncomp * np.dtype(dt).itemsize],
                             dtype=dt).reshape(a['count'], ncomp)
    pos = read(attrs['POSITION'], 3, np.float32).astype(np.float64)
    col = read(attrs['COLOR_0'], 4, np.float32).astype(np.float64) if 'COLOR_0' in attrs else None
    aidx = gltf['accessors'][prim['indices']]
    bv = gltf['bufferViews'][aidx['bufferView']]
    o = bv.get('byteOffset', 0) + aidx.get('byteOffset', 0)
    dt = np.uint32 if aidx['componentType'] == 5125 else np.uint16
    tris = np.frombuffer(binbuf[o:o + aidx['count'] * np.dtype(dt).itemsize],
                         dtype=dt).reshape(-1, 3).astype(np.int64)
    return pos, tris, col, gltf


def seg_params(eye, P):
    """(u, tau) of points P: u = chord param along the corner axis;
    tau = position along the upper->lower margin segment AT THE SAME u
    (0 = on the upper margin curve, 1 = on the lower margin curve).
    ANCHOR: the segment is built from the CURVE POINTS M(u), B(u) in 3D
    (not from interpolated up/fwd coordinates — an earlier version of
    this function built the segment in the (up, fwd) plane but compared
    it against coordinates including z, which corrupted tau wherever the
    margin curve travels in z; fixed and validated: tau(margin pt)=0,
    tau(lower pt)=1, tau(root vert of a margin-conforming build) ~ 0)."""
    P = np.asarray(P, float)
    rel = P - eye.corner_o
    uu = (rel @ eye.lat) / eye.eye_w
    taus = np.zeros(len(P))
    bot_us = np.array([eye.u_of(p) for p in eye.bot_curve])
    for j in range(len(P)):
        u = float(uu[j])
        M, _ = eye.margin_at(u)
        B = eye.bot_curve[int(np.argmin(np.abs(bot_us - u)))]
        seg = B - M
        taus[j] = float((P[j] - M) @ seg / (seg @ seg + 1e-18))
    return uu, taus


def root_gap_report(eye, roots, u_targets=None):
    """roots: (n,3) ring-0 (station root) verts of one eye's upper band.
    Decomposition, all from the 3D segment M(u)->B(u) (upper margin
    curve point to lower margin curve point at the same u):
      gap_along_lid_mm: signed distance of the root measured ALONG the
        segment from M(u), projected (tau x |segment|); + = the root
        sits BELOW the upper margin, inside the aperture. A root ON the
        margin reads ~0 (the 0.55 mm root offset along the mesh normal
        contributes only its small along-segment component).
      gap_fwd_mm: component of (root - M(u)) along the eye-frame fwd.
      gap_3d_mm: |root - M(u)|, the total distance to the margin curve.
    """
    rows = []
    if not len(roots):
        return rows
    roots = np.asarray(roots, float)
    uu, taus = seg_params(eye, roots)
    bot_us = np.array([eye.u_of(p) for p in eye.bot_curve])
    for j, p in enumerate(roots):
        u = float(uu[j])
        m, _ = eye.margin_at(u)
        mb = eye.bot_curve[int(np.argmin(np.abs(bot_us - u)))]
        ap_h = float(np.linalg.norm(m - mb))
        along = float(taus[j]) * ap_h * MM
        d = p - m
        rows.append(dict(u=round(u, 3),
                         gap_along_lid_mm=round(along, 3),
                         gap_fwd_mm=round(float(d @ eye.fwd) * MM, 3),
                         gap_up_mm=round(float(d @ eye.up) * MM, 3),
                         gap_3d_mm=round(float(np.linalg.norm(d)) * MM, 3)))
    return rows


def ball_clearance(eye, verts):
    near, dist, tid = nearest_on_mesh(verts, eye.ball_tris)
    A = placed[eye.ball_tris[tid, 0]]; B = placed[eye.ball_tris[tid, 1]]; Cc = placed[eye.ball_tris[tid, 2]]
    n = np.cross(B - A, Cc - A)
    n = n / (np.linalg.norm(n, axis=1)[:, None] + 1e-15)
    signed = np.where(np.einsum('ij,ij->i', verts - near, n) < 0, -dist, dist)
    return signed


def analyse_asset(name, npz_path=None, glb_path=None, structure=None):
    """structure: dict describing vertex layout for root recovery."""
    if glb_path:
        V, T, Col, _ = parse_glb(glb_path)
    else:
        d = np.load(npz_path)
        V = d['verts'].astype(np.float64)
    out = {'asset': name, 'n_verts': int(len(V))}
    for side in ('R', 'L'):
        eye = EYES[side]
        blk = structure[side]
        lo = blk['root_idx']  # indices of ring-0 verts, ordered as emitted
        roots = V[lo]
        rep = root_gap_report(eye, roots)
        lid = [r for r in rep if -0.02 <= r['u'] <= 1.02]
        wing = [r for r in rep if r['u'] < -0.02]
        def agg(rows, k):
            v = np.array([r[k] for r in rows]) if rows else np.array([np.nan])
            return dict(median=round(float(np.median(v)), 3), mean=round(float(np.mean(v)), 3),
                        min=round(float(np.min(v)), 3), max=round(float(np.max(v)), 3))
        blk_verts = V[blk['all_idx']]
        clr = ball_clearance(eye, blk_verts)
        out[side] = dict(
            iris_d_mm=round(eye.iris_d * MM, 3), eye_w_mm=round(eye.eye_w * MM, 3),
            margin_projection_mm=dict(max=round(float(eye.top_proj_d.max()) * MM, 4),
                                      mean=round(float(eye.top_proj_d.mean()) * MM, 4)),
            root_gap_lid=rep and dict(
                up=agg(lid, 'gap_up_mm'), fwd=agg(lid, 'gap_fwd_mm'), d3=agg(lid, 'gap_3d_mm')),
            root_gap_profile=[r for r in rep if -0.02 <= r['u'] <= 1.02],
            wing_stations=[r for r in rep if r['u'] < -0.02],
            ball_clearance_mm=dict(min=round(float(clr.min()) * MM, 3),
                                   n_inside=int((clr < 0).sum()),
                                   n_verts=int(len(clr))),
        )
    return out


def split_blocks(V, T, side_of):
    """Split an asset into per-eye upper-band triangle blocks by position:
    tris whose centroid is within 22 mm of an eye centroid and whose verts
    sit ABOVE the lower rim in the eye frame (upper band incl. wing).
    Returns {side: {'tris': tris, 'verts': verts}} in emission-neutral form."""
    cents = V[T].mean(1)
    out = {}
    for side, eye in EYES.items():
        ctr = lm[list(range(36, 42)) if side == 'R' else list(range(42, 48))].mean(0)
        d = np.linalg.norm(cents - ctr, axis=1)
        cand = np.where(d < 0.022)[0]
        keep = []
        for ti in cand:
            vs = V[T[ti]]
            rel = vs - eye.corner_o
            v_up = rel @ eye.up
            v_lat = rel @ eye.lat
            # upper band: mostly above the corner chord line, lateral within
            # wing reach + eye width
            if (v_up > -0.0015).mean() >= 2 / 3 and v_lat.min() > -0.75 * eye.eye_w \
                    and v_lat.max() < 1.1 * eye.eye_w:
                keep.append(ti)
        tt = T[np.array(keep, dtype=int)] if keep else np.zeros((0, 3), int)
        vv = np.unique(tt.ravel()) if len(tt) else np.zeros(0, int)
        out[side] = dict(tris=tt, verts=vv)
    return out


def station_roots(V, blk_tris, blk_verts, eye):
    """Root recovery from pure geometry: builders emit the band as ribbon
    stations x rows x rings; the ROOT ring is the ring whose verts lie
    INSIDE THE APERTURE (tau in [0, 1.1]) at the station's u — strands
    are rooted on the upper margin (tau 0) and their first ring sits in
    the aperture span, while every higher ring has tau < -0.1. Keep, per
    u-slice, all block verts with tau in [-0.1, 1.1] (root ring +
    aperture-crossing verts); the gap battery then reports the root
    ring's own tau stats from the same set (min-tau cluster)."""
    bv = V[blk_verts]
    if not len(bv):
        return []
    uu, taus = seg_params(eye, bv)
    cand = []
    for j in range(len(bv)):
        if -0.02 <= uu[j] <= 1.02 and -0.1 <= taus[j] <= 1.1:
            cand.append((int(blk_verts[j]), float(uu[j]), float(taus[j])))
    out = []
    for b in range(27):
        lo, hi = b / 27, (b + 1) / 27
        sel = [c for c in cand if lo <= c[1] < hi]
        if not sel:
            continue
        tmin = min(c[2] for c in sel)
        out += [c for c in sel if c[2] <= tmin + 0.22]
    return out


def analyse_asset2(name, V, T):
    out = {'asset': name, 'n_verts': int(len(V))}
    blocks = split_blocks(V, T, None)
    for side, eye in EYES.items():
        blk = blocks[side]
        cand = station_roots(V, blk['tris'], blk['verts'], eye)
        roots = np.array([V[vi] for vi, _, _ in cand]) if cand else np.zeros((0, 3))
        rep = root_gap_report(eye, roots) if len(roots) else []
        lid = [r for r in rep if -0.02 <= r['u'] <= 1.02]
        wing_roots = []
        if len(blk['verts']):
            wv = V[blk['verts']]
            wu, _ = seg_params(eye, wv)
            wsel = wv[wu < -0.02]
            if len(wsel):
                wr = root_gap_report(eye, wsel[np.argsort(seg_params(eye, wsel)[0])][:60])
                wing_roots = [r for r in wr if r['u'] < -0.02]
        def agg(rows, k):
            v = np.array([r[k] for r in rows]) if rows else np.array([np.nan])
            return dict(median=round(float(np.median(v)), 3), mean=round(float(np.mean(v)), 3),
                        min=round(float(np.min(v)), 3), max=round(float(np.max(v)), 3))
        clr = ball_clearance(eye, V[blk['verts']]) if len(blk['verts']) else np.array([np.nan])
        # tilt: block verts grouped in 27 u-bins; per bin, direction from the
        # bin's lowest-up verts (root zone) to highest (tips) vs margin normal
        tilt_rows = []
        bv = V[blk['verts']]
        if len(bv):
            rel = bv - eye.corner_o
            uu = (rel @ eye.lat) / eye.eye_w
            vv = rel @ eye.up
            for b in range(27):
                m = (uu >= b / 27) & (uu < (b + 1) / 27)
                if m.sum() < 8:
                    continue
                pts = bv[m]
                o = np.argsort(pts @ eye.up)
                root_c = pts[o[:max(3, len(pts) // 8)]].mean(0)
                tip_c = pts[o[-max(3, len(pts) // 8):]].mean(0)
                dvec = tip_c - root_c
                ang_band = np.degrees(np.arctan2(dvec @ eye.fwd, dvec @ eye.up))
                mt = eye.margin_tangent((b + 0.5) / 27)
                # margin "up" reference: surface-ish normal direction of the
                # lid at u = rotate tangent by +90 deg in (lat, up) plane
                nrm = eye.up - mt * (eye.up @ mt)
                nrm = nrm / (np.linalg.norm(nrm) + 1e-15)
                ang_ref = np.degrees(np.arctan2(nrm @ eye.fwd, nrm @ eye.up))
                tilt_rows.append(dict(u=round((b + 0.5) / 27, 3),
                                      band_tilt_deg=round(float(ang_band), 2),
                                      margin_normal_tilt_deg=round(float(ang_ref), 2),
                                      tilt_delta_deg=round(float(ang_band - ang_ref), 2)))
        out[side] = dict(
            iris_d_mm=round(eye.iris_d * MM, 3), eye_w_mm=round(eye.eye_w * MM, 3),
            margin_projection_mm=dict(max=round(float(eye.top_proj_d.max()) * MM, 4),
                                      mean=round(float(eye.top_proj_d.mean()) * MM, 4)),
            n_root_candidates=int(len(cand)),
            root_gap_lid=dict(along_lid=agg(lid, 'gap_along_lid_mm'),
                              fwd=agg(lid, 'gap_fwd_mm'),
                              up=agg(lid, 'gap_up_mm'),
                              d3=agg(lid, 'gap_3d_mm')) if lid else None,
            root_gap_profile=lid,
            wing_stations=wing_roots,
            tilt_profile=tilt_rows,
            ball_clearance_mm=dict(min=round(float(np.nanmin(clr)) * MM, 3),
                                   n_inside=int((clr < 0).sum()),
                                   n_verts=int(len(clr))),
        )
    return out


if __name__ == '__main__':
    print('IOD mm', round(IOD * MM, 3))
    results = {'IOD_mm': round(IOD * MM, 3), 'assets': {}}
    jobs = [
        ('lashes_glam_v4seat (placement fix, CANDIDATE)',
         '/home/hatch/workspace/_gnmglam-20261109/work/lashseat/lashes_glam_v4seat.glb'),
        ('lashes_glam_v3seat (PR #151, LANDED)',
         '/home/hatch/workspace/_gnmglam-20261109/work/lashseat/lashes_glam_v3seat_main.glb'),
        ('lashes_glam (PR #149)',
         '/home/hatch/workspace/_gnmglam-20261109/stage2/glam/lashes_glam.glb'),
        ('lashes v1 natural (PR #145)',
         '/home/hatch/workspace/_gnmglam-20261109/work/build/lashes.glb'),
    ]
    for name, path in jobs:
        V, T, Col, _ = parse_glb(path)
        r = analyse_asset2(name, V, T)
        results['assets'][name] = r
        for s in ('R', 'L'):
            rr = r[s]
            print(name, s, 'roots', rr['n_root_candidates'],
                  'gap_along med', rr['root_gap_lid']['along_lid']['median'] if rr['root_gap_lid'] else None,
                  'gap_fwd med', rr['root_gap_lid']['fwd']['median'] if rr['root_gap_lid'] else None,
                  'ball inside', rr['ball_clearance_mm'])
    json.dump(results, open('/home/hatch/workspace/_gnmglam-20261109/work/lashseat/'
                            'lash_placement_measurements.json', 'w'), indent=1)
    print('wrote lash_placement_measurements.json')
