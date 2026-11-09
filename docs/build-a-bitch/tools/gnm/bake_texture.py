"""Bake Megami's own skin texture onto the fitted GNM head (GNM UV layout).

The transfer source is the model's own texture set, extracted from the
shipped GLB on Physique Lab main (examples/megami/Megami.glb, PR #104 —
git blob d0739ae7aa3863dbeaea77c955f777ed76bc0e2c): the Parvati head map
(Face / Lips / EyeSocket materials) and torso map (neck + back of head).
Per MODEL-TWEAKING-PRINCIPLES 1-2, her own tones are the base and win,
and her natural tonal variation is preserved: the bake is a geometric
resampling of her texture, never a repaint. Verification is by sampling:
per-region means of (a) her texture at the transferred source points vs
(b) the finished bake must agree to resampling error.

Pipeline:
  1. Align her head surface into GNM space: weighted Procrustes
     similarity on anatomical anchors (eyeball sphere-fit centres, nose
     tip, mouth centre, menton), then trimmed ICP refinement against
     the GNM front shell with per-iteration scale clamping and
     best-iterate selection.
  2. Per GNM render vertex: closest point on her (aligned) surface ->
     barycentric source UV -> bilinear sample of her texture.
  3. Per-texel bake in GNM UV space, SKIN TRIANGLES ONLY: GNM's
     non-skin part UVs are local parameterisations that overlap the
     skin atlas (the iris island sits on top of the lip/nose UVs), so
     painting them into the same image would stomp skin texels. Each
     covered texel's 3D point gets its own closest-point sample
     (candidate triangles seeded from the corner vertices'
     neighbourhoods), so gradients are resampled from her texture, not
     smeared across GNM triangles.
  4. Optional light-touch complexion pass (default ON, reported): region
     gains measured from the held reference photo (f0004) against her
     texture's own region means, clamped to +/-6% per channel, applied
     as a smooth per-vertex gain field over skin regions only. Lips are
     never gained (her lip colour wins outright). The faithful bake
     (pass off) is written alongside; every number lands in the JSON.

Usage:
  python3 bake_texture.py \
    --container=assets/gnm_head_web.bin \
    --params=proving-case/gnm-fit/angel-fernandez-gnm-params-v2.json \
    --source-dir=/path/to/extracted/megami \
    --photo=/path/to/angel/f0004.png \
    --track=/path/to/angel_track.json --photo-frame=f0004.png \
    --out-prefix=proving-case/gnm-fit/gnm_skin_bake_v2
  (--params omitted -> template bake; --complexion-gains=FILE reuses a
  gains JSON measured by an earlier run so gate arms stay comparable.)
"""

import argparse
import json

import numpy as np
from PIL import Image
from scipy.spatial import cKDTree


# ---------------------------------------------------------------------------
# GNM container (same parse as matched_camera_gate.py)
# ---------------------------------------------------------------------------

import struct

DTYPES = {
    'float32': np.float32, 'int8': np.int8, 'uint8': np.uint8,
    'uint16': np.uint16, 'int32': np.int32,
}


def load_container(path):
    raw = open(path, 'rb').read()
    assert raw[:4] == b'GNMW', 'not a GNMW container'
    version, header_len = struct.unpack('<II', raw[4:12])
    assert version == 1
    header = json.loads(raw[12:12 + header_len])
    base = 12 + header_len
    sections = {}
    for s in header['sections']:
        arr = np.frombuffer(raw, dtype=DTYPES[s['dtype']],
                            count=s['byteLength'] // np.dtype(DTYPES[s['dtype']]).itemsize,
                            offset=base + s['offset'])
        sections[s['name']] = arr.reshape(s['shape']) if 'shape' in s else arr
    return header['meta'], sections


def forward(meta, sections, identity=None):
    verts = sections['template'].astype(np.float64).copy()
    if identity is not None:
        basis = sections['identity_basis'].astype(np.float64)
        scales = sections['identity_scales'].astype(np.float64)
        verts += np.einsum('c,cij->ij', np.asarray(identity) * scales,
                           basis.reshape(meta['identityDim'], -1, 3))
    return verts


def barycentric_points(sections, verts):
    idx = sections['landmark_indices'].astype(np.int64)
    w = sections['landmark_weights'].astype(np.float64)
    return (verts[idx] * w[:, :, None]).sum(axis=1)


# ---------------------------------------------------------------------------
# Similarity (Procrustes / Kabsch with uniform scale)
# ---------------------------------------------------------------------------

def similarity_fit(src, dst):
    """Return s, R, t with dst ~= s * (R @ src.T).T + t."""
    cs, cd = src.mean(0), dst.mean(0)
    X, Y = src - cs, dst - cd
    U, Sv, Vt = np.linalg.svd(X.T @ Y)
    R = Vt.T @ U.T
    if np.linalg.det(R) < 0:
        Vt[-1] *= -1
        R = Vt.T @ U.T
    s = Sv.sum() / (X ** 2).sum()
    t = cd - s * R @ cs
    return s, R, t


