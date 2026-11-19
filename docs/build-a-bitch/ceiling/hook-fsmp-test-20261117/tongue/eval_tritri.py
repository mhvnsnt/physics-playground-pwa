# DEFINITIVE surface-intersection test: triangle-triangle intersection (SAT)
# between the LBS-posed tongue surface and the real teeth triangles, per frame.
# Distance >= 0 can never prove crossing; intersecting triangles prove the
# tongue surface visibly passes THROUGH the teeth.
import json, math
import numpy as np

WORK = '/home/hatch/workspace/_hook-fsmp-test-20261117/tongue'
src = open(f'{WORK}/eval_surface.py').read()
ns = {}
exec(src.split('# ---- per-frame surface clearance ----')[0], ns)
lbs = ns['lbs']; match = ns['match']; verts_local = ns['verts_local']; prims = ns['prims']
joints = ns['joints']; nodes = ns['nodes']; rest_M = ns['rest_M']
mouth = ns['mouth']; apply_frame_drivers = ns['apply_frame_drivers']; pose_chain = ns['pose_chain']
lo_bind_rest = ns['lo_bind_rest']
clip = json.load(open('/home/hatch/workspace/_hook-fsmp-test-20261117/render_data_hook_r4.json'))
raw = json.load(open(f'{WORK}/tongue_eval_raw.json'))
up = mouth['teeth_upper_bind']; lo = mouth['teeth_lower_jaw_local']
up_verts = np.array(up['verts']); up_tris = np.array(up['tris'])
lo_verts = np.array(lo['verts']); lo_tris = np.array(lo['tris'])
J = np.array(mouth['lowerJaw_matrix_local'])
lo_bind = (J[:3, :3] @ lo_verts.T).T + J[:3, 3]
tongue_tris = np.array(mouth['tongue']['tris'])  # 250 tris over the 143 verts

def tri_tri_sat(A, B):
    # A: (Na,3,3) tongue tris; B: (Nb,3,3) teeth tris. Returns boolean (Na,Nb) intersect.
    # SAT axes: nA, nB, cross(eA, eB) 9x. Vectorised over pairs via broadcasting in chunks.
    Na, Nb = len(A), len(B)
    out = np.zeros((Na, Nb), dtype=bool)
    # broadphase: AABB overlap
    a_min = A.min(axis=1); a_max = A.max(axis=1)
    b_min = B.min(axis=1); b_max = B.max(axis=1)
    ov = (a_min[:, None, :] <= b_max[None, :, :]).all(axis=2) & (b_min[None, :, :] <= a_max[:, None, :]).all(axis=2)
    ia, ib = np.where(ov)
    if len(ia) == 0:
        return out, 0
    P = A[ia]; Q = B[ib]  # (K,3,3)
    def edges(T):
        return np.stack([T[:, 1] - T[:, 0], T[:, 2] - T[:, 1], T[:, 0] - T[:, 2]], axis=1)  # (K,3,3)
    eA, eB = edges(P), edges(Q)
    nA = np.cross(eA[:, 0], eA[:, 1]); nB = np.cross(eB[:, 0], eB[:, 1])
    nA = nA / (np.linalg.norm(nA, axis=1, keepdims=True) + 1e-12)
    nB = nB / (np.linalg.norm(nB, axis=1, keepdims=True) + 1e-12)
    axes = [nA, nB]
    for i in range(3):
        for j in range(3):
            c = np.cross(eA[:, i], eB[:, j])
            l = np.linalg.norm(c, axis=1, keepdims=True)
            axes.append(c / np.where(l < 1e-12, 1, l))
    sep = np.zeros(len(ia), dtype=bool)
    for ax in axes:
        pa = np.einsum('kij,kj->ki', P, ax)  # (K,3) projections of P verts
        pb = np.einsum('kij,kj->ki', Q, ax)
        sep |= (pa.max(axis=1) < pb.min(axis=1) - 1e-9) | (pb.max(axis=1) < pa.min(axis=1) - 1e-9)
        if sep.all():
            break
    out[ia[~sep], ib[~sep]] = True
    return out, len(ia)

tx_phase = 0.0
rows = []
for fr in raw['frames']:
    fno = fr['frame']
    ch = clip['frames'][fno]['ch']
    posAcc, quatAcc, tx_phase = apply_frame_drivers(ch, tx_phase)
    pos, mats, (R_delta_B, pivot_B, jaw_wp_B) = pose_chain(posAcc, quatAcc)
    t_delta_B = jaw_wp_B - R_delta_B @ pivot_B
    lo_frame = (R_delta_B @ lo_bind.T).T + t_delta_B
    joint_M = {}
    for si, ni in enumerate(joints):
        nm = nodes[ni].get('name', '')
        if nm in mats:
            R, p = mats[nm]
            M = np.eye(4); M[:3, :3] = R; M[:3, 3] = p
            joint_M[si] = M
        else:
            joint_M[si] = rest_M[si]
    sk = lbs(verts_local, joint_M)
    skB = np.stack([sk[:, 0], -sk[:, 2], sk[:, 1]], axis=1)
    A = skB[tongue_tris]
    Bu = up_verts[up_tris]
    Bl = lo_frame[lo_tris]
    iu, cu = tri_tri_sat(A, Bu)
    il, cl = tri_tri_sat(A, Bl)
    rows.append({'frame': fno, 'tongueOut': fr['tongueOut'], 'txTongueCurl': fr['txTongueCurl'],
                 'jawOpen': fr['jawOpen'], 'nIntersectUpper': int(iu.sum()),
                 'nIntersectLower': int(il.sum()), 'candPairs': int(cu + cl)})
json.dump(rows, open(f'{WORK}/tritri_eval.json', 'w'), indent=1)
nL = sum(r['nIntersectLower'] for r in rows); nU = sum(r['nIntersectUpper'] for r in rows)
print(f'== tri-tri: {len(rows)} frames ==')
print(f'total intersecting tongue/teeth triangle pairs: lower={nL} upper={nU}')
print(f'frames with >=1 lower intersection: {sum(1 for r in rows if r["nIntersectLower"]>0)}/158')
print(f'frames with >=1 upper intersection: {sum(1 for r in rows if r["nIntersectUpper"]>0)}/158')
print('worst lower frames:', sorted(rows, key=lambda r: -r['nIntersectLower'])[:8])
print('frames with ZERO intersections:', sum(1 for r in rows if r['nIntersectLower']==0 and r['nIntersectUpper']==0))
