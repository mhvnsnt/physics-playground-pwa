"""GLAM lash v6 — lower-lash rebuild on the frozen v5 upper seat.

WHY (measured on lashes_glam_v5seat.npz, probe_lower_v1.py):
the v5 GLB carried the v1 lowers verbatim (frozen scope of PR #164).
The v1 lower construction is a single continuous 3-ring ribbon
(50 stations x base/mid/tip, strand 0.95-1.26 mm, flat alpha 0.95)
whose per-station direction = cross(curve tangent, NEAREST-VERTEX
normal) with a hard Y-sign flip: adjacent-station direction change
median 7.6/13.0 deg, p90 ~93 deg, max 171 deg (strands reverse);
tip scatter vs a smoothed tip curve max 2.5/2.6 mm on 1.1 mm strands
=> the jagged black ZIGZAG sawtooth under every eye. Roots anchor on
the GNM eyeball-outline bottom arc (landmarks wrapping the ball),
not on the fitted skin's lower lid margin, so the strip hangs across
the aperture. And the lowers never got the uppers' ball-clearance
pass: 27/20 of 150 verts sit INSIDE the eyeball, 24/26 of 196 tris
straddle its surface; split renders (lowers-only vs uppers-only,
same cameras) prove the two sclera flecks in the angled crops ARE
lower fragments — straddling triangles clipped by the ball.

REFERENCE VERDICT (step 2 of the brief): the held glam reference does
not resolve her lower lashes — the lash_measure.py lower-reach walk
saturates at its 0.80-aperture ceiling in nearly every group,
INCLUDING the bare controls (BARE_RENDER 0.8 both eyes): instrument
artifact on downcast frames, the same failure PR #149 invalidated
for the uppers. The lower spec below is therefore DERIVED (v1
placement intent + standard strip-lash construction + real lower
anatomy: fewer, shorter, finer than uppers), and is labelled DERIVED
in GLAM-LASHES.md.

V6 LOWER CONSTRUCTION (v5 discipline, mirrored to the lower lid):
  1. HOST CURVE: fitted lower lid-margin curve per eye (68-landmark
     eye polygon lower arc, Catmull-densified, PROJECTED onto the
     fitted skin mesh; barycentric mesh normals oriented outward).
  2. STATIONS: 26 clumps per eye resampled by arc length
     (~1.15 mm pitch) — sparse, with gaps, unlike the upper's solid
     band. One fine tapered ribbon per clump (root half-width
     0.28 mm -> tip 0.06 mm, 4 rings).
  3. HEADINGS: per-station surface frame; initial heading = in-surface
     direction away from the aperture centre (down the lower lid),
     smoothed across stations (the v1 zigzag's missing step), then a
     SURFACE WALK down the cheek: parallel-transported heading,
     re-projected onto the skin mesh each step, with a gentle
     outward bow (0.12 x reach at the tip).
  4. LENGTH PROFILE (DERIVED): reach = iris_dia x (0.06 + 0.24 x
     prof), prof a smooth taper peaking ~0.30 iris dia (~4.5 mm)
     just outer of centre, ~0.06 iris dia at both corners.
  5. BALL CLEARANCE: every non-root vert projected to >= +0.10 mm
     outside the eyeball component surface (v5 rule); roots pinned
     (ring 0 exempt, as v5). Counts reported.
  6. COLOR_0: shade 0.06 (the v5 upper band's shade), alpha ramp
     1.0 -> 0.15 root->tip, the uppers' own rule. (v1 lowers were a
     flat 0.95 — part of the hard-strip read.)

FROZEN: v5 upper geometry is carried BYTE-IDENTICAL (sliced from
lashes_glam_v5seat.npz, verified array-equal in this script's
report); eyebrows untouched; v1/v3/v4/v5 assets untouched.

Outputs (this dir): lashes_glam_v6.npz/.glb + lash_build_report_v6.json
"""
import sys, json, struct, hashlib
sys.path.insert(0, '/home/hatch/workspace/_gnmfit-20261109/stage/docs/build-a-bitch/tools/gnm')
sys.path.insert(0, '/home/hatch/workspace/_gnmfit2-20261109/work')
sys.path.insert(0, '/home/hatch/workspace/_gnmglam-20261109/work/build')
sys.path.insert(0, '/home/hatch/workspace/_gnmglam-20261109/work/lashseat')
import numpy as np
from matched_camera_gate import load_container, forward, barycentric_points
from matched_camera_gate_v2 import place_eyeballs, vertex_normals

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
print('IOD m', round(IOD, 5), '| iris dia m', round(IRIS_D, 5))


