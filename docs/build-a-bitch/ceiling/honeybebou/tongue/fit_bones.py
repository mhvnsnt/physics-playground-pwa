# LANE 3 (Honeybebou new-model) — fit_bones.py
# Least-squares fit of tongue01-04 bone TRANSLATIONS ONLY (rotations fixed at
# kinematic) to the LIVE XPBD tet-tongue skinned surface (skinned_honey.json),
# per frame, in Blender bind space — then converted to parent-local positions +
# local quaternions in THREE.js space for the harness (tongue_step.js contract).
# REBUILT 2026-11-18 after the ~01:37 UTC VM reboot wiped /tmp (original lost).
# Canonical copy lives in the lane workdir; outputs to the workdir too.
#
# MATH (linear system, corrected from an earlier w*R version during writing):
#   LBS: v = sum_j w_j * (R_j * y_j + t_j),  y_j = ibm_j * v_rest
#   The unknown translation t_j enters as w_j * I (identity block), with
#   R_j * y_j folded into the constant c = sum_j w_j * R_j * y_j (all joints,
#   kinematic R). Joints other than tongue01-04 (lowerTeeth, lowerJaw,
#   DEF-spine.007) stay at their KINEMATIC world translation — their
#   w_j * t_j term also folds into c. So: v_fit = c + sum_{j in fit} w_j * t_j.
#   Solve lstsq for the 12 unknowns (4 bones x 3) per frame.
# Parent-local conversion (chain order tongue01 -> tongue04):
#   parent world rotation is KINEMATIC; parent world position is FITTED for
#   tongue01-04 ancestors (tongue01's parent lowerTeeth is kinematic).
#   p_local(three) = R_parent(three)^T * (p_world_fit(three) - p_parent_world(three))
#   q_local(three) = quat(R_parent(three)^T * R_world_kin(three))
# Conversions: three->Blender p: [x,-z,y]; Blender->three p: [x,z,-y];
#   R_blender = C * R_three * C^T, R_three = C^T * R_blender * C,
#   C = [[1,0,0],[0,0,-1],[0,1,0]].
import struct, json, math
import numpy as np

# Exact-teeth closest-point machinery (hook lane's eval_tongue.py, top part
# only — teeth triangles + closest_pt_tri + lo_bind_rest). NOTE: that file
# still carries the qmul typo Lane 5 found; the parts used here (static teeth
# geometry, closest-point) do not use quats and are unaffected. The lower-
# teeth frame per frame is built from bone_matrices_honey.json's lowerJaw
# delta (NOT from eval_tongue.py's pose_chain), so the typo cannot leak in.
_ns = {}
exec(open('/home/hatch/workspace/_hook-fsmp-test-20261117/tongue/eval_tongue.py').read().split('# ---------- run eval')[0], _ns)
exact_teeth_dist = _ns['exact_teeth_dist']
lo_bind_rest = _ns['lo_bind_rest']

WORK = '/home/hatch/workspace/_honeybebou-newmodel-20261117/tongue'
GLB = '/home/hatch/workspace/_honeybebou-face-20261117/render/hook-www/Adri.glb'
TET = '/home/hatch/workspace/_hook-fsmp-test-20261117/tongue/w8w9/adri-tongue-tet.json'
BONE_MATS = WORK + '/bone_matrices_honey.json'
XPBD_EVAL = WORK + '/xpbd_eval_honey5.json'
SKINNED = WORK + '/skinned_honey5.json'
OUT = WORK + '/tongue_corrected.json'

C = np.array([[1., 0., 0.], [0., 0., -1.], [0., 1., 0.]])  # three -> Blender rotation
CT = C.T
FIT_BONES = ['tongue01', 'tongue02', 'tongue03', 'tongue04']

def qmat(q):
    x, y, z, w = q
    return np.array([
        [1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)],
        [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)],
        [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])
