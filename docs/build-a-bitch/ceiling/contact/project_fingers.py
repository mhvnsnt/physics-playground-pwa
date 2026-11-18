"""XPBD-style projection demo for the hook beat's RIGID-pair failures.

Replicates eval_finger.py's per-frame world geometry (same code block,
lines ~640-700 of eval_finger.py: drivers + corr + jaw + head-H + lip
capsules + teeth + fingers), then runs an iterative push-out projection on
the index fingertip segment (seg3, r=5.26 mm) against the two RIGID targets
that fail the bar in finger_eval.json:

  index3:teeth_upper  13/213 beat frames < 0, worst -4.81 mm @f175
  index3:lip_upper     4/213 beat frames < 0, worst -2.56 mm @f293

Cheek pairs are NOT projected here: the cheek is FSMP-lattice skin (the
lattice drags it with the finger); projecting the kinematic finger out of
the LBS cheek would be wrong — the finger is supposed to press the cheek.
The cheek numbers are reported as reference only (how much the push
changes the cheek clearance).

Method: per iteration, find the most-violated rigid constraint, push the
segment (rigid translation of both endpoints — the XPBD position correction
a solver would apply to the fingertip particle pair) along the contact
normal by the penetration depth; repeat until all rigid clearances >= 0
or 30 iterations. Reports residual clearance + total correction magnitude
per frame. A small correction (few mm) means the clip is salvageable by
the solver; a large one means the clip needs re-driving (Lane 4).
"""
import numpy as np

src = open('eval_finger.py').read()
cut = src.index('rows = []')
exec(compile(src[:cut], 'eval_finger_part', 'exec'))

# ---- closest-point helpers (exact, small-N) ----
def seg_seg_closest(p1, q1, p2, q2):
    d1 = q1 - p1; d2 = q2 - p2; r = p1 - p2
    a = np.dot(d1, d1); e = np.dot(d2, d2); f = np.dot(d2, r)
    if a <= 1e-14 and e <= 1e-14:
        return np.linalg.norm(r), p1, p2
    if a <= 1e-14:
        s = 0.0; t = np.clip(f / e, 0, 1)
    else:
        c = np.dot(d1, r)
        if e <= 1e-14:
            t = 0.0; s = np.clip(-c / a, 0, 1)
        else:
            b = np.dot(d1, d2); den = a * e - b * b
            s = np.clip((b * f - c * e) / den, 0, 1) if den > 1e-14 else 0.0
            t = (b * s + f) / e
            if t < 0: t = 0.0; s = np.clip(-c / a, 0, 1)
            elif t > 1: t = 1.0; s = np.clip((b - c) / a, 0, 1)
    p = p1 + d1 * s; q = p2 + d2 * t
    return float(np.linalg.norm(p - q)), p, q

def closest_pts_tri(P, A, B, C):
    """Same Ericson regions as closest_pt_tri_vec, but returns the closest
    POINTS array Q (N,3) instead of the min distance."""
    AB = B - A; AC = C - A; AP = P - A
    d1 = np.einsum('ij,ij->i', AB, AP); d2 = np.einsum('ij,ij->i', AC, AP)
    N = len(A); Q = np.zeros((N, 3))
    mA = (d1 <= 0) & (d2 <= 0); Q[mA] = A[mA]
    BP = P - B; d3 = np.einsum('ij,ij->i', AB, BP); d4 = np.einsum('ij,ij->i', AC, BP)
    mB = (d3 >= 0) & (d4 <= d3); Q[mB] = B[mB]
    CP = P - C; d5 = np.einsum('ij,ij->i', AB, CP); d6 = np.einsum('ij,ij->i', AC, CP)
    mC = (d6 >= 0) & (d5 <= d6); Q[mC] = C[mC]
    vc = d1*d4 - d3*d2
    mAB = (~mA & ~mB & ~mC) & (vc <= 0) & (d1 >= 0) & (d3 <= 0)
    v = np.clip(d1[mAB] / (d1[mAB]-d3[mAB]), 0, 1); Q[mAB] = A[mAB] + v[:, None]*AB[mAB]
    vb = d5*d2 - d1*d6
    mAC = (~mA & ~mB & ~mC & ~mAB) & (vb <= 0) & (d2 >= 0) & (d6 <= 0)
    w = np.clip(d2[mAC] / (d2[mAC]-d6[mAC]), 0, 1); Q[mAC] = A[mAC] + w[:, None]*AC[mAC]
    va = d3*d6 - d5*d4
    mBC = (~mA & ~mB & ~mC & ~mAB & ~mAC) & (va <= 0) & ((d4-d3) >= 0) & ((d5-d6) >= 0)
    w2 = np.clip((d4[mBC]-d3[mBC]) / ((d4[mBC]-d3[mBC]) + (d5[mBC]-d6[mBC])), 0, 1)
    Q[mBC] = B[mBC] + w2[:, None]*(C[mBC]-B[mBC])
    mF = ~(mA | mB | mC | mAB | mAC | mBC)
    denom = 1.0 / (va[mF] + vb[mF] + vc[mF])
    v3 = vb[mF]*denom; w3 = vc[mF]*denom
    Q[mF] = A[mF] + v3[:, None]*AB[mF] + w3[:, None]*AC[mF]
    return Q