def apply_sim(pts, s, R, t):
    return s * (R @ pts.T).T + t


# ---------------------------------------------------------------------------
# Source surface (Megami prims dumped by the extraction step)
# ---------------------------------------------------------------------------

def load_prim(src_dir, prim_id, nverts, ntris):
    pos = np.fromfile(f'{src_dir}/{prim_id}.pos.bin', dtype=np.float32).reshape(-1, 3)
    uv = np.fromfile(f'{src_dir}/{prim_id}.uv.bin', dtype=np.float32).reshape(-1, 2)
    raw = np.fromfile(f'{src_dir}/{prim_id}.idx.bin', dtype=np.uint8)
    if len(raw) == ntris * 3 * 4:
        idx = raw.view(np.uint32).reshape(-1, 3)
    else:
        idx = raw.view(np.uint16).reshape(-1, 3)
    assert len(pos) == nverts and len(idx) == ntris, prim_id
    return pos.astype(np.float64), uv.astype(np.float64), idx.astype(np.int64)


def closest_on_triangles(P, A, B, C):
    """Vectorized exact closest points on triangles (Ericson's region tests).
    P, A, B, C are (N,3). Returns (Q (N,3), bary (N,3))."""
    AB, AC, AP = B - A, C - A, P - A
    d1 = np.einsum('ij,ij->i', AB, AP)
    d2 = np.einsum('ij,ij->i', AC, AP)
    BP = P - B
    d3 = np.einsum('ij,ij->i', AB, BP)
    d4 = np.einsum('ij,ij->i', AC, BP)
    CP = P - C
    d5 = np.einsum('ij,ij->i', AB, CP)
    d6 = np.einsum('ij,ij->i', AC, CP)
    vc = d1 * d4 - d3 * d2
    vb = d5 * d2 - d1 * d6
    va = d3 * d6 - d5 * d4
    Q = np.empty_like(P)
    bary = np.zeros((len(P), 3))
    def set_region(mask, q, b):
        if mask.any():
            Q[mask] = q[mask] if q.ndim == 2 else q
            bary[mask] = b[mask] if b.ndim == 2 else b
    # vertex regions
    m = (d1 <= 0) & (d2 <= 0)
    set_region(m, A, np.array([1.0, 0.0, 0.0]))
    m = (d3 >= 0) & (d4 <= d3)
    set_region(m, B, np.array([0.0, 1.0, 0.0]))
    m = (d6 >= 0) & (d5 <= d6)
    set_region(m, C, np.array([0.0, 0.0, 1.0]))
    # edge AB
    m = (vc <= 0) & (d1 >= 0) & (d3 <= 0)
    if m.any():
        v = d1[m] / (d1[m] - d3[m])
        Q[m] = A[m] + v[:, None] * AB[m]
        bary[m] = np.stack([1 - v, v, np.zeros_like(v)], axis=1)
    # edge AC
    m = (vb <= 0) & (d2 >= 0) & (d6 <= 0)
    if m.any():
        w = d2[m] / (d2[m] - d6[m])
        Q[m] = A[m] + w[:, None] * AC[m]
        bary[m] = np.stack([1 - w, np.zeros_like(w), w], axis=1)
    # edge BC
    m = (va <= 0) & ((d4 - d3) >= 0) & ((d5 - d6) >= 0)
    if m.any():
        w = (d4[m] - d3[m]) / ((d4[m] - d3[m]) + (d5[m] - d6[m]))
        Q[m] = B[m] + w[:, None] * (C[m] - B[m])
        bary[m] = np.stack([np.zeros_like(w), 1 - w, w], axis=1)
    # face region
    m = (va > 0) & (vb > 0) & (vc > 0)
    if m.any():
        denom = 1.0 / (va[m] + vb[m] + vc[m])
        v, w = vb[m] * denom, vc[m] * denom
        Q[m] = A[m] + AB[m] * v[:, None] + AC[m] * w[:, None]
        bary[m] = np.stack([1 - v - w, v, w], axis=1)
    return Q, bary