def mat_to_quat(R):
    # rotation matrix -> xyzw quat (Shepperd / three.js Matrix4.extractRotation style)
    t = np.trace(R)
    if t > 0:
        s = math.sqrt(t + 1.0) * 2
        return np.array([ (R[2,1]-R[1,2])/s, (R[0,2]-R[2,0])/s, (R[1,0]-R[0,1])/s, 0.25*s ])
    if R[0,0] > R[1,1] and R[0,0] > R[2,2]:
        s = math.sqrt(1.0 + R[0,0] - R[1,1] - R[2,2]) * 2
        return np.array([ 0.25*s, (R[0,1]+R[1,0])/s, (R[0,2]+R[2,0])/s, (R[2,1]-R[1,2])/s ])
    if R[1,1] > R[2,2]:
        s = math.sqrt(1.0 + R[1,1] - R[0,0] - R[2,2]) * 2
        return np.array([ (R[0,1]+R[1,0])/s, 0.25*s, (R[1,2]+R[2,1])/s, (R[0,2]-R[2,0])/s ])
    s = math.sqrt(1.0 + R[2,2] - R[0,0] - R[1,1]) * 2
    return np.array([ (R[0,2]+R[2,0])/s, (R[1,2]+R[2,1])/s, 0.25*s, (R[1,0]-R[0,1])/s ])
def three_to_blender(p): return np.array([p[0], -p[2], p[1]])
def blender_to_three(p): return np.array([p[0], p[2], -p[1]])

# ---------- GLB parse (JSON + BIN chunks, generic accessor reader) ----------
with open(GLB, 'rb') as f:
    magic, ver, length = struct.unpack('<III', f.read(12))
    clen, ctype = struct.unpack('<II', f.read(8))
    js = json.loads(f.read(clen))
    blen, btype = struct.unpack('<II', f.read(8))
    bin_data = f.read(blen)
COMP = {5120: 'b', 5121: 'B', 5122: 'h', 5123: 'H', 5125: 'I', 5126: 'f'}
NCOMP = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
def read_accessor(ai):
    acc = js['accessors'][ai]
    bv = js['bufferViews'][acc['bufferView']]
    off = bv.get('byteOffset', 0) + acc.get('byteOffset', 0)
    n = NCOMP[acc['type']]
    fmt = '<' + COMP[acc['componentType']] * (acc['count'] * n)
    stride = bv.get('byteStride')
    if stride and stride != n * struct.calcsize('<' + COMP[acc['componentType']]):
        # strided: read element by element
        out = []
        sz = struct.calcsize('<' + COMP[acc['componentType']])
        for i in range(acc['count']):
            o = off + i * stride
            out.extend(struct.unpack_from('<' + COMP[acc['componentType']] * n, bin_data, o))
        arr = np.array(out)
    else:
        arr = np.array(struct.unpack_from(fmt, bin_data, off))
    arr = arr.reshape((acc['count'], n) if n > 1 else (acc['count'],))
    if acc['type'] == 'MAT4':
        # glTF matrices are COLUMN-major; numpy reshape is row-major, which
        # silently TRANSPOSES every matrix (found 2026-11-18: ibm@M_rest was
        # a ~98 deg X-rotation with the translation in the bottom row, and
        # the rest-identity LBS was 1411mm off; after transposing it is
        # 0.0005mm). Transpose each matrix back here so all MAT4 reads are
        # correct.
        arr = arr.reshape((-1, 4, 4)).transpose(0, 2, 1).reshape((-1, 16))
    return arr

nodes = js['nodes']
parent = {}
for i, n in enumerate(nodes):
    for c in n.get('children', []):
        parent[c] = i
name2idx = {}
for i, n in enumerate(nodes):
    name2idx.setdefault(n.get('name', ''), i)