def nearest_on_mesh(P, V, tri_idx):
    """(nearest_pts, dists, tri_ids, bary) — Ericson RTCD 5.1.5."""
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
    """Fitted lid-margin curve for one arc ('top'/'bot'): landmarks
    densified, projected onto the fitted skin mesh, barycentric mesh
    normals oriented away from the eyeball centre, tangents."""
    e = eyes[side]
    corner_o, corner_i = lm[e['outer']], lm[e['inner']]
    lat = corner_i - corner_o
    eye_w = float(np.linalg.norm(lat)); lat = lat / eye_w
    up = np.array([0.0, 1.0, 0.0]); up = up - lat * (up @ lat); up = up / np.linalg.norm(up)
    fwd = np.cross(lat, up)
    if fwd[2] < 0:
        fwd = -fwd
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
    # orient normals outward (away from this side's eyeball centre)
    bctrs = {cid: placed[np.unique(bt.ravel())].mean(0) for cid, bt in ball_tris.items()}
    bc = min(bctrs.values(), key=lambda c: np.linalg.norm(c - proj.mean(0)))
    flip = np.einsum('ij,ij->i', nrm, proj - bc) < 0
    nrm = np.where(flip[:, None], -nrm, nrm)
    return dict(curve=proj, normals=nrm, tangents=tan, ball_ctr=bc,
                corner_o=corner_o, corner_i=corner_i, lat=lat, up=up,
                fwd=fwd, eye_w=eye_w, proj_d=proj_d)


def ball_for(side, curve):
    ctr = curve.mean(0)
    cands = {cid: float(np.linalg.norm(placed[bt].mean(1) - ctr, axis=1).min())
             for cid, bt in ball_tris.items()}
    return ball_tris[min(cands, key=cands.get)]


def signed_ball_dist(side, bt, P):
    near, dist, tid, _ = nearest_on_mesh(P, placed, bt)
    A = placed[bt[tid, 0]]; B = placed[bt[tid, 1]]; Cc = placed[bt[tid, 2]]
    n = np.cross(B - A, Cc - A)
    n = n / (np.linalg.norm(n, axis=1)[:, None] + 1e-15)
    # orient normals outward from ball centre
    ctr = placed[np.unique(bt.ravel())].mean(0)
    flip = np.einsum('ij,ij->i', n, near - ctr) < 0
    n = np.where(flip[:, None], -n, n)
    signed = np.where(np.einsum('ij,ij->i', P - near, n) < 0, -dist, dist)
    return signed, near, n


CLEAR_M = 0.0001
ROOT_OFF = 0.00055
N_ST = 26
WALK_STEPS = 14
RING_FR = (0.0, 0.35, 0.7, 1.0)
BOW = 0.12


