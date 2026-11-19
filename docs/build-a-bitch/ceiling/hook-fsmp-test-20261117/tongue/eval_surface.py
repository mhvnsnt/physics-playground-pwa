# TRUE SURFACE eval: LBS-skin the 143-vert tongue surface (adri-mouth.json
# tongue patch) with the GLB's real JOINTS_0/WEIGHTS_0 + inverse bind
# matrices, using the per-frame joint matrices from eval_tongue.py's
# v3-driver replication (tongue/ik/jaw bones move; all other joints at rest
# = head-rest frame, common-mode with the teeth). Then exact closest-point
# vs the real teeth triangles (upper static, lower jaw-rotated) per frame.
# This is the SURFACE truth — the bone-sphere model is a conservative
# envelope and the tet-node measure depends on seeding.
import struct, json, math
import numpy as np

WORK = '/home/hatch/workspace/_hook-fsmp-test-20261117/tongue'
src = open(f'{WORK}/eval_tongue.py').read()
ns = {}
exec(src.split('# ---------- run eval')[0], ns)
# reuse: nodes, parent, rest_T/Q/WP/WQ, name2idx, apply_frame_drivers, pose_chain,
# exact_teeth_dist, lo_bind_rest, three_to_blender, RADII, clip frames
nodes = ns['nodes']; parent = ns['parent']; name2idx = ns['name2idx']
rest_WP = ns['rest_WP']; rest_WQ = ns['rest_WQ']
apply_frame_drivers = ns['apply_frame_drivers']; pose_chain = ns['pose_chain']
exact_teeth_dist = ns['exact_teeth_dist']; lo_bind_rest = ns['lo_bind_rest']
three_to_blender = ns['three_to_blender']; qmat = ns['qmat']

GLB = '/home/hatch/workspace/_mouth-tongue-physics-20261109/work/harness_lite/Adri_small.glb'
with open(GLB, 'rb') as f:
    data = f.read()