# rest world matrices (three space) for every node, via recursion
rest_T = {i: np.array(n.get('translation', [0., 0., 0.]), float) for i, n in enumerate(nodes)}
# Normalise on load: glTF rotations are float32 (~1e-7 norm error); chaining
# them without normalising drifts rest world quats off unit. (Same fix as
# eval_honey.py, 2026-11-18 — Lane 5 qmul-typo follow-up.)
rest_Q = {}
for i, n in enumerate(nodes):
    _q = np.array(n.get('rotation', [0., 0., 0., 1.]), float)
    _n = np.linalg.norm(_q)
    rest_Q[i] = _q / _n if _n > 0 else np.array([0., 0., 0., 1.])
def qmul(a, b):
    ax, ay, az, aw = a; bx, by, bz, bw = b
    return np.array([aw*bx + ax*bw + ay*bz - az*by, aw*by - ax*bz + ay*bw + az*bx,
                     aw*bz + ax*by - ay*bx + az*bw, aw*bw - ax*bx - ay*by - az*bz])
def qrot(q, v):
    qv = np.array([q[0], q[1], q[2]]); s = q[3]
    return v + 2 * np.cross(qv, np.cross(qv, v) + s * v)
rest_WP, rest_WQ = {}, {}
def rest_world(i):
    if i in rest_WP: return rest_WP[i], rest_WQ[i]
    p = parent.get(i)
    if p is None:
        wp, wq = rest_T[i].copy(), rest_Q[i].copy()
    else:
        pp, pq = rest_world(p)
        wp = pp + qrot(pq, rest_T[i])
        wq = qmul(pq, rest_Q[i])
    rest_WP[i], rest_WQ[i] = wp, wq
    return wp, wq
for i in range(len(nodes)):
    rest_world(i)
# SELF-TEST (Lane 5 pattern — added 2026-11-18 after Lane 5 caught a qmul typo
# here: z-component read az*bx instead of az*bw). Right-identity catches that
# typo: with az*bx, qmul(q, [0,0,0,1]) returns z=0 instead of q's z.
_qt = np.array([0.2, -0.3, 0.5, 0.8]); _qt = _qt / np.linalg.norm(_qt)
assert abs(np.linalg.norm(qmul(_qt, _qt)) - 1.0) < 1e-12, 'qmul does not preserve unit norm'
assert np.allclose(qmul(_qt, np.array([0., 0., 0., 1.])), _qt, atol=1e-12), 'qmul(q, identity) != q'
assert np.allclose(qmul(np.array([0., 0., 0., 1.]), _qt), _qt, atol=1e-12), 'qmul(identity, q) != q'
for _i in range(len(nodes)):
    assert abs(np.linalg.norm(rest_WQ[_i]) - 1.0) < 1e-6, f'rest world quat {_i} not unit'
print('== qmul self-test PASS (norm + identity, all rest quats unit) ==')

# ---------- tongue surface verts (tet tongue_surface_vert_ids -> prim 7) ----------
mesh = js['meshes'][0]
prims = mesh['primitives']
# global vert id = cumulative POSITION counts across primitives in order
starts = []
tot = 0
for pr in prims:
    starts.append(tot)
    tot += js['accessors'][pr['attributes']['POSITION']]['count']
tet = json.load(open(TET))
surf_ids = tet['tongue_surface_vert_ids']
assert len(surf_ids) == 143, f'surface vert count {len(surf_ids)} != 143'
PRIM = 7
p7 = prims[PRIM]
pos3 = read_accessor(p7['attributes']['POSITION']).astype(float)  # three space, metres
joints = read_accessor(p7['attributes']['JOINTS_0']).astype(int)
weights = read_accessor(p7['attributes']['WEIGHTS_0']).astype(float)
skin = js['skins'][0]
ibm = read_accessor(skin['inverseBindMatrices']).astype(float).reshape((-1, 4, 4))
joint_names = [nodes[j].get('name', '') for j in skin['joints']]
print(f'prim7 verts: {len(pos3)}; skin joints: {len(joint_names)}; ibm: {ibm.shape}')
# SURFACE PAIRING (surf_pairing.json, derive_pairing2.py): the tet's
# tongue_surface_vert_ids do NOT index prim-7 verts by cumulative POSITION
# concatenation (local = gid - 12750 was WRONG — snap distances disagreed by
# mean 22.9mm; the tet was built in Blender headless, whose vertex numbering
# differs). The true pairing is the Hungarian optimum under the snap-
# distance cost (110/130 high-confidence, cost_sum median 0.024mm; the 4
# multi-node "low" slots are UV-seam duplicates with IDENTICAL joints +
# weights, so immaterial). surf_local is defined HERE, before y/weights are
# computed, so every downstream array uses the paired vert.
_pair = json.load(open(WORK + '/surf_pairing.json'))['pairing']
surf_local = np.array([_p['local'] if _p['local'] is not None else 0 for _p in _pair])
fit_slots = [_p['slot'] for _p in _pair if _p['local'] is not None and _p['n_nodes'] >= 2]
print(f'surface pairing: {len(fit_slots)}/143 slots in fit (>=2 nodes); '
      f'masked: {143 - len(fit_slots)} (13 zero-snap + 13 one-node ambiguous)')