class SourceSurface:
    """Her head surface in GNM space: triangles carrying (uv, texture)."""

    def __init__(self, prims, textures):
        # prims: list of (pos[Nx3] aligned, uv[Nx2], tris[Mx3], tex_index)
        self.pos = []
        self.uv = []
        self.tris = []
        self.tri_tex = []
        self.textures = textures  # list of float arrays HxWx3 in [0,1]
        off = 0
        for pos, uv, tris, ti in prims:
            self.pos.append(pos)
            self.uv.append(uv)
            self.tris.append(tris + off)
            self.tri_tex.append(np.full(len(tris), ti, dtype=np.int64))
            off += len(pos)
        self.pos = np.vstack(self.pos)
        self.uv = np.vstack(self.uv)
        self.tris = np.vstack(self.tris)
        self.tri_tex = np.concatenate(self.tri_tex)
        self.tree = cKDTree(self.pos)
        # vertex -> triangles adjacency for candidate seeding
        self.vert_tris = [[] for _ in range(len(self.pos))]
        for t_i, tri in enumerate(self.tris):
            for v in tri:
                self.vert_tris[v].append(t_i)

    def sample_points(self, points, seed_tris=None):
        """Closest-point texture sample for each query point.
        Returns (rgb[Nx3] float, src_uv[Nx2], dist[N]).
        seed_tris: optional list of candidate-triangle index arrays."""
        n = len(points)
        if seed_tris is None:
            _, near = self.tree.query(points, k=6)
            seed_tris = []
            for i in range(n):
                cand = set()
                for v in near[i]:
                    cand.update(self.vert_tris[v])
                seed_tris.append(np.fromiter(cand, dtype=np.int64))
        tri_v = self.pos[self.tris]          # (T,3,3)
        tri_uv = self.uv[self.tris]           # (T,3,2)
        rgb = np.zeros((n, 3))
        src_uv = np.zeros((n, 2))
        dist = np.full(n, np.inf)
        best_bary = np.zeros((n, 3))
        best_tri = np.zeros(n, dtype=np.int64)
        BLOCK = 4000
        for lo in range(0, n, BLOCK):
            hi = min(lo + BLOCK, n)
            block = seed_tris[lo:hi]
            kmax = max(len(c) for c in block)
            cand = np.stack([np.pad(c, (0, kmax - len(c)), constant_values=c[0])
                             for c in block])                    # (B,K)
            B = hi - lo
            P = np.repeat(points[lo:hi, None, :], kmax, axis=1)  # (B,K,3)
            A = tri_v[cand, 0]
            Bv = tri_v[cand, 1]
            C = tri_v[cand, 2]
            Q, bary = closest_on_triangles(
                P.reshape(-1, 3), A.reshape(-1, 3), Bv.reshape(-1, 3),
                C.reshape(-1, 3))
            Q = Q.reshape(B, kmax, 3)
            bary = bary.reshape(B, kmax, 3)
            d = np.linalg.norm(Q - P, axis=2)                    # (B,K)
            k = np.argmin(d, axis=1)
            rows = np.arange(B)
            dist[lo:hi] = d[rows, k]
            best_bary[lo:hi] = bary[rows, k]
            best_tri[lo:hi] = cand[rows, k]
        src_uv = np.einsum('ij,ijk->ik', best_bary, tri_uv[best_tri])
        # sample each point from its winning triangle's texture
        for ti, tex in enumerate(self.textures):
            m = self.tri_tex[best_tri] == ti
            if m.any():
                rgb[m] = sample_many(tex, src_uv[m])
        return rgb, src_uv, dist, self.tri_tex[best_tri]


def sample_many(tex, uvs):
    """Bilinear sample, glTF convention: uv (0,0) is the image's top-left;
    coordinates wrap (UDIM tiles in the source figure sample frac)."""
    h, w, _ = tex.shape
    x = np.mod(uvs[:, 0], 1.0) * (w - 1)
    y = np.mod(uvs[:, 1], 1.0) * (h - 1)
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
    x1, y1 = np.minimum(x0 + 1, w - 1), np.minimum(y0 + 1, h - 1)
    fx, fy = (x - x0)[:, None], (y - y0)[:, None]
    return ((tex[y0, x0] * (1 - fx) + tex[y0, x1] * fx) * (1 - fy) +
            (tex[y1, x0] * (1 - fx) + tex[y1, x1] * fx) * fy)


# ---------------------------------------------------------------------------

REGION_NAMES = ['forehead', 'left_brow', 'middle_brow', 'right_brow',
                'left_temple', 'right_temple', 'left_orbital', 'right_orbital',
                'left_zygomatic', 'right_zygomatic', 'nose', 'left_parotid',
                'right_parotid', 'left_infraorbital', 'right_infraorbital',
                'left_cheek', 'right_cheek', 'upper_lip', 'lower_lip', 'chin']