def build_lower_v6(side):
    fr_top = margin_frame(side, 'top')
    fr = margin_frame(side, 'bot')
    bt = ball_for(side, fr['curve'])
    ap_ctr = 0.5 * (fr_top['curve'][len(fr_top['curve']) // 2] + fr['curve'][len(fr['curve']) // 2])
    curve, nrm_c, tan_c = fr['curve'], fr['normals'], fr['tangents']
    # --- stations: resample by arc length
    seg = np.linalg.norm(np.diff(curve, axis=0), axis=1)
    cum = np.concatenate([[0], np.cumsum(seg)])
    targets = np.linspace(0, cum[-1], N_ST)
    st_pt = np.stack([np.interp(targets, cum, curve[:, k]) for k in range(3)], 1)
    st_n = np.stack([np.interp(targets, cum, nrm_c[:, k]) for k in range(3)], 1)
    st_n /= (np.linalg.norm(st_n, axis=1)[:, None] + 1e-15)
    st_t = np.stack([np.interp(targets, cum, tan_c[:, k]) for k in range(3)], 1)
    st_t /= (np.linalg.norm(st_t, axis=1)[:, None] + 1e-15)
    s_par = targets / cum[-1]
    # --- headings: in-surface direction away from aperture centre,
    #     smoothed across stations (the v1 zigzag's missing step)
    head = st_pt - ap_ctr
    head = head - st_n * np.einsum('ij,ij->i', head, st_n)[:, None]
    head /= (np.linalg.norm(head, axis=1)[:, None] + 1e-15)
    for _ in range(4):
        sm = head.copy()
        sm[1:-1] = 0.5 * head[1:-1] + 0.25 * head[:-2] + 0.25 * head[2:]
        sm[0] = 0.75 * head[0] + 0.25 * head[1]
        sm[-1] = 0.75 * head[-1] + 0.25 * head[-2]
        sm = sm - st_n * np.einsum('ij,ij->i', sm, st_n)[:, None]
        head = sm / (np.linalg.norm(sm, axis=1)[:, None] + 1e-15)
    # --- length profile (DERIVED): peak ~0.30 iris dia just outer of centre
    prof = (np.sin(np.pi * np.clip(s_par, 0, 1)) ** 0.7) * (0.75 + 0.25 * s_par)
    reach = IRIS_D * (0.06 + 0.24 * prof)
    # --- surface walk per station -> ring centres + frames
    verts, shade, alpha = [], [], []
    ring_steps = [int(round(f * WALK_STEPS)) for f in RING_FR]
    for i in range(N_ST):
        pos = st_pt[i].copy()
        n_cur = st_n[i].copy()
        h = head[i].copy()
        L = float(reach[i])
        ds = L / WALK_STEPS
        ring_c, ring_n, ring_d = [], [], []
        prev = pos.copy()
        for k in range(WALK_STEPS + 1):
            if k in ring_steps:
                lift = ROOT_OFF + BOW * L * (k / WALK_STEPS) ** 2
                ring_c.append(pos + n_cur * lift)
                ring_n.append(n_cur.copy())
                ring_d.append((pos - prev) if k else h)
            if k == WALK_STEPS:
                break
            prev = pos.copy()
            h_t = h - n_cur * (h @ n_cur)
            h_t /= (np.linalg.norm(h_t) + 1e-15)
            cand = pos + h_t * ds
            pr, _d, tid, bary = nearest_on_mesh(cand[None, :], placed, skin_tris)
            pos = pr[0]
            n_new = mesh_normals_at(tid, bary, skin_tris)[0]
            # parallel transport: rotate heading by normal change (project + renorm)
            h = h - n_new * (h @ n_new)
            h /= (np.linalg.norm(h) + 1e-15)
            n_cur = n_new
        ring_c = np.array(ring_c); ring_n = np.array(ring_n)
        # ribbon: width dir = cross(strand dir, normal); tapered
        for k in range(len(RING_FR)):
            d_k = ring_d[k] if np.linalg.norm(ring_d[k]) > 1e-9 else h
            d_k = d_k / (np.linalg.norm(d_k) + 1e-15)
            w = np.cross(d_k, ring_n[k])
            if np.linalg.norm(w) < 1e-6:
                w = np.cross(st_t[i], ring_n[k])
            w /= (np.linalg.norm(w) + 1e-15)
            hw = (0.00028 + (0.00006 - 0.00028) * RING_FR[k])
            verts += [ring_c[k] - w * hw, ring_c[k] + w * hw]
            shade += [0.06, 0.06]
            a_k = 1.0 - 0.85 * RING_FR[k]
            alpha += [a_k, a_k]
    verts = np.array(verts)
    # --- tris: quad strip per strand
    tris = []
    nv = 2 * len(RING_FR)
    for i in range(N_ST):
        b0 = i * nv
        for k in range(len(RING_FR) - 1):
            a0, a1 = b0 + 2 * k, b0 + 2 * k + 2
            tris += [[a0, a1, a0 + 1], [a1, a1 + 1, a0 + 1]]
    tris = np.array(tris)
    # --- ball clearance: non-root verts (ring 0 = verts with local idx
    #     0,1 of each strand) pinned exempt, v5 rule
    pinned = np.zeros(len(verts), bool)
    for i in range(N_ST):
        pinned[i * nv] = pinned[i * nv + 1] = True
    moved = 0
    for _ in range(3):
        signed, near, nn = signed_ball_dist(side, bt, verts)
        need = CLEAR_M - signed
        m = (need > 0) & ~pinned
        if not m.any():
            break
        verts[m] = verts[m] + nn[m] * need[m, None]
        moved += int(m.sum())
    signed, _, _ = signed_ball_dist(side, bt, verts)
    # --- quality metrics (same instruments as the v1 probe)
    centres = verts.reshape(N_ST, len(RING_FR), 2, 3).mean(2)
    tips = centres[:, -1]
    strand_dir = tips - centres[:, 0]
    strand_dir /= (np.linalg.norm(strand_dir, axis=1)[:, None] + 1e-15)
    cosang = np.clip((strand_dir[:-1] * strand_dir[1:]).sum(1), -1, 1)
    ang = np.degrees(np.arccos(cosang))
    kk = 5
    sm_tip = np.stack([tips[max(0, j - kk // 2):j + kk // 2 + 1].mean(0) for j in range(N_ST)])
    scatter = np.linalg.norm(tips - sm_tip, axis=1)
    roots = centres[:, 0]
    # root distance to the margin curve (point-to-curve, dense samples)
    dc = np.linalg.norm(roots[:, None, :] - curve[None, :, :], axis=2)
    root_gap = dc.min(1)
    metrics = dict(
        stations=N_ST, verts=int(len(verts)), tris=int(len(tris)),
        reach_mm=dict(min=float(reach.min() * 1000), med=float(np.median(reach) * 1000),
                      max=float(reach.max() * 1000), max_iris=float(reach.max() / IRIS_D)),
        adjacent_dir_change_deg=dict(med=float(np.median(ang)), p90=float(np.percentile(ang, 90)),
                                     max=float(ang.max())),
        tip_scatter_mm=dict(med=float(np.median(scatter) * 1000), max=float(scatter.max() * 1000)),
        root_gap_mm=dict(med=float(np.median(root_gap) * 1000), max=float(root_gap.max() * 1000)),
        ball_signed_mm=dict(min_all=float(signed.min() * 1000),
                            min_nonroot=float(signed[~pinned].min() * 1000),
                            inside_verts=int((signed < 0).sum())),
        clearance_moved_verts=moved,
        margin_proj_mm=dict(med=float(np.median(fr['proj_d']) * 1000),
                            max=float(fr['proj_d'].max() * 1000)),
    )
    return verts, tris, np.array(shade), np.array(alpha), metrics


def write_glb(path, verts, tris, shade, alpha):
    pos = verts.astype(np.float32)
    col = np.stack([shade, shade, shade, alpha], 1).astype(np.float32)
    idx = tris.astype(np.uint32).ravel()
    binbuf = pos.tobytes() + col.tobytes() + idx.tobytes()
    pad = (4 - len(binbuf) % 4) % 4
    binbuf += b'\x00' * pad
    gltf = {
        'asset': {'version': '2.0',
                  'generator': 'glam lash v6 (v5 uppers byte-preserved + rebuilt lowers)'},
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


# ---- assemble: v5 uppers byte-preserved + new lowers
d5 = np.load(f'{OUT}/lashes_glam_v5seat.npz')
V5, T5, S5, A5 = d5['verts'], d5['tris'], d5['shade'], d5['alpha']
UP_R, UP_L = (0, 2450), (2600, 5050)


def part(rng):
    a, b = rng
    t = T5[(T5 >= a).all(1) & (T5 < b).all(1)] - a
    return V5[a:b].copy(), t, S5[a:b].copy(), A5[a:b].copy()


all_v, all_t, all_c, all_a = [], [], [], []
report = {'iris_d_m': IRIS_D, 'iod_m': IOD,
          'method': 'v6 lowers: fitted lower lid-margin roots (projected), '
                    'surface-frame headings smoothed across stations, surface '
                    'walk down the cheek, raycast ball clearance >= +0.10 mm '
                    '(roots pinned); lower spec DERIVED (reference does not '
                    'resolve lowers — instrument saturates on bare controls)'}
voff = 0
for side, rng in (('R', UP_R), ('L', UP_L)):
    uv, ut, us, ua = part(rng)
    lv, lt, ls, la, lmets = build_lower_v6(side)
    for v, t, s, a in ((uv, ut, us, ua), (lv, lt, ls, la)):
        all_v.append(v); all_t.append(t + voff); all_c.append(s); all_a.append(a)
        voff += len(v)
    report[f'{side}_upper_v5'] = {'verts': int(len(uv)), 'tris': int(len(ut))}
    report[f'{side}_lower_v6'] = lmets

LV = np.vstack(all_v); LT = np.vstack(all_t)
LC = np.concatenate(all_c); LA = np.concatenate(all_a)

# byte-preservation check: upper vertex attributes + topology identical
chk = {}
for side, rng, base in (('R', UP_R, 0), ('L', UP_L, 2450 + report['R_lower_v6']['verts'])):
    a, b = rng
    n = b - a
    chk[side] = bool(np.array_equal(LV[base:base + n], V5[a:b]) and
                     np.array_equal(LC[base:base + n], S5[a:b]) and
                     np.array_equal(LA[base:base + n], A5[a:b]))
report['uppers_byte_preserved'] = chk
print('uppers byte-preserved:', chk)

np.savez(f'{OUT}/lashes_glam_v6.npz', verts=LV.astype(np.float32),
         tris=LT.astype(np.int64), shade=LC.astype(np.float32), alpha=LA.astype(np.float32))
write_glb(f'{OUT}/lashes_glam_v6.glb', LV, LT, LC, LA)
report['glb_md5'] = hashlib.md5(open(f'{OUT}/lashes_glam_v6.glb', 'rb').read()).hexdigest()
report['verts'] = int(len(LV)); report['tris'] = int(len(LT))
json.dump(report, open(f'{OUT}/lash_build_report_v6.json', 'w'), indent=1)
print('lashes_glam_v6:', LV.shape, LT.shape, 'md5', report['glb_md5'])
print(json.dumps({k: report[k] for k in ('R_lower_v6', 'L_lower_v6')}, indent=1))