# joints actually weighting the surface + weight-sum check
used = sorted(set(joints[surf_local].ravel().tolist()))
print('joints weighting the 143 surface verts:', [joint_names[j] for j in used])
wsum = weights[surf_local].sum(axis=1)
print('weight sums: min %.4f max %.4f' % (wsum.min(), wsum.max()))
weights_s = weights[surf_local] / wsum[:, None]  # normalise (three.js does this at load)
pos_rest_B = np.array([three_to_blender(p) for p in pos3[surf_local]])  # Blender bind space
# y_j = ibm_j(Blender) * v_rest(Blender), per vert per joint slot (4 slots)
C4 = np.eye(4); C4[:3, :3] = C
C4T = C4.T
y = np.zeros((143, 4, 3))
for s in range(143):
    v = np.append(pos_rest_B[s], 1.0)
    for k in range(4):
        j = joints[surf_local[s], k]
        ibm_B = C4 @ ibm[j] @ C4T
        y[s, k] = (ibm_B @ v)[:3]

# valid fit slots (from the pairing above; surf_local already paired)
valid_idx = np.array(fit_slots)
NV = len(valid_idx)
y_v = y[valid_idx]
j_v = joints[surf_local[valid_idx]]
w_v = weights_s[valid_idx]
boneMats = json.load(open(BONE_MATS))
xpbd = json.load(open(XPBD_EVAL))
skinned = json.load(open(SKINNED))
assert xpbd['n'] == 216 and not xpbd.get('partial'), 'xpbd eval not final 216f'
xpbd_rows = {r['frame']: r for r in xpbd['rows']}
skin_frames = {f['frame']: np.array(f['skinned'], float).reshape((143, 3)) for f in skinned['frames']}
assert set(skin_frames) == set(range(216)), 'skinned frames != 0..215'
# rest world matrices in Blender space, per joint name (from GLB rest world)
def rest_M_blender(nm):
    idx = name2idx[nm]
    R3 = qmat(rest_WQ[idx])
    RB = C @ R3 @ CT
    pB = three_to_blender(rest_WP[idx])
    return RB, pB
# kinematic frame world matrix (Blender) for a bone in boneMats, else rest
def frame_M_blender(nm, bm):
    RB0, pB0 = rest_M_blender(nm)
    if nm in bm:
        RdB = np.array(bm[nm]['R']); tB = np.array(bm[nm]['t'])
        R = RdB @ RB0
        t = RdB @ pB0 + tB
        return R, t
    return RB0, pB0