clen, ctype = struct.unpack('<II', data[12:20])
js = json.loads(data[20:20+clen])
off = 20+clen
blen, btype = struct.unpack('<II', data[off:off+8])
bin_start = off+8
def read_accessor(ai):
    acc = js['accessors'][ai]
    bv = js['bufferViews'][acc['bufferView']]
    comp = {5120:'b',5121:'B',5122:'h',5123:'H',5125:'I',5126:'f'}[acc['componentType']]
    ncomp = {'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[acc['type']]
    stride = bv.get('byteStride', ncomp*struct.calcsize(comp))
    start = bin_start + bv.get('byteOffset',0) + acc.get('byteOffset',0)
    fmt = '<' + comp*ncomp
    return np.array([struct.unpack_from(fmt, data, start + i*stride) for i in range(acc['count'])])
skin = js['skins'][0]
joints = skin['joints']  # joint slot -> node idx
IBM = read_accessor(skin['inverseBindMatrices'])  # per joint slot, 4x4 row-major? (glTF MAT4 column-major!)
IBM = IBM.reshape(-1, 4, 4)
# glTF matrices are column-major: transpose to row-major for our math
IBM = np.transpose(IBM, (0, 2, 1))
mesh = js['meshes'][0]
# gather all prims' POSITION (three space) + JOINTS_0 + WEIGHTS_0
prims = []
for pi, prim in enumerate(mesh['primitives']):
    pos = read_accessor(prim['attributes']['POSITION']).reshape(-1, 3)
    J = read_accessor(prim['attributes']['JOINTS_0']).reshape(-1, 4).astype(int) if 'JOINTS_0' in prim['attributes'] else None
    W = read_accessor(prim['attributes']['WEIGHTS_0']).reshape(-1, 4) if 'WEIGHTS_0' in prim['attributes'] else None
    prims.append((pi, pos, J, W))
print('prims:', [(pi, len(pos)) for pi, pos, _, _ in prims])
mouth = json.load(open(f'{WORK}/w8w9/adri-mouth.json'))
tongue_verts_B = np.array(mouth['tongue']['verts'])  # Blender bind space, 143
# match each tongue vert (Blender) to a GLB mesh vert (three -> Blender)
allpos_B = []
for pi, pos, J, W in prims:
    pB = np.stack([pos[:, 0], -pos[:, 2], pos[:, 1]], axis=1)
    allpos_B.append((pi, pB))
match = []
for vi, tv in enumerate(tongue_verts_B):
    best = (1e9, None, None)
    for pi, pB in allpos_B:
        d = np.linalg.norm(pB - tv, axis=1)
        k = int(np.argmin(d))
        if d[k] < best[0]: best = (float(d[k]), pi, k)
    match.append(best)
errs = [m[0] for m in match]
print(f'tongue vert matching: max err {max(errs)*1000:.3f} mm, mean {np.mean(errs)*1000:.3f} mm, unmatched(>1mm): {sum(1 for e in errs if e > 0.001)}')
# joints weighting the tongue verts
from collections import Counter
jc = Counter()
for vi, (err, pi, k) in enumerate(match):
    J, W = prims[pi][2], prims[pi][3]
    for s in range(4):
        if W[k, s] > 0.01:
            jc[nodes[joints[J[k, s]]].get('name', '')] += 1
print('joints weighting tongue verts (w>0.01):', dict(jc))
# per-frame joint world matrices: need delta for every joint in jc.
# pose_chain only returns the tongue chain; extend: compute world matrices for
# ALL nodes per frame is expensive in Python loops — instead compute deltas only
# for moving joints (tongue/ik/lowerJaw/lowerTeeth/tongue_root) and identity for the rest.
MOVING = ['tongue01','tongue02','tongue03','tongue04','ik_tongue01','ik_tongue02','ik_tongue03','ik_tongue04','lowerJaw','lowerTeeth','tongue_root']
# rest world matrix per joint slot (three space, 4x4)
rest_M = {}
for si, ni in enumerate(joints):
    R = qmat(rest_WQ[ni]); p = rest_WP[ni]
    M = np.eye(4); M[:3,:3] = R; M[:3,3] = p
    rest_M[si] = M
# skinned rest position check: LBS at rest must reproduce the mesh verts
def lbs(verts_local, joint_M):
    # verts_local: (N,3) mesh-local; joint_M: slot -> 4x4 world matrix (three)
    out = np.zeros((len(verts_local), 3))
    for vi, (err, pi, k) in enumerate(match):
        J, W = prims[pi][2], prims[pi][3]
        v = np.append(verts_local[vi], 1.0)
        acc = np.zeros(3)
        for s in range(4):
            w = W[k, s]
            if w <= 0: continue
            slot = int(J[k, s])
            M = joint_M[slot] @ IBM[slot]
            acc += w * (M @ v)[:3]
        out[vi] = acc
    return out
# mesh-local positions of the tongue verts (three space)
verts_local = []
for vi, (err, pi, k) in enumerate(match):
    verts_local.append(prims[pi][1][k])
verts_local = np.array(verts_local)
sk_rest = lbs(verts_local, rest_M)
# compare skinned rest (three) vs mouth.json tongue verts (Blender->three)
tv_three = np.stack([tongue_verts_B[:,0], tongue_verts_B[:,2], -tongue_verts_B[:,1]], axis=1)
print(f'LBS rest check: max |skinned-rest - mouth verts| {np.max(np.linalg.norm(sk_rest-tv_three,axis=1))*1000:.3f} mm')
# ---- per-frame surface clearance ----
clip = json.load(open('/home/hatch/workspace/_hook-fsmp-test-20261117/render_data_hook_r4.json'))
raw = json.load(open(f'{WORK}/tongue_eval_raw.json'))
tx_phase = 0.0
rows = []
for fr in raw['frames']:
    fno = fr['frame']
    ch = clip['frames'][fno]['ch']
    posAcc, quatAcc, tx_phase = apply_frame_drivers(ch, tx_phase)
    pos, mats, (R_delta_B, pivot_B, jaw_wp_B) = pose_chain(posAcc, quatAcc)
    t_delta_B = jaw_wp_B - R_delta_B @ pivot_B
    lo_frame = (R_delta_B @ lo_bind_rest.T).T + t_delta_B
    # per-frame joint world matrices (three): moving joints from mats, rest otherwise
    joint_M = {}
    for si, ni in enumerate(joints):
        nm = nodes[ni].get('name','')
        if nm in mats:
            R, p = mats[nm]
            M = np.eye(4); M[:3,:3] = R; M[:3,3] = p
            joint_M[si] = M
        else:
            joint_M[si] = rest_M[si]
    sk = lbs(verts_local, joint_M)
    skB = np.stack([sk[:,0], -sk[:,2], sk[:,1]], axis=1)  # three -> Blender
    # exact distance per vert (upper static + lower jaw-rotated); min over verts
    worst = 1e9; worst_vi = -1; worst_which = ''
    for vi in range(len(skB)):
        du, dl = exact_teeth_dist(skB[vi], lo_frame)
        d = min(du, dl)
        if d < worst:
            worst = d; worst_vi = vi; worst_which = 'lower' if dl < du else 'upper'
    rows.append({'frame': fno, 'tongueOut': fr['tongueOut'], 'txTongueCurl': fr['txTongueCurl'],
                 'jawOpen': fr['jawOpen'], 'minSurfDistMm': round(float(worst*1000), 3),
                 'worstVert': worst_vi, 'worstTeeth': worst_which})
    if fno % 40 == 0:
        print(f'  f{fno} minSurfDist {worst*1000:.2f} mm ({worst_which}, vert {worst_vi})')
json.dump(rows, open(f'{WORK}/surface_eval.json','w'), indent=1)
print(f'\n== surface eval: {len(rows)} frames ==')
print('min surface distance overall: %.2f mm (0 = touching, <0 impossible for exact distance; surface penetration is measured vs the SURFACE, so clearance = dist)' % min(r['minSurfDistMm'] for r in rows))
print('frames with minSurfDist < 1.5mm (within one node radius — contact zone):', sum(1 for r in rows if r['minSurfDistMm'] < 1.5))
print('frames with minSurfDist < 0.5mm:', sum(1 for r in rows if r['minSurfDistMm'] < 0.5))
print('worst 5:', sorted(rows, key=lambda r: r['minSurfDistMm'])[:5])
print('best 5:', sorted(rows, key=lambda r: -r['minSurfDistMm'])[:5])