def seg_tri_closest(p, q, V, T):
    """Returns (d, p_seg, p_tri, tri_idx, tri_normal). Exact: endpoint-vs-tri
    + edge-vs-edge candidates; MT intersection -> d=0."""
    best = (1e9, p, V[T[0, 0]], -1, np.zeros(3))
    # endpoints vs triangles (vectorised closest_pt_tri)
    for pt, is_p in ((p, True), (q, False)):
        cp = closest_pts_tri(pt, V[T[:, 0]], V[T[:, 1]], V[T[:, 2]])
        d = np.linalg.norm(cp - pt, axis=1)
        i = int(np.argmin(d))
        if d[i] < best[0]:
            n = np.cross(V[T[i, 1]] - V[T[i, 0]], V[T[i, 2]] - V[T[i, 0]])
            n = n / (np.linalg.norm(n) + 1e-15)
            best = (float(d[i]), pt, cp[i], i, n)
    # segment vs triangle edges — BROADPHASE: only tris near the segment
    # (centroid within seg half-length + 30 mm of the midpoint). Without this
    # the Python edge loop over every tri dominates the projection runtime.
    mid = (p + q) / 2
    half = np.linalg.norm(q - p) / 2 + 0.03
    cen = (V[T[:, 0]] + V[T[:, 1]] + V[T[:, 2]]) / 3
    near = np.where(np.linalg.norm(cen - mid, axis=1) < half)[0]
    for i in near:
        tri = V[T[i]]
        for e in range(3):
            d, ps, pt = seg_seg_closest(p, q, tri[e], tri[(e + 1) % 3])
            if d < best[0]:
                n = np.cross(tri[1] - tri[0], tri[2] - tri[0])
                n = n / (np.linalg.norm(n) + 1e-15)
                best = (d, ps, pt, int(i), n)
    # MT intersection (piercing) -> d = 0, contact = intersection point
    d0 = seg_tri_dist(p, q, V, T)
    if d0 < best[0]:
        # find the hit triangle (reuse MT math on the fly, first hit)
        A = V[T[:, 0]]; B = V[T[:, 1]]; C = V[T[:, 2]]
        dv = q - p
        e1 = B - A; e2 = C - A
        pv = np.cross(dv, e2)
        det = np.einsum('ij,ij->i', e1, pv)
        m = np.abs(det) > 1e-12
        inv = np.zeros(len(A)); inv[m] = 1.0 / det[m]
        tv = p - A
        u = np.einsum('ij,ij->i', tv, pv) * inv
        qv = np.cross(tv, e1)
        vv = np.dot(qv, dv) * inv
        t = np.einsum('ij,ij->i', e2, qv) * inv
        hit = m & (u >= -1e-9) & (u <= 1 + 1e-9) & (vv >= -1e-9) & (u + vv <= 1 + 1e-9) & (t >= -1e-9) & (t <= 1 + 1e-9)
        idx = np.where(hit)[0]
        if len(idx):
            i = int(idx[0])
            pt = p + dv * t[i]
            n = np.cross(B[i] - A[i], C[i] - A[i])
            n = n / (np.linalg.norm(n) + 1e-15)
            best = (0.0, pt, pt, i, n)
    return best