# ---------- per-frame fit ----------
# FIX (C) — render width channel (Lane B): per-bone transverse scale from
# the SOLVED tet (RMS transverse radius of the skinned surface vs rest,
# per bone group, in Blender bind space). The scale is measured from the
# sim per frame — never a hand-tuned curve vs tongueOut. Stored as LOCAL
# scales (world target / parent world target) because three.js bone scale
# composes down the chain: local(tongue01) = r1, local(tongue02) = r2/r1,
# local(tongue03) = r3/r2, local(tongue04) = r4/r3, so the composed world
# scale at each station equals the tet-measured ratio. Applied on the
# bone's local X/Z only (local Y is the chain axis — length untouched).
# Transverse axis per bone (positions only): direction to its neighbour(s)
# along the chain at bind.
_rest_p = boneMats['rest']
def _sub(a, b): return np.array([a[0] - b[0], a[1] - b[1], a[2] - b[2]])
def _norm(v):
    n = np.linalg.norm(v)
    return v / n if n > 0 else v
AXIS_B = {
    'tongue01': _norm(_sub(_rest_p['tongue02']['pBlender'], _rest_p['tongue01']['pBlender'])),
    'tongue02': _norm(_sub(_rest_p['tongue03']['pBlender'], _rest_p['tongue01']['pBlender'])),
    'tongue03': _norm(_sub(_rest_p['tongue04']['pBlender'], _rest_p['tongue02']['pBlender'])),
    'tongue04': _norm(_sub(_rest_p['tongue04']['pBlender'], _rest_p['tongue03']['pBlender'])),
}
# dominant joint (max weight) per valid slot -> bone group
_dom_joint = np.array([joint_names[j_v[s, np.argmax(w_v[s])]] for s in range(NV)])
def transverse_rms(verts, axis):
    if len(verts) < 3:
        return None
    c = verts.mean(axis=0)
    off = verts - c
    along = off @ axis
    trans = off - np.outer(along, axis)
    return float(np.sqrt((trans ** 2).sum(axis=1).mean()))