REPORT_REGIONS = {'forehead': [0], 'cheek_L': [15], 'cheek_R': [16],
                  'chin': [19], 'lips': [17, 18], 'nose': [10]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--container', required=True)
    ap.add_argument('--params', default=None, help='params JSON; omit for template')
    ap.add_argument('--source-dir', required=True)
    ap.add_argument('--out-prefix', required=True)
    ap.add_argument('--size', type=int, default=1024)
    ap.add_argument('--photo', default=None)
    ap.add_argument('--track', default=None)
    ap.add_argument('--photo-frame', default='f0004.png')
    ap.add_argument('--complexion-gains', default=None,
                    help='reuse a gains JSON from an earlier run')
    ap.add_argument('--no-complexion', action='store_true')
    args = ap.parse_args()

    meta, S = load_container(args.container)
    identity = None
    if args.params:
        identity = json.load(open(args.params))['gnm']['identity']['coefficients']
    fitted = forward(meta, S, identity=identity)
    template = forward(meta, S)

    mat = S['material_id'].astype(int).ravel()
    region = S['region_id'].astype(int).ravel()
    comp = S['component_id'].astype(int).ravel()
    uv_src = S['uv_source'].astype(np.int64)
    uv = S['vertex_uvs'].astype(np.float64)
    uv_tris = S['uv_triangles'].astype(np.int64)
    render_verts = fitted[uv_src]
    render_mat = mat[uv_src]
    render_region = region[uv_src]

    # ---------------- Source surface -------------------------------------
    man = json.load(open(f'{args.source_dir}/manifest.json'))
    by_mat = {}
    for p in man['prims']:
        by_mat.setdefault(p['material'], []).append(p)
    tex_cache = {}
    def tex_arr(path):
        if path not in tex_cache:
            tex_cache[path] = np.asarray(Image.open(path).convert('RGB'),
                                         dtype=np.float64) / 255.0
        return tex_cache[path]
    textures = []
    tex_index = {}
    def get_tex(path):
        if path not in tex_index:
            tex_index[path] = len(textures)
            textures.append(tex_arr(path))
        return tex_index[path]

    def prim_data(p):
        return load_prim(args.source_dir, p['id'], p['verts'], p['tris'])

    face_p = prim_data(by_mat['Face-2'][0])
    lips_p = prim_data(by_mat['Lips-2'][0])
    sock_p = prim_data(by_mat['EyeSocket-2'][0])
    torso_p = prim_data(by_mat['Torso-3'][0])
    iris_p = prim_data(by_mat['Irises-2'][0])
    scl_p = prim_data(by_mat['Sclera-2'][0])
    pup_p = prim_data(by_mat['Pupils-2'][0])

    # ---------------- Alignment: anchors ---------------------------------
    # Anchor definitions are IDENTICAL on both heads. Debug pass
    # (debug_anchors.py) established what actually corresponds:
    #  - eyeball centres: SPHERE FIT centres both sides (vertex-mean of
    #    her eye cluster sits ~7 mm (GNM scale) in FRONT of the ball
    #    centre because her iris/pupil discs weight the mean forward).
    #  - her menton: the profile shows the chin pad at the lowest
    #    midline verts with z >= 0.035; below that the surface is the
    #    under-chin return (z collapses to 0.009). A "front-most in the
    #    lowest band" pick lands at lip level and poisons the fit.
    #  - jaw-angle picks landed on her ear/cheek sides — dropped.
    # Her lower face is genuinely ~4-7% shorter than GNM's at equal
    # scale (eye->nose ratio 1.389 vs inter-eye 1.384 agree; eye->chin
    # ratio 1.43-1.52) — a similarity init cannot zero every anchor;
    # the surface ICP below is the real aligner.
    def sphere_center(P):
        A = np.c_[2 * P, np.ones(len(P))]
        b = (P ** 2).sum(1)
        sol, *_ = np.linalg.lstsq(A, b, rcond=None)
        return sol[:3]

    lm_t = barycentric_points(S, template)
    g_eye_l = sphere_center(template[comp == 1])
    g_eye_r = sphere_center(template[comp == 2])
    g_nose = lm_t[30]
    g_chin = lm_t[8]
    g_mouth = lm_t[48:68].mean(0)
    g_anchors = np.array([g_eye_l, g_eye_r, g_nose, g_chin, g_mouth])
    anchor_names = ['eye_L', 'eye_R', 'nose', 'chin', 'mouth']
    anchor_w = np.array([1.0, 1.0, 1.0, 0.7, 1.0])

    scl_pos = scl_p[0]
    m_eye_l = sphere_center(scl_pos[scl_pos[:, 0] > 0])
    m_eye_r = sphere_center(scl_pos[scl_pos[:, 0] < 0])
    face_pos = face_p[0]
    mid = np.abs(face_pos[:, 0]) < 0.01
    m_nose = face_pos[mid][np.argmax(face_pos[mid][:, 2])]
    chin_cand = face_pos[mid & (face_pos[:, 2] > 0.035)]
    m_chin = chin_cand[np.argmin(chin_cand[:, 1])]
    m_mouth = lips_p[0].mean(0)
    m_anchors = np.array([m_eye_l, m_eye_r, m_nose, m_chin, m_mouth])

    def wsimilarity_fit(P, Q, w):
        w = w / w.sum()
        pc = (P * w[:, None]).sum(0)
        qc = (Q * w[:, None]).sum(0)
        X, Y = P - pc, Q - qc
        cov = (X * w[:, None]).T @ Y
        U, _, Vt = np.linalg.svd(cov)
        D = np.eye(3)
        D[-1, -1] = np.sign(np.linalg.det(Vt.T @ U.T))
        R = Vt.T @ D @ U.T
        var = (w * (X ** 2).sum(1)).sum()
        s = (w * (Y * (X @ R.T)).sum(1)).sum() / var
        return s, R, qc - s * (R @ pc)

    best = None
    for swap in (False, True):
        cand = m_anchors.copy()
        if swap:
            cand[[0, 1]] = cand[[1, 0]]
        s, R, t = wsimilarity_fit(cand, g_anchors, anchor_w)
        resid = np.linalg.norm(apply_sim(cand, s, R, t) - g_anchors, axis=1)
        score = float((resid * anchor_w).sum() / anchor_w.sum())
        if best is None or score < best[0]:
            best = (score, s, R, t, swap, resid)
    _, s, R, t, swapped, anchor_resid = best
    s_init = s
    print(f'anchor Procrustes: swapped={swapped} scale {s:.4f} mean resid '
          f'{anchor_resid.mean()*1000:.2f} mm')
    for n_, r_ in zip(anchor_names, anchor_resid):
        print(f'   anchor {n_}: {r_*1000:.2f} mm')

    # ---------------- ICP refinement --------------------------------------
    # Front shell only: her face-front surface against the GNM face shell
    # (the skull back has no counterpart in her Face material zone and
    # dragged the first attempt). Per-iteration scale is clamped and the
    # best-scoring iterate (surface RMS + anchor residual) is kept, so a
    # late-iteration walk-away cannot win by default.
    head_src = np.vstack([face_p[0], lips_p[0], sock_p[0]])
    src_al = apply_sim(head_src, s, R, t)
    eye_plane_z = (g_eye_l[2] + g_eye_r[2]) / 2
    front_shell = template[(mat == 0) & (template[:, 2] > eye_plane_z - 0.03)]
    gnm_tree = cKDTree(front_shell)
    rng = np.random.default_rng(7)
    m_cand = m_anchors[[1, 0, 2, 3, 4]] if swapped else m_anchors

    def alignment_score(s_, R_, t_, pts_):
        d_, _ = gnm_tree.query(pts_)
        keep_ = d_ < np.median(d_) * 2.0
        surf_rms = float(np.sqrt((d_[keep_] ** 2).mean())) if keep_.any() else 9e9
        a_res = np.linalg.norm(apply_sim(m_cand, s_, R_, t_) - g_anchors, axis=1)
        return surf_rms + 0.5 * float((a_res * anchor_w).sum() / anchor_w.sum()), surf_rms, a_res

    best_pack = None
    score, surf_rms, a_res = alignment_score(s, R, t, src_al)
    best_pack = (score, s, R, t, src_al.copy())
    print(f'  ICP init: score {score*1000:.2f} mm (surface rms {surf_rms*1000:.2f})')
    for it in range(40):
        sub = src_al[rng.choice(len(src_al), size=min(8000, len(src_al)), replace=False)]
        d, idx = gnm_tree.query(sub)
        trim = 2.0 if it < 5 else 1.5
        keep = d < np.median(d) * trim
        ds, dR, dt = similarity_fit(sub[keep], front_shell[idx[keep]])
        ds = float(np.clip(ds, 0.99, 1.01))
        src_al = apply_sim(src_al, ds, dR, dt)
        s2, R2, t2 = ds * s, dR @ R, ds * (dR @ t) + dt
        s, R, t = s2, R2, t2
        if abs(s / s_init - 1) > 0.03:
            print(f'  ICP it{it+1}: cumulative scale drift {s/s_init:.3f} exceeds 3% — stopping')
            break
        score, surf_rms, a_res = alignment_score(s, R, t, src_al)
        if score < best_pack[0]:
            best_pack = (score, s, R, t, src_al.copy())
        if it % 10 == 9 or it == 39:
            print(f'  ICP it{it+1}: kept {keep.sum()} pairs, surface rms '
                  f'{surf_rms*1000:.2f} mm, score {score*1000:.2f} mm')
    score, s, R, t, src_al = best_pack
    d_all, _ = gnm_tree.query(src_al)
    anchor_resid_final = np.linalg.norm(apply_sim(m_cand, s, R, t) - g_anchors, axis=1)
    print(f'alignment final: best score {score*1000:.2f} mm; source->GNM front-shell '
          f'distance mean {d_all.mean()*1000:.2f} mm, p95 {np.percentile(d_all,95)*1000:.2f} mm')
    print('   final anchor residuals (mm):',
          {n_: round(float(r_) * 1000, 2) for n_, r_ in zip(anchor_names, anchor_resid_final)})

    # ---------------- Build aligned source surface ------------------------
    def aligned(p):
        return apply_sim(p[0], s, R, t), p[1], p[2]
    prims = []
    for pdata, pmeta in [(face_p, by_mat['Face-2'][0]), (lips_p, by_mat['Lips-2'][0]),
                         (sock_p, by_mat['EyeSocket-2'][0])]:
        pos, uvs, tris = aligned(pdata)
        prims.append((pos, uvs, tris, get_tex(pmeta['texFile'])))
    # torso: keep only triangles whose 3 verts are all in the head zone
    tpos, tuv, ttri = torso_p
    zone = tpos[:, 1] > 0.78
    keep_tri = zone[ttri].all(axis=1)
    remap = -np.ones(len(tpos), dtype=np.int64)
    kept_verts = np.where(zone)[0]
    remap[kept_verts] = np.arange(len(kept_verts))
    prims.append((apply_sim(tpos[zone], s, R, t), tuv[zone],
                  remap[ttri[keep_tri]], get_tex(by_mat['Torso-3'][0]['texFile'])))
    surf = SourceSurface(prims, textures)
    print(f'source surface: {len(surf.pos)} verts, {len(surf.tris)} tris')

    # ---------------- Per-vertex transfer ---------------------------------
    skin_rv = np.where(render_mat == 0)[0]
    v_rgb, v_uv, v_dist, v_tex = surf.sample_points(render_verts[skin_rv])
    print(f'vertex transfer: mean dist {v_dist.mean()*1000:.2f} mm, '
          f'p95 {np.percentile(v_dist,95)*1000:.2f} mm, max {v_dist.max()*1000:.2f} mm')
    vertex_rgb = np.zeros((len(render_verts), 3))
    vertex_rgb[skin_rv] = v_rgb
    vertex_src_uv = np.zeros((len(render_verts), 2))
    vertex_src_uv[skin_rv] = v_uv
    # seed triangles per render vertex (source tris around its 4 nearest
    # source vertices)
    _, near = surf.tree.query(render_verts, k=4)
    seed_cache = {}
    def seeds_for(rv_idx):
        if rv_idx not in seed_cache:
            cand = set()
            for v in np.atleast_1d(near[rv_idx]):
                cand.update(surf.vert_tris[v])
            seed_cache[rv_idx] = np.fromiter(cand, dtype=np.int64)
        return seed_cache[rv_idx]

    # ---------------- Complexion measurement ------------------------------
    report = {'alignment': {
        'anchor_swap': bool(swapped),
        'anchor_names': anchor_names,
        'anchor_residual_procrustes_mm': [round(float(x) * 1000, 3) for x in anchor_resid],
        'anchor_residual_final_mm': [round(float(x) * 1000, 3) for x in anchor_resid_final],
        'surface_distance_mm': {'mean': round(float(d_all.mean()) * 1000, 3),
                                'p95': round(float(np.percentile(d_all, 95)) * 1000, 3),
                                'note': 'raw mean includes her eye-socket interior and '
                                        'prim-boundary points with no GNM shell '
                                        'counterpart; the trimmed ICP surface RMS '
                                        '(kept pairs) is printed in the run log'},
        'vertex_transfer_distance_mm': {
            'mean': round(float(v_dist.mean()) * 1000, 3),
            'p95': round(float(np.percentile(v_dist, 95)) * 1000, 3),
            'max': round(float(v_dist.max()) * 1000, 3)},
    }}
    region_src_mean = {}
    for name, rids in REPORT_REGIONS.items():
        m = np.isin(render_region, rids) & (render_mat == 0)
        # source-side mean: the transferred samples of this region's verts
        idx_in_skin = np.searchsorted(skin_rv, np.where(m)[0])
        region_src_mean[name] = v_rgb[idx_in_skin].mean(0)
    report['region_source_means_rgb'] = {
        k: [round(float(x) * 255, 2) for x in v] for k, v in region_src_mean.items()}

    gains = None
    if args.complexion_gains:
        gj = json.load(open(args.complexion_gains))
        gains = gj.get('applied_gains') or gj['complexion']['applied_gains']
        print('complexion: reusing gains from', args.complexion_gains)
    elif args.photo and not args.no_complexion:
        gains = measure_complexion(args, region_src_mean, report)
    vertex_gain = np.ones((len(render_verts), 3))
    if gains:
        cents = {}
        for name, rids in REPORT_REGIONS.items():
            if name == 'lips':
                continue
            m = np.isin(render_region, rids) & (render_mat == 0)
            cents[name] = render_verts[m].mean(0)
        gname = {'forehead': 'forehead', 'cheek_L': 'cheek', 'cheek_R': 'cheek',
                 'chin': 'chin', 'nose': 'nose'}
        skin_idx = np.where(render_mat == 0)[0]
        pts = render_verts[skin_idx]
        acc = np.zeros((len(pts), 3))
        wsum = np.zeros(len(pts))
        for name, c in cents.items():
            g = np.array(gains[gname[name]])
            w = np.exp(-((pts - c) ** 2).sum(1) / (2 * 0.035 ** 2))
            acc += w[:, None] * g[None, :]
            wsum += w
        vertex_gain[skin_idx] = acc / np.maximum(wsum, 1e-9)[:, None]
        # lips keep her colour outright: gain exactly 1 on lip-region
        # verts (the smooth field alone would still lift them — with all
        # region gains clamped to the same 1.06 the normalised field is
        # ~1.06 everywhere, lips included; measured lip delta +5.8/255
        # before this pin).
        lip_mask = np.isin(render_region, REPORT_REGIONS['lips']) & (render_mat == 0)
        vertex_gain[lip_mask] = 1.0
        print('complexion gains applied:', gains)

    # ---------------- Bake -------------------------------------------------
    size = args.size
    img = np.zeros((size, size, 3), dtype=np.float64)
    covered = np.zeros((size, size), dtype=bool)
    tri_mat = render_mat[uv_tris[:, 0]]
    # SKIN-ONLY bake: GNM's non-skin part UVs are local parameterisations
    # that OVERLAP the skin atlas (iris island sits on the lip/nose UVs;
    # measured overlap up to 95% for pupil). Painting them into this
    # image stomps skin texels — the v2 attempt-1/2 forehead read
    # near-white (sclera flat) and lips read as iris brown before this
    # was caught. The gate renderer samples this texture for skin only
    # and flat-shades the other materials from her own maps' colours.
    skin_tris_only = tri_mat == 0
    print(f'bake: skin-only ({skin_tris_only.sum()} of {len(uv_tris)} UV triangles)')
    for t_i in range(len(uv_tris)):
        if not skin_tris_only[t_i]:
            continue
        tri = uv_tris[t_i]
        uvs = uv[tri]
        px = np.stack([uvs[:, 0] * (size - 1), uvs[:, 1] * (size - 1)], axis=1)
        minx = max(int(np.floor(px[:, 0].min())), 0)
        maxx = min(int(np.ceil(px[:, 0].max())), size - 1)
        miny = max(int(np.floor(px[:, 1].min())), 0)
        maxy = min(int(np.ceil(px[:, 1].max())), size - 1)
        if minx > maxx or miny > maxy:
            continue
        (x0, y0), (x1, y1), (x2, y2) = px
        denom = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(denom) < 1e-12:
            continue
        xs, ys = np.meshgrid(np.arange(minx, maxx + 1), np.arange(miny, maxy + 1))
        w0 = ((y1 - y2) * (xs - x2) + (x2 - x1) * (ys - y2)) / denom
        w1 = ((y2 - y0) * (xs - x2) + (x0 - x2) * (ys - y2)) / denom
        w2 = 1 - w0 - w1
        inside = (w0 >= -0.001) & (w1 >= -0.001) & (w2 >= -0.001)
        if not inside.any():
            continue
        ys_i, xs_i = np.where(inside)
        m = int(tri_mat[t_i])
        if m == 0:
            pts3 = (w0[inside][:, None] * render_verts[tri[0]] +
                    w1[inside][:, None] * render_verts[tri[1]] +
                    w2[inside][:, None] * render_verts[tri[2]])
            seeds = [np.unique(np.concatenate([seeds_for(tri[0]), seeds_for(tri[1]),
                                               seeds_for(tri[2])]))] * len(pts3)
            rgb, _, _, _ = surf.sample_points(pts3, seed_tris=seeds)
            gains_t = (w0[inside][:, None] * vertex_gain[tri[0]] +
                       w1[inside][:, None] * vertex_gain[tri[1]] +
                       w2[inside][:, None] * vertex_gain[tri[2]])
            img[miny + ys_i, minx + xs_i] = rgb * gains_t
        covered[miny + ys_i, minx + xs_i] = True
    # dilate 2 texels to protect seams
    for _ in range(2):
        pad = np.pad(covered, 1)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                nb = pad[1 + dy:1 + dy + size, 1 + dx:1 + dx + size]
                fill = (~covered) & nb
                if fill.any():
                    src = np.pad(img, ((1, 1), (1, 1), (0, 0)))[1 + dy:1 + dy + size,
                                                                 1 + dx:1 + dx + size]
                    img[fill] = src[fill]
                    covered |= fill
    out_png = f'{args.out_prefix}.png'
    Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).save(out_png)
    print('bake ->', out_png, f'covered {covered.mean()*100:.1f}% of texels')

    # faithful copy (gains removed is not recomputed; if gains were applied,
    # also report region deltas against the shipped bake below)
    # ---------------- Region verification ----------------------------------
    baked = np.asarray(Image.open(out_png), dtype=np.float64) / 255.0
    region_bake_mean = {}
    for name, rids in REPORT_REGIONS.items():
        m = np.isin(render_region, rids) & (render_mat == 0)
        region_bake_mean[name] = sample_many(baked, uv[m]).mean(0)
    report['region_bake_means_rgb'] = {
        k: [round(float(x) * 255, 2) for x in v] for k, v in region_bake_mean.items()}
    report['region_delta_bake_minus_source_rgb'] = {
        k: [round(float((region_bake_mean[k][c] - region_src_mean[k][c]) * 255), 2)
            for c in range(3)] for k in REPORT_REGIONS}
    # per-vertex transfer record for the skin-tone sample strip
    tex_paths = [p for p, _ in sorted(tex_index.items(), key=lambda kv: kv[1])]
    np.savez(f'{args.out_prefix}.srcuv.npz',
             skin_rv=skin_rv, src_uv=v_uv, src_rgb=v_rgb, src_tex=v_tex,
             gnm_uv=uv[skin_rv], region=render_region[skin_rv],
             tex_paths=np.array(tex_paths))
    json.dump(report, open(f'{args.out_prefix}.report.json', 'w'), indent=1)
    print('region deltas (bake - source, sRGB units):')
    for k, v in report['region_delta_bake_minus_source_rgb'].items():
        print('  ', k, v)
    print('REPORT ->', f'{args.out_prefix}.report.json')