def frame_geom(f):
    """Same per-frame world geometry as eval_finger.py's main loop."""
    ch = f['ch']; corr = f.get('corr') or {}
    posAcc, quatAcc = drivers_for_frame(ch)
    hq = head_pose_quats(f['head'])
    for nm, q in hq.items():
        quatAcc[nm] = q
    wm0 = frame_world_mats(posAcc, quatAcc)
    extra = {}
    for n in corr:
        sn = san(n)
        if sn.lower() in FSMP_CHEEK and sn.lower() not in CORNER_DRIVE:
            continue
        g = GLB_BY_SAN.get(n)
        if g is None:
            continue
        idx = name2idx[g]; par = parent.get(idx)
        if par is None:
            continue
        pq = wm0(nodes[par].get('name', ''))[:3, :3]
        extra[g] = pq.T @ np.asarray(corr[n], float)
    wm = frame_world_mats(posAcc, quatAcc, extra_local=extra)
    Rj, piv, wpj = jaw_delta_three(ch)
    tj = wpj - Rj @ piv
    H = head_H(f)
    def H_apply(P):
        return (H[:3, :3] @ P.T).T + H[:3, 3]
    lip_world = []
    for half, a, b in lip_caps_3:
        if half == 'lower':
            a2 = (Rj @ (a - piv) + wpj); b2 = (Rj @ (b - piv) + wpj)
            a2, b2 = H_apply(a2[None, :])[0], H_apply(b2[None, :])[0]
        else:
            a2, b2 = H_apply(a[None, :])[0], H_apply(b[None, :])[0]
        lip_world.append((half, a2, b2))
    lo_frame_3 = (Rj @ lo_bind_3.T).T + tj
    up_w = H_apply(up_3); lo_w = H_apply(lo_frame_3)
    skin_mats = np.zeros((len(skin_joints), 4, 4))
    for j in set(int(j) for j in np.unique(roi_j)):
        nm = nodes[skin_joints[j]].get('name', '')
        skin_mats[j] = wm(nm) @ inv_bind[j]
    cheek_w = lbs(roi_pos, roi_j, roi_w, skin_mats)
    remap = {int(v): k for k, v in enumerate(roi_idx_exp)}
    roi_tris_w = np.array([[remap[int(v)] for v in t] for t in roi_tris])
    fingers, fdiag = pose_fingers(f)
    fingers_by_side = {'R': fingers}
    cheek_L = None
    if 'L' in SIDES:
        fingers_by_side['L'] = pose_fingers(f, 'L')[0]
        roi_joints_all_L = set(int(j) for j in np.unique(roi_j_L))
        skin_mats_L = np.zeros((len(skin_joints), 4, 4))
        for j in roi_joints_all_L:
            nm = nodes[skin_joints[j]].get('name', '')
            skin_mats_L[j] = wm(nm) @ inv_bind[j]
        cheek_w_L = lbs(roi_pos_L, roi_j_L, roi_w_L, skin_mats_L)
        remap_L = {int(v): k for k, v in enumerate(roi_idx_exp_L)}
        roi_tris_w_L = np.array([[remap_L[int(v)] for v in t] for t in roi_tris_L])
        cheek_L = (cheek_w_L, roi_tris_w_L)
    return dict(lip_world=lip_world, up_w=up_w, lo_w=lo_w, cheek_w=cheek_w,
                roi_tris_w=roi_tris_w, fingers=fingers_by_side, cheek_L=cheek_L)

import json, os
PROJ_EVAL = os.environ.get('PROJ_EVAL', 'finger_eval.json')
PROJ_OUT = os.environ.get('PROJ_OUT', 'projection_results.json')
# segs that failed a rigid pair in the eval json: R 'index3', L 'L-index3'
fe = json.load(open(PROJ_EVAL))
RIGID = ['teeth_upper', 'lip_upper', 'lip_lower']
targets = []
for r in fe['frames']:
    for pair, v in r['pairs'].items():
        seg, tgt = pair.split(':')
        if seg in ('index3', 'L-index3') and tgt in RIGID and v < 0:
            targets.append((r['frame'], seg))