SCALE_CLAMP = (0.4, 1.15)  # guard against fit noise, not tuning
out_frames = {}
res_max_all, res_mean_all, corr_max_all, fit_clear_all = [], [], [], []
ratio_by_frame = {}
for fno in range(216):
    bm = boneMats['frames'][str(fno)]
    target = skin_frames[fno][valid_idx]  # (NV,3) Blender, metres — masked slots excluded
    # kinematic R per joint slot (Blender); constant c = sum_j w_j * R_j * y_j
    # plus fixed-joint translation terms folded in
    Rj = {}  # joint name -> R (Blender)
    tj_kin = {}  # joint name -> kinematic world translation (Blender)
    for j in used:
        nm = joint_names[j]
        R, t = frame_M_blender(nm, bm)
        Rj[nm] = R; tj_kin[nm] = t
    c = np.zeros((NV, 3))
    for s in range(NV):
        for k in range(4):
            nm = joint_names[j_v[s, k]]
            w = w_v[s, k]
            if w == 0: continue
            c[s] += w * (Rj[nm] @ y_v[s, k] + tj_kin[nm])
    # design matrix: (NV*3) x 12 — unknown translation enters as w*I
    A = np.zeros((NV * 3, 12))
    for s in range(NV):
        for k in range(4):
            nm = joint_names[j_v[s, k]]
            if nm not in FIT_BONES: continue
            w = w_v[s, k]
            if w == 0: continue
            j = FIT_BONES.index(nm)
            for a in range(3):
                A[s * 3 + a, j * 3 + a] = w
    b = (target - c).reshape(-1)
    sol, *_ = np.linalg.lstsq(A, b, rcond=None)
    t_fit = {nm: sol[i * 3:(i + 1) * 3] for i, nm in enumerate(FIT_BONES)}
    v_fit = (c + (A @ sol).reshape((NV, 3)))
    # kinematic LBS surface (for the correction magnitude)
    v_kin = c.copy()  # c already includes ALL joints' kinematic R*y + t
    resid = np.linalg.norm(v_fit - target, axis=1) * 1000  # mm
    corr = np.linalg.norm(target - v_kin, axis=1) * 1000
    res_max_all.append(resid.max()); res_mean_all.append(resid.mean()); corr_max_all.append(corr.max())
    # ---- fitted-mesh clearance vs REAL teeth (exact closest-point) ----
    # This is the render's acceptance metric: the FITTED mesh is what the
    # harness renders, so its clearance (not the tet's) decides whether the
    # video visibly clips. Lower teeth frame from the frame's lowerJaw delta.
    R_low = np.array(bm['lowerJaw']['R']); t_low = np.array(bm['lowerJaw']['t'])
    lo_frame = (R_low @ lo_bind_rest.T).T + t_low
    dmin = 1e9; dmin_slot = -1; dmin_which = ''
    for s in range(NV):
        du, dl = exact_teeth_dist(v_fit[s], lo_frame)
        d = du if du < dl else dl
        if d < dmin:
            dmin, dmin_slot = d, int(valid_idx[s])
            dmin_which = 'upper' if du < dl else 'lower'
    fit_clear_all.append(dmin * 1000)
    # ---- FIX (C): per-bone transverse scale from the SOLVED surface ----
    # RMS transverse radius of the skinned (solved) surface vs the rest
    # surface, per bone group (dominant joint). The transverse plane is
    # perpendicular to the LOCAL chain axis AT THAT FRAME (from the fitted
    # bone positions) — using the fixed bind axis would leak longitudinal
    # spread into the transverse RMS wherever the chain curves at
    # protrusion (worst at tongue02, the bend point). Rest RMS uses the
    # bind chain axes (AXIS_B). The ratio is orientation/curvature-free.
    _fit_pos = {nm: tj_kin[nm] + t_fit[nm] for nm in FIT_BONES}
    _fit_pos['lowerTeeth'] = tj_kin['lowerTeeth']
    def _axis_at(nm):
        _seq = ['lowerTeeth', 'tongue01', 'tongue02', 'tongue03', 'tongue04']
        _i = _seq.index(nm)
        _a = _fit_pos[_seq[max(0, _i - 1)]]
        _b = _fit_pos[_seq[min(len(_seq) - 1, _i + 1)]]
        return _norm(_b - _a)
    ratio_raw, ratio = {}, {}
    for nm in FIT_BONES:
        g = np.where(_dom_joint == nm)[0]
        r_rest = transverse_rms(pos_rest_B[valid_idx[g]], AXIS_B[nm])
        r_solv = transverse_rms(target[g], _axis_at(nm))
        if r_rest is None or r_solv is None or r_rest <= 0:
            ratio_raw[nm] = None; ratio[nm] = 1.0
        else:
            ratio_raw[nm] = r_solv / r_rest
            ratio[nm] = min(SCALE_CLAMP[1], max(SCALE_CLAMP[0], ratio_raw[nm]))
    ratio_by_frame[fno] = ratio
    # local scales (world ratio / parent world ratio), X/Z only
    scales_out = {}
    _prev = 1.0
    for nm in FIT_BONES:
        _loc = ratio[nm] / _prev
        _prev = ratio[nm]
        scales_out[nm] = [round(float(_loc), 4), 1.0, round(float(_loc), 4)]
    # ---- parent-local conversion (chain order, three.js space) ----
    # world rotations (kinematic, three) + world translations (Blender->three)
    # BUG FIX 2026-11-18 (found by own-eyes gate: the render showed the tongue
    # as a ribbon down the chest): t_fit is the least-squares DELTA added to
    # the kinematic translation (v_fit = c + A@sol, c already contains t_kin),
    # NOT the absolute world position. The old code fed the delta straight
    # into blender_to_three, so pw3 was ~0 and p_local came out ~1.6m (the
    # negative of the parent's world position) — the harness then placed the
    # tongue bones at the model origin and the mesh stretched mouth->origin.
    # Absolute fitted world translation = tj_kin + t_fit.
    Rw3 = {nm: CT @ Rj[nm] @ C for nm in Rj}
    pw3 = {}
    for nm in FIT_BONES:
        pw3[nm] = blender_to_three(tj_kin[nm] + t_fit[nm])
    # parent world position/rotation (three): tongue01 <- lowerTeeth (kinematic);
    # tongue02-04 <- previous tongue bone (FITTED position, kinematic rotation)
    parent_of = {'tongue01': 'lowerTeeth', 'tongue02': 'tongue01',
                 'tongue03': 'tongue02', 'tongue04': 'tongue03'}
    # kinematic parent world for lowerTeeth (three)
    Rlt_B, tlt_B = frame_M_blender('lowerTeeth', bm)
    pw3['lowerTeeth'] = blender_to_three(tlt_B)
    Rw3['lowerTeeth'] = CT @ Rlt_B @ C
    bones_out = {}
    for nm in FIT_BONES:
        pn = parent_of[nm]
        Rp = Rw3[pn]; pp = pw3[pn]
        p_local = Rp.T @ (pw3[nm] - pp)
        q_local = mat_to_quat(Rp.T @ Rw3[nm])
        bones_out[nm] = {'p': [round(float(v), 6) for v in p_local],
                         'q': [round(float(v), 6) for v in q_local]}
    # SANITY (added with the delta fix — the ribbon bug above): parent-local
    # bone offsets are ~20mm; a 1.6m p_local means the delta/absolute mix-up
    # is back. Plus a full round-trip: composing the emitted p/q up the chain
    # must reproduce the absolute fitted world positions (tj_kin + t_fit).
    for nm in FIT_BONES:
        assert np.linalg.norm(bones_out[nm]['p']) < 0.1, \
            f'f{fno} {nm} p_local absurd: {bones_out[nm]["p"]}'
    _Rw = {'lowerTeeth': Rw3['lowerTeeth']}; _pw = {'lowerTeeth': pw3['lowerTeeth']}
    for nm in FIT_BONES:
        pn = parent_of[nm]
        _Rw[nm] = _Rw[pn] @ qmat(np.array(bones_out[nm]['q']))
        _pw[nm] = _pw[pn] + _Rw[pn] @ np.array(bones_out[nm]['p'])
        _expect = blender_to_three(tj_kin[nm] + t_fit[nm])
        # tolerance 1e-5 m (0.01mm): bones_out rounds p/q to 6 decimals, so
        # the round-trip inherits ~1e-6 m of rounding, not a real mismatch.
        assert np.linalg.norm(_pw[nm] - _expect) < 1e-5, \
            f'f{fno} {nm} round-trip world mismatch: {_pw[nm]} vs {_expect}'
    xr = xpbd_rows[fno]
    out_frames[str(fno)] = {
        'bones': bones_out,
        'minClearBeforeMm': xr['minClearBeforeMm'], 'minClearAfterMm': xr['minClearAfterMm'],
        'contacts': xr['contacts'], 'tipCorrectionMm': xr['tipCorrectionMm'],
        'tipDispMm': xr['tipDispMm'], 'tipDispMagMm': xr['tipDispMagMm'],
        'widthFreeMm': xr['widthFreeMm'], 'volDriftVsBindPct': xr['volDriftVsBindPct'],
        'volDriftVsSeedPct': xr['volDriftVsSeedPct'], 'hydroScaleMean': xr['hydroScaleMean'],
        'widthSeedMm': xr['widthSeedMm'],
        'fitResidualMaxMm': round(float(resid.max()), 4),
        'fitResidualMeanMm': round(float(resid.mean()), 4),
        'corrMaxMm': round(float(corr.max()), 4),
        'corrMeanMm': round(float(corr.mean()), 4),
        'minFitClearMm': round(float(dmin * 1000), 4),
        'minFitClearSlot': dmin_slot,
        'minFitClearTeeth': dmin_which,
        'scales': scales_out,
        'widthRatio': {nm: round(float(ratio[nm]), 4) for nm in FIT_BONES},
        'widthRatioRaw': {nm: (round(float(ratio_raw[nm]), 4) if ratio_raw[nm] is not None else None) for nm in FIT_BONES},
    }
    if fno in (0, 19, 142, 180):
        print(f"  f{fno}: fitRes max {resid.max():.3f} mean {resid.mean():.3f} mm | "
              f"corr max {corr.max():.2f} mean {corr.mean():.2f} mm | "
              f"tipDisp {xr['tipDispMagMm']:.1f} mm | "
              f"widthRatio { {nm: round(ratio[nm], 3) for nm in FIT_BONES} }")
        # where is the residual? top-5 worst slots + their rest position
        # (tip = large -y / low z in Blender bind; root = near jaw)
        _w = np.argsort(-resid)[:5]
        print(f"    worst residual slots: {[(int(valid_idx[i]), round(float(resid[i]), 1)) for i in _w]}")
        print(f"    worst slots rest pos (Blender mm): "
              f"{[(int(valid_idx[i]), [round(float(v * 1000), 1) for v in pos_rest_B[valid_idx[i]]]) for i in _w]}")
        print(f"    fitClear {dmin * 1000:.3f} mm ({dmin_which}, slot {dmin_slot})")