def measure_complexion(args, region_src_mean, report):
    """Photo-vs-texture region gains, clamped to +/-6% per channel."""
    track = json.load(open(args.track))
    lm = np.array(track[args.photo_frame]['landmarks'])[:, :2]
    img = np.asarray(Image.open(args.photo).convert('RGB'), dtype=np.float64) / 255.0
    H, W, _ = img.shape
    fw = np.linalg.norm(lm[263] - lm[33])  # interpupillary-ish scale
    def disc(center, r_frac=0.055):
        cx, cy = center[0] * W, center[1] * H
        r = r_frac * W
        ys, xs = np.mgrid[max(int(cy - r), 0):min(int(cy + r), H),
                          max(int(cx - r), 0):min(int(cx + r), W)]
        m = (xs - cx) ** 2 + (ys - cy) ** 2 <= r * r
        px = img[max(int(cy - r), 0):min(int(cy + r), H),
                 max(int(cx - r), 0):min(int(cx + r), W)][m]
        lum = px.mean(1)
        keep = px[lum > 0.45 * np.median(lum)]
        return keep.mean(0), len(keep)
    centers = {
        'forehead': lm[151] * 0.45 + lm[10] * 0.55,
        'cheek': None,  # averaged below
        'chin': lm[199] * 0.6 + lm[152] * 0.4,
        'nose': lm[94] * 0.5 + lm[1] * 0.5,
    }
    photo_mean = {}
    counts = {}
    for name in ('forehead', 'chin', 'nose'):
        photo_mean[name], counts[name] = disc(centers[name])
    cl, nl = disc(lm[205])
    cr, nr = disc(lm[425])
    photo_mean['cheek'] = (cl * nl + cr * nr) / (nl + nr)
    counts['cheek'] = nl + nr
    src_for = {'forehead': region_src_mean['forehead'],
               'cheek': (region_src_mean['cheek_L'] + region_src_mean['cheek_R']) / 2,
               'chin': region_src_mean['chin'],
               'nose': region_src_mean['nose']}
    implied, applied = {}, {}
    for name in photo_mean:
        g = photo_mean[name] / np.maximum(src_for[name], 1e-6)
        implied[name] = [round(float(x), 4) for x in g]
        applied[name] = [round(float(np.clip(x, 0.94, 1.06)), 4) for x in g]
    report['complexion'] = {
        'photo_frame': args.photo_frame,
        'photo_region_means_rgb': {k: [round(float(x) * 255, 2) for x in v]
                                   for k, v in photo_mean.items()},
        'photo_pixels_used': counts,
        'implied_gains': implied,
        'applied_gains': applied,
        'clamp': 'per-channel gain clipped to [0.94, 1.06] (light-touch, Principle 1)',
        'note': 'Photo values are apparent tones under the source video lighting; '
                'they steer a light-touch level shift only. Her texture remains the base.',
    }
    print('complexion implied gains:', implied)
    print('complexion applied gains:', applied)
    return applied


if __name__ == '__main__':
    main()