targets = sorted(set(targets))
print(f'projection targets ({PROJ_EVAL}): {len(targets)} (frame, seg) pairs')
R3 = FINGER_R['DEF-f_index.03.R']  # 0.00526 m (L .03 core radius is the same to 0.01 mm)
results = []
for fi, segname in targets:
    side = 'L' if segname.startswith('L-') else 'R'
    f = [x for x in frames if x['i'] == fi][0]
    g = frame_geom(f)
    a, b = g['fingers'][side]['index'][2].copy(), g['fingers'][side]['index'][3].copy()
    lip_up = [(ca, cb) for half, ca, cb in g['lip_world'] if half == 'upper']
    lip_lo = [(ca, cb) for half, ca, cb in g['lip_world'] if half == 'lower']
    cheek = g['cheek_L'] if side == 'L' else (g['cheek_w'], g['roi_tris_w'])
    def rigid_clearances(a, b):
        d_teeth, _, _, _, _ = seg_tri_closest(a, b, g['up_w'], up_tris)
        c_teeth = (d_teeth - R3) * 1000
        c_lip_up = min((seg_seg_closest(a, b, ca, cb)[0] - (R3 + LIP_R)) * 1000
                       for ca, cb in lip_up)
        c_lip_lo = min((seg_seg_closest(a, b, ca, cb)[0] - (R3 + LIP_R)) * 1000
                       for ca, cb in lip_lo)
        return c_teeth, c_lip_up, c_lip_lo
    def cheek_clearance(a, b):
        return (seg_tri_dist(a, b, cheek[0], cheek[1]) - R3) * 1000
    c0 = rigid_clearances(a, b); ch0 = cheek_clearance(a, b)
    total_push = np.zeros(3); iters = 0
    for it in range(30):
        iters = it + 1
        d_teeth, ps, pt, ti, nrm = seg_tri_closest(a, b, g['up_w'], up_tris)
        c_teeth = (d_teeth - R3) * 1000
        lip_best = None
        for ca, cb in lip_up + lip_lo:
            d, ps2, pt2 = seg_seg_closest(a, b, ca, cb)
            c = (d - (R3 + LIP_R)) * 1000
            if lip_best is None or c < lip_best[0]:
                lip_best = (c, d, ps2, pt2)
        c_lip, d_lip, ps_l, pt_l = lip_best
        if c_teeth >= 0 and c_lip >= 0:
            break
        # push out of the most-violated rigid constraint
        if c_teeth <= c_lip:
            pen = -c_teeth / 1000
            if d_teeth > 1e-9:
                n = (ps - pt) / np.linalg.norm(ps - pt)
            else:
                n = nrm
                if np.dot((a + b) / 2 - pt, n) < 0:
                    n = -n
            push = n * pen
        else:
            pen = -c_lip / 1000
            n = (ps_l - pt_l) / (np.linalg.norm(ps_l - pt_l) + 1e-15)
            push = n * pen
        a = a + push; b = b + push
        total_push += push
    c1 = rigid_clearances(a, b); ch1 = cheek_clearance(a, b)
    corr_mm = float(np.linalg.norm(total_push) * 1000)
    results.append((fi, segname, c0, c1, ch0, ch1, corr_mm, iters))
    print(f'f{fi} {segname}: rigid {c0[0]:7.2f}/{c0[1]:7.2f}/{c0[2]:7.2f} -> '
          f'{c1[0]:7.2f}/{c1[1]:7.2f}/{c1[2]:7.2f} mm (teeth/lipUp/lipLo), '
          f'cheek {ch0:7.2f} -> {ch1:7.2f} mm, correction {corr_mm:5.2f} mm, {iters} iters')
print('---')
worst_res = min(min(r[3]) for r in results)
max_corr = max(r[6] for r in results)
print(f'post-projection worst rigid residual: {worst_res:.2f} mm (bar: >= -0.2 mm)')
print(f'max fingertip correction: {max_corr:.2f} mm over {len(results)} (frame, seg) targets')
json.dump({'bar_mm': -0.2, 'eval': PROJ_EVAL, 'frames': [
    {'frame': fi, 'seg': segname, 'teeth_before': round(c0[0], 3),
     'lip_up_before': round(c0[1], 3), 'lip_lo_before': round(c0[2], 3),
     'cheek_before': round(ch0, 3), 'teeth_after': round(c1[0], 3),
     'lip_up_after': round(c1[1], 3), 'lip_lo_after': round(c1[2], 3),
     'cheek_after': round(ch1, 3),
     'correction_mm': round(corr, 3), 'iters': it}
    for fi, segname, c0, c1, ch0, ch1, corr, it in results]},
    open(PROJ_OUT, 'w'), indent=1)
print(f'wrote {PROJ_OUT}')
print('DONE')