out = {'frames': out_frames,
       'meta': {'nFrames': 216,
                'fitResidualMaxMm': round(float(max(res_max_all)), 4),
                'fitResidualMeanMm': round(float(np.mean(res_mean_all)), 4),
                'corrMaxMm': round(float(max(corr_max_all)), 4),
                'note': 'Translations fitted (least squares, rotations kinematic) to the LIVE XPBD '
                        'tet-tongue skinned surface; p/q are parent-local THREE.js space for '
                        'tongue_step.js. Rotations stay kinematic by design. 13/143 surface '
                        'slots have no snapped tet nodes (skinTongue (0,0,0)) and are masked '
                        'out of the fit; fit uses the 130 snapped slots. FIX (C, Lane B): '
                        'per-frame per-bone transverse scales (local, X/Z) measured from the '
                        'solved tet (RMS transverse radius solved/rest per bone group); '
                        'widthRatio is the world ratio at each station.'}}
json.dump(out, open(OUT, 'w'), indent=1)
print(f'\n== fit done: 216 frames -> {OUT} ==')
print('fit residual max over all frames: %.4f mm' % max(res_max_all))
print('fit residual mean over all frames: %.4f mm' % float(np.mean(res_mean_all)))
print('frames with residual max > 1mm:', sum(1 for v in res_max_all if v > 1.0))
print('frames with residual max > 0.5mm:', sum(1 for v in res_max_all if v > 0.5))
print('XPBD-vs-kinematic correction max over all frames: %.3f mm' % max(corr_max_all))
print('== fitted-mesh clearance vs real teeth (exact closest-point) ==')
print('min fitted clearance overall: %.3f mm (0 = touching; <0 = INTERPENETRATION)' % min(fit_clear_all))
print('frames with fitted clearance < 1.5mm:', sum(1 for v in fit_clear_all if v < 1.5))
print('frames with fitted clearance < 0.5mm:', sum(1 for v in fit_clear_all if v < 0.5))
print('frames with fitted clearance < 0mm (CLIPPING):', sum(1 for v in fit_clear_all if v < 0.0))
# FIX (C) gate summary: mean world width ratio at rest (tongueOut < 0.1)
# vs full protrusion (tongueOut > 0.9) — the rendered thinning measure.
_rest_f = [f for f in range(216) if xpbd_rows[f]['tongueOut'] < 0.1]
_ext_f = [f for f in range(216) if xpbd_rows[f]['tongueOut'] > 0.9]
print('== width ratio (solved/rest transverse RMS, per bone) ==')
for nm in FIT_BONES:
    _r0 = np.mean([ratio_by_frame[f][nm] for f in _rest_f]) if _rest_f else float('nan')
    _r1 = np.mean([ratio_by_frame[f][nm] for f in _ext_f]) if _ext_f else float('nan')
    print(f'  {nm}: rest { _r0:.3f} (n={len(_rest_f)}) -> full protrusion {_r1:.3f} (n={len(_ext_f)}) = {(_r1 - 1) * 100:+.1f}%')
print('  (target ~29% thinning at full protrusion: ratio ~0.71)')
