# LANE 3 (Honeybebou new-model) — kinematic eval of the honey clip (clip.json, 216f)
# Rebuilt 2026-11-18 after the ~01:37 UTC VM reboot wiped /tmp (original eval_honey.py
# lost; this is a faithful re-adaptation of the hook lane's validated eval_tongue.py).
# Differences vs the hook version: honey clip.json (216 frames, cfg jawRad 0.65),
# ALL frames evaluated (no tongueOut threshold — the XPBD runner needs bone matrices
# for every frame 0..215, including retracted ones), nodes resolved BY NAME (no
# hardcoded indices), outputs are the CANONICAL copies in the lane workdir.
# Frame: head-rest (bind) space. Head rotation is common-mode (see hook eval header).
import struct, json, math
import numpy as np

WORK = '/home/hatch/workspace/_honeybebou-newmodel-20261117/tongue'
GLB = '/home/hatch/workspace/_mouth-tongue-physics-20261109/work/harness_lite/Adri_small.glb'
CLIP = '/home/hatch/workspace/_honeybebou-face-20261117/render/hook-www/clip.json'
PROBES = '/home/hatch/workspace/_ceiling-100-20261116/build/w10-fsmp/adri-teeth-sdf-probes.json'
ANCHORS = '/home/hatch/workspace/_ceiling-100-20261116/build/w10-fsmp/tongue-anchors.json'
MOUTH = '/home/hatch/workspace/_hook-fsmp-test-20261117/tongue/w8w9/adri-mouth.json'

# ---------- quaternion helpers (xyzw, Hamilton) ----------
def qmul(a, b):
    ax, ay, az, aw = a; bx, by, bz, bw = b
    return np.array([aw*bx + ax*bw + ay*bz - az*by,
                     aw*by - ax*bz + ay*bw + az*bx,
                     aw*bz + ax*by - ay*bx + az*bw,
                     aw*bw - ax*bx - ay*by - az*bz])
def qconj(q):
    return np.array([-q[0], -q[1], -q[2], q[3]])
def qrot(q, v):
    qv = np.array([q[0], q[1], q[2]]); s = q[3]
    c1 = np.cross(qv, v)
    t = c1 + s * v
    c2 = np.cross(qv, t)
    return v + 2 * c2
def qaxis(ax, ang):
    ax = np.asarray(ax, float); n = np.linalg.norm(ax)
    if n < 1e-12: return np.array([0., 0., 0., 1.])
    ax = ax / n; h = ang / 2
    return np.array([ax[0]*math.sin(h), ax[1]*math.sin(h), ax[2]*math.sin(h), math.cos(h)])
def qmat(q):
    x, y, z, w = q
    return np.array([
        [1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)],
        [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)],
        [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])

# ---------- GLB parse ----------
with open(GLB, 'rb') as f:
    magic, ver, length = struct.unpack('<III', f.read(12))
    clen, ctype = struct.unpack('<II', f.read(8))
    js = json.loads(f.read(clen))
nodes = js['nodes']
parent = {}
for i, n in enumerate(nodes):
    for c in n.get('children', []):
        parent[c] = i
name2idx = {}
for i, n in enumerate(nodes):
    name2idx.setdefault(n.get('name', ''), i)
rest_T, rest_Q = {}, {}
for i, n in enumerate(nodes):
    rest_T[i] = np.array(n.get('translation', [0., 0., 0.]), float)
    # Normalise on load: glTF rotations are float32, so "unit" quats carry
    # ~1e-7 norm error; chaining them without normalising drifts the rest
    # world quats off unit (and trips the self-test below). three.js/Blender
    # normalise on load too; the change is ~1e-7 relative (sub-micron).
    _q = np.array(n.get('rotation', [0., 0., 0., 1.]), float)
    _n = np.linalg.norm(_q)
    rest_Q[i] = _q / _n if _n > 0 else np.array([0., 0., 0., 1.])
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
# here: z-component read az*bx instead of az*bw). The identity test catches
# that typo: with az*bx, qmul(q, conj(q)) has z = -wz-xz instead of 0.
_qt = np.array([0.2, -0.3, 0.5, 0.8]); _qt = _qt / np.linalg.norm(_qt)
assert abs(np.linalg.norm(qmul(_qt, _qt)) - 1.0) < 1e-12, 'qmul does not preserve unit norm'
assert np.allclose(qmul(_qt, qconj(_qt)), [0, 0, 0, 1], atol=1e-12), 'qmul(q, conj(q)) != identity'
for _i in range(len(nodes)):
    assert abs(np.linalg.norm(rest_WQ[_i]) - 1.0) < 1e-6, f'rest world quat {_i} not unit'
print('== qmul self-test PASS (norm + q*conj(q)=identity, all rest quats unit) ==')

TONGUE = ['tongue01', 'tongue02', 'tongue03', 'tongue04']
CHAIN_NAMES = ['Adri Rig', 'root', 'DEF-spine', 'DEF-spine.001', 'DEF-spine.002', 'DEF-spine.003',
               'DEF-spine.004', 'DEF-spine.005', 'DEF-spine.006', 'DEF-spine.007',
               'lowerJaw', 'lowerTeeth', 'tongue01', 'tongue02', 'tongue03', 'tongue04']
CHAIN = [name2idx[nm] for nm in CHAIN_NAMES]  # resolved by name; validates hierarchy
assert [nodes[i].get('name') for i in CHAIN] == CHAIN_NAMES
# parent world quat inverse (rest[n].pq) for TW drivers
PQ = {}
for nm in TONGUE + ['ik_tongue01', 'ik_tongue02', 'ik_tongue03', 'ik_tongue04', 'tongue_root', 'lowerJaw']:
    idx = name2idx[nm]
    p = parent[idx]
    PQ[nm] = qconj(rest_WQ[p])
# rest world positions vs W10 anchors (validation)
anchors = json.load(open(ANCHORS))
print('== rest world pos vs tongue-anchors.json (mm err) ==')
for nm in TONGUE + ['lowerJaw', 'ik_tongue01', 'ik_tongue02', 'ik_tongue03', 'ik_tongue04']:
    idx = name2idx[nm]
    got = rest_WP[idx]
    want = np.array(anchors['bones'][nm]['three'])
    print(f'  {nm}: err {np.linalg.norm(got-want)*1000:.4f} mm  got {np.round(got,6)}')

# ---------- W10 SDF sampler (faithful port of loadTeethSdf) ----------
probes = json.load(open(PROBES))['probes']
xs = sorted(set(p['p'][0] for p in probes)); ys = sorted(set(p['p'][1] for p in probes)); zs = sorted(set(p['p'][2] for p in probes))
nx, ny, nz = len(xs), len(ys), len(zs)
vals = np.zeros((nx, ny, nz))
for p in probes:
    vals[xs.index(p['p'][0]), ys.index(p['p'][1]), zs.index(p['p'][2])] = p['sdf_m']
def cell(p, axis, n):
    a, b = axis[0], axis[-1]
    c = min(max(p, a), b)
    i = 0
    while i < n - 2 and c > axis[i+1]:
        i += 1
    span = axis[i+1] - axis[i]
    return i, (c - axis[i]) / span if span > 1e-12 else 0
def sdf_sample(p):
    ix, fx = cell(p[0], xs, nx); iy, fy = cell(p[1], ys, ny); iz, fz = cell(p[2], zs, nz)
    def at(a, b, c): return vals[a, b, c]
    c00 = at(ix,iy,iz)*(1-fx)+at(ix+1,iy,iz)*fx
    c01 = at(ix,iy,iz+1)*(1-fx)+at(ix+1,iy,iz+1)*fx
    c10 = at(ix,iy+1,iz)*(1-fx)+at(ix+1,iy+1,iz)*fx
    c11 = at(ix,iy+1,iz+1)*(1-fx)+at(ix+1,iy+1,iz+1)*fx
    c0 = c00*(1-fy)+c10*fy; c1 = c01*(1-fy)+c11*fy
    return c0*(1-fz)+c1*fz
def sdf_grad(p):
    g = [0., 0., 0.]
    for a, axis in enumerate([xs, ys, zs]):
        i, _ = cell(p[a], axis, len(axis))
        pp = list(p); pm = list(p)
        pp[a] = axis[i+1]; pm[a] = axis[i]
        dh = pp[a]-pm[a]
        g[a] = (sdf_sample(pp)-sdf_sample(pm))/dh if dh > 1e-9 else 0
    return np.array(g)
def three_to_blender(p): return np.array([p[0], -p[2], p[1]])
def blender_to_three(p): return np.array([p[0], p[2], -p[1]])

RADII = {nm: anchors['bones'][nm]['radius'] for nm in TONGUE}
print('== rest SDF per tongue bone (mm) ==')
rest_sdf = {}
for nm in TONGUE:
    s = sdf_sample(three_to_blender(rest_WP[name2idx[nm]]))
    rest_sdf[nm] = s
    print(f'  {nm}: sdf {s*1000:.2f} mm  radius {RADII[nm]*1000:.2f} mm  clearance {s*1000-RADII[nm]*1000:.2f} mm')

# ---------- W8 lip capsules (port of buildLipCapsules, Blender bind space) ----------
mouth = json.load(open(MOUTH))
lips = np.array(mouth['lips_bind']['verts'])
zmin, zmax = lips[:, 2].min(), lips[:, 2].max(); zmid = (zmin+zmax)/2
def lip_chain(half):
    vs = lips[lips[:, 2] <= zmid] if half == 'lower' else lips[lips[:, 2] > zmid]
    left = vs[np.argmin(vs[:, 0])]; right = vs[np.argmax(vs[:, 0])]; front = vs[np.argmin(vs[:, 1])]
    return [(left, front), (front, right)]
LIP_CAPS = [('lower', a, b) for a, b in lip_chain('lower')] + [('upper', a, b) for a, b in lip_chain('upper')]
print('== lip capsules (Blender m) ==')
for half, a, b in LIP_CAPS:
    print(f'  {half}: {np.round(a,4)} -> {np.round(b,4)}  r=2.5mm')
def seg_dist(p, a, b):
    ab = b - a; ab2 = np.dot(ab, ab) or 1e-12
    t = max(0., min(1., np.dot(p-a, ab)/ab2))
    q = a + ab*t
    return np.linalg.norm(p-q), q

# ---------- exact teeth triangles ----------
up = mouth['teeth_upper_bind']; lo = mouth['teeth_lower_jaw_local']
up_verts = np.array(up['verts']); up_tris = np.array(up['tris'])
lo_verts = np.array(lo['verts']); lo_tris = np.array(lo['tris'])
J = np.array(mouth['lowerJaw_matrix_local'])  # jaw-local -> bind
lo_bind_rest = (J[:3, :3] @ lo_verts.T).T + J[:3, 3]
def closest_pt_tri(P, A, B, C):
    AB = B - A; AC = C - A; AP = P - A
    d1 = np.einsum('ij,ij->i', AB, AP); d2 = np.einsum('ij,ij->i', AC, AP)
    dist2 = np.full(len(A), np.inf)
    N = len(A)
    Q = np.zeros((N, 3))
    mA = (d1 <= 0) & (d2 <= 0)
    Q[mA] = A[mA]
    BP = P - B
    d3 = np.einsum('ij,ij->i', AB, BP); d4 = np.einsum('ij,ij->i', AC, BP)
    mB = (d3 >= 0) & (d4 <= d3)
    Q[mB] = B[mB]
    CP = P - C
    d5 = np.einsum('ij,ij->i', AB, CP); d6 = np.einsum('ij,ij->i', AC, CP)
    mC = (d6 >= 0) & (d5 <= d6)
    Q[mC] = C[mC]
    vc = d1*d4 - d3*d2
    mAB = (~mA & ~mB & ~mC) & (vc <= 0) & (d1 >= 0) & (d3 <= 0)
    v = np.clip(d1[mAB] / (d1[mAB]-d3[mAB]), 0, 1)
    Q[mAB] = A[mAB] + v[:, None]*AB[mAB]
    vb = d5*d2 - d1*d6
    mAC = (~mA & ~mB & ~mC & ~mAB) & (vb <= 0) & (d2 >= 0) & (d6 <= 0)
    w = np.clip(d2[mAC] / (d2[mAC]-d6[mAC]), 0, 1)
    Q[mAC] = A[mAC] + w[:, None]*AC[mAC]
    va = d3*d6 - d5*d4
    mBC = (~mA & ~mB & ~mC & ~mAB & ~mAC) & (va <= 0) & ((d4-d3) >= 0) & ((d5-d6) >= 0)
    w2 = np.clip((d4[mBC]-d3[mBC]) / ((d4[mBC]-d3[mBC]) + (d5[mBC]-d6[mBC])), 0, 1)
    Q[mBC] = B[mBC] + w2[:, None]*(C[mBC]-B[mBC])
    mF = ~(mA | mB | mC | mAB | mAC | mBC)
    denom = 1.0 / (va[mF] + vb[mF] + vc[mF])
    v3 = vb[mF]*denom; w3 = vc[mF]*denom
    Q[mF] = A[mF] + v3[:, None]*AB[mF] + w3[:, None]*AC[mF]
    d = np.linalg.norm(P - Q, axis=1)
    return d.min()
def exact_teeth_dist(p_blender, lo_verts_frame):
    du = closest_pt_tri(p_blender, up_verts[up_tris[:, 0]], up_verts[up_tris[:, 1]], up_verts[up_tris[:, 2]])
    dl = closest_pt_tri(p_blender, lo_verts_frame[lo_tris[:, 0]], lo_verts_frame[lo_tris[:, 1]], lo_verts_frame[lo_tris[:, 2]])
    return du, dl

# ---------- v3 driver replication ----------
clip = json.load(open(CLIP))
JAWRAD = clip['cfg']['jawRad']
print('== clip jawRad (from cfg):', JAWRAD, '; frames:', len(clip['frames']), '==')
TSEG = TONGUE
def apply_frame_drivers(ch, tx_phase):
    """Returns (posAcc, quatAcc) replicating __applyFrame driver pass.
    posAcc: name -> local-frame translation delta; quatAcc: name -> quat (post-multiplied)."""
    posAcc = {}; quatAcc = {}
    def T(n, x, y, z):
        if n not in posAcc: posAcc[n] = np.zeros(3)
        posAcc[n] += np.array([x, y, z])
    def TW(n, wx, wy, wz):
        if n not in posAcc: posAcc[n] = np.zeros(3)
        posAcc[n] += qrot(PQ[n], np.array([wx, wy, wz]))
    def R(n, ax, ang):
        q = qaxis(ax, ang)
        quatAcc[n] = q if n not in quatAcc else qmul(quatAcc[n], q)
    def RX(n, a): R(n, [1, 0, 0], a)
    def RY(n, a): R(n, [0, 1, 0], a)
    def RZ(n, a): R(n, [0, 0, 1], a)
    for k, w in ch.items():
        is_tx = k.startswith('tx')
        if is_tx:
            if abs(w) <= 0.001: continue
        else:
            if w <= 0.001: continue
        if k == 'txTonguePhase':
            tx_phase = w
        elif k == 'jawOpen':
            RX('lowerJaw', JAWRAD*w)
        elif k == 'jawForward':
            T('lowerJaw', 0, 0, 0.012*w); RX('lowerJaw', 0.05*w)
        elif k == 'jawLeft':
            RY('lowerJaw', 0.16*w)
        elif k == 'jawRight':
            RY('lowerJaw', -0.16*w)
        elif k == 'mouthClose':
            RX('lowerJaw', -0.06*w)
        elif k == 'tongueOut':
            seg = [(f'tongue0{i+1}', z) for i, z in enumerate([0.014, 0.022, 0.030, 0.038])]
            for n, z in seg:
                TW(n, 0, -0.004*w, z*w); TW('ik_'+n, 0, -0.004*w, z*w)
            TW('tongue_root', 0, 0, 0.008*w)
        elif k == 'txTongueLateral':
            g = [0.004, 0.010, 0.018, 0.028]
            for kk, n in enumerate(TSEG):
                TW(n, g[kk]*w, 0, 0); TW('ik_'+n, g[kk]*w, 0, 0)
            TW('tongue_root', 0.002*w, 0, 0)
        elif k == 'txTongueCurl':
            g = [0.06, 0.10, 0.16, 0.24]
            for kk, n in enumerate(TSEG):
                RX(n, g[kk]*w); RX('ik_'+n, g[kk]*w)
        elif k == 'txTongueRoll':
            g = [0.05, 0.09, 0.13, 0.17]
            for kk, n in enumerate(TSEG):
                RZ(n, g[kk]*w); RZ('ik_'+n, g[kk]*w)
        elif k == 'txTongueSway':
            ph = tx_phase*math.pi*2; amp = 0.012*w; camp = 0.05*w
            for kk, n in enumerate(TSEG):
                s = math.sin(ph-kk*0.9)
                TW(n, amp*s, 0, 0); TW('ik_'+n, amp*s, 0, 0)
                RX(n, camp*math.sin(ph-kk*0.9-1.2)); RX('ik_'+n, camp*math.sin(ph-kk*0.9-1.2))
        # all other channels do not move the tongue chain / lowerJaw
    return posAcc, quatAcc, tx_phase

# Nodes needed: full chain + ik chain + tongue_root + ALL their ancestors
# (pose_chain walks parents, so every ancestor must be in the set).
NEED_NAMES = CHAIN_NAMES + ['ik_tongue01', 'ik_tongue02', 'ik_tongue03', 'ik_tongue04', 'tongue_root']
NEED_IDX = set()
for nm in NEED_NAMES:
    i = name2idx[nm]
    while i is not None:
        NEED_IDX.add(i)
        i = parent.get(i)
NODES = sorted(NEED_IDX)

def pose_chain(posAcc, quatAcc):
    """World positions (three, rest frame) + world matrices for the tongue chain,
    ik chain, lowerJaw/lowerTeeth. Returns (pos, mats, jawB) where mats maps
    bone name -> (R 3x3 three-space, p three), jawB = (R_delta_blender,
    pivot_blender, jaw_wp_blender) for the exact lower-teeth/lip transform."""
    local = {}
    for idx in NODES:
        nm = nodes[idx].get('name', '')
        p = rest_T[idx].copy(); q = rest_Q[idx].copy()
        if nm in posAcc: p = p + posAcc[nm]
        if nm in quatAcc: q = qmul(q, quatAcc[nm])
        local[idx] = (p, q)
    wp = {}; wq = {}
    def pose_world(idx):
        # Memoized recursion: a node's world transform needs its parent FIRST.
        # (An iterative loop over sorted indices breaks this — a child can sort
        # before its parent and get treated as a root. That bug produced
        # jawDropMm ~-1668mm in the first rebuild run; recursion fixes it.)
        if idx in wp: return wp[idx], wq[idx]
        p, q = local[idx]
        par = parent.get(idx)
        if par is None or par not in local:
            wp[idx], wq[idx] = p, q
        else:
            pp, pq = pose_world(par)
            wp[idx] = pp + qrot(pq, p)
            wq[idx] = qmul(pq, q)
        return wp[idx], wq[idx]
    for idx in NODES:
        pose_world(idx)
    mats = {}
    for idx in NODES:
        nm = nodes[idx].get('name', '')
        mats[nm] = (qmat(wq[idx]), wp[idx])
    jw = name2idx['lowerJaw']
    jaw_R, jaw_wp = mats['lowerJaw']
    rest_R = qmat(rest_WQ[jw]); rjp = rest_WP[jw]
    R_delta = jaw_R @ rest_R.T
    C = np.array([[1., 0., 0.], [0., 0., -1.], [0., 1., 0.]])  # three -> Blender rotation
    R_delta_B = C @ R_delta @ C.T
    jawB = (R_delta_B, three_to_blender(rjp), three_to_blender(jaw_wp))
    pos = {nm: wp[name2idx[nm]] for nm in TONGUE}
    pos.update({nm: wp[name2idx[nm]] for nm in ['ik_tongue01', 'ik_tongue02', 'ik_tongue03', 'ik_tongue04']})
    return pos, mats, jawB

# ---------- run eval over ALL 216 frames ----------
frames = clip['frames']
for pos, f in enumerate(frames):
    assert f['i'] == pos, f"clip.frames[{pos}]['i'] == {f['i']} — runner assumes positional indexing"
tx_phase = 0.0
rows = []
bone_mats_out = {'rest': {}, 'frames': {}}
for nm in TONGUE + ['ik_tongue01', 'ik_tongue02', 'ik_tongue03', 'ik_tongue04', 'lowerJaw', 'lowerTeeth']:
    idx = name2idx[nm]
    bone_mats_out['rest'][nm] = {'pThree': [float(v) for v in rest_WP[idx]],
                                 'pBlender': [float(v) for v in three_to_blender(rest_WP[idx])],
                                 'RThree': [[float(v) for v in r] for r in qmat(rest_WQ[idx])]}
LIP_R = 0.0025
for f in frames:
    ch = f['ch']
    posAcc, quatAcc, tx_phase = apply_frame_drivers(ch, tx_phase)
    pos, mats, (R_delta_B, pivot_B, jaw_wp_B) = pose_chain(posAcc, quatAcc)
    t_delta_B = jaw_wp_B - R_delta_B @ pivot_B
    lo_frame = (R_delta_B @ lo_bind_rest.T).T + t_delta_B
    lip_caps_frame = []
    for half, a, b in LIP_CAPS:
        if half == 'lower':
            a2 = jaw_wp_B + R_delta_B @ (a - pivot_B)
            b2 = jaw_wp_B + R_delta_B @ (b - pivot_B)
        else:
            a2, b2 = a, b
        lip_caps_frame.append((half, a2, b2))
    jaw_angle = math.acos(max(-1.0, min(1.0, (np.trace(R_delta_B) - 1) / 2)))
    row = {'frame': f['i'], 'tongueOut': ch.get('tongueOut', 0), 'txTongueCurl': ch.get('txTongueCurl', 0),
           'txTongueLateral': ch.get('txTongueLateral', 0), 'txTongueRoll': ch.get('txTongueRoll', 0),
           'txTongueSway': ch.get('txTongueSway', 0), 'jawOpen': ch.get('jawOpen', 0),
           'jawLeft': ch.get('jawLeft', 0), 'jawAngleRad': round(float(jaw_angle), 4),
           'jawDropMm': round(float((lo_frame[:, 2].min() - lo_bind_rest[:, 2].min())*1000), 3),
           'bones': {}}
    # export per-frame bone delta matrices in BLENDER space (for the Node XPBD seeding)
    C = np.array([[1., 0., 0.], [0., 0., -1.], [0., 1., 0.]])
    bm = {}
    for nm in TONGUE + ['ik_tongue01', 'ik_tongue02', 'ik_tongue03', 'ik_tongue04', 'lowerJaw', 'lowerTeeth']:
        Rf, pf = mats[nm]
        Rr = qmat(rest_WQ[name2idx[nm]]); pr = rest_WP[name2idx[nm]]
        Rd = Rf @ Rr.T
        RdB = C @ Rd @ C.T
        pfB = three_to_blender(pf); prB = three_to_blender(pr)
        tB = pfB - RdB @ prB
        bm[nm] = {'R': [[round(float(v), 6) for v in r] for r in RdB],
                  't': [round(float(v), 6) for v in tB],
                  'pBlender': [round(float(v), 6) for v in pfB]}
    bm['jawAngleRad'] = round(float(jaw_angle), 4)
    bone_mats_out['frames'][str(f['i'])] = bm
    for nm in list(TONGUE) + ['ik_tongue01', 'ik_tongue02', 'ik_tongue03', 'ik_tongue04']:
        p3 = pos[nm]
        pB = three_to_blender(p3)
        s = sdf_sample(pB)
        in_grid = bool(xs[0] <= pB[0] <= xs[-1] and ys[0] <= pB[1] <= ys[-1] and zs[0] <= pB[2] <= zs[-1])
        pen = max(0.0, rest_sdf[nm]-s) if (nm in rest_sdf and in_grid) else 0.0
        delta = np.zeros(3); sp = s
        if pen > 0:
            gB = sdf_grad(pB); gl = np.linalg.norm(gB)
            nB = gB/gl if gl > 1e-9 else np.array([0., 0., 1.])
            n3 = np.array([nB[0], nB[2], -nB[1]])
            delta = n3*pen
            sp = sdf_sample(three_to_blender(p3 + delta))
        lip_clear = {}
        for half, a, b in lip_caps_frame:
            d, _ = seg_dist(pB, a, b)
            clr = d - (LIP_R + RADII[nm.replace('ik_', '')])
            lip_clear[half] = min(lip_clear.get(half, 1e9), clr)
        du, dl = exact_teeth_dist(pB, lo_frame)
        dmin = min(du, dl)
        surf_clear = dmin - RADII[nm.replace('ik_', '')]
        row['bones'][nm] = {
            'posThree': [round(float(v), 6) for v in p3],
            'posBlender': [round(float(v), 6) for v in pB],
            'inGrid': in_grid,
            'sdfMm': round(float(s*1000), 3),
            'penMm': round(float(pen*1000), 3),
            'probeProjDeltaMm': round(float(np.linalg.norm(delta)*1000), 3),
            'sdfAfterProbeProjMm': round(float(sp*1000), 3),
            'lipClearUpperMm': round(float(lip_clear['upper']*1000), 3),
            'lipClearLowerMm': round(float(lip_clear['lower']*1000), 3),
            'exactUpperDistMm': round(float(du*1000), 3),
            'exactLowerDistMm': round(float(dl*1000), 3),
            'exactSurfClearMm': round(float(surf_clear*1000), 3),
            'exactProjDeltaMm': round(float(max(0.0, -surf_clear)*1000), 3),
        }
    main = TONGUE
    sdf_min = min(row['bones'][nm]['sdfMm'] for nm in main)
    pen_max = max(row['bones'][nm]['penMm'] for nm in main)
    coll = sum(1 for nm in main if row['bones'][nm]['penMm'] > 0)
    ex_min = min(row['bones'][nm]['exactSurfClearMm'] for nm in main)
    ex_min_all = min(row['bones'][nm]['exactSurfClearMm'] for nm in row['bones'])
    lip_u = min(row['bones'][nm]['lipClearUpperMm'] for nm in main)
    lip_l = min(row['bones'][nm]['lipClearLowerMm'] for nm in main)
    lip_u_all = min(row['bones'][nm]['lipClearUpperMm'] for nm in row['bones'])
    lip_l_all = min(row['bones'][nm]['lipClearLowerMm'] for nm in row['bones'])
    proj_exact = max(row['bones'][nm]['exactProjDeltaMm'] for nm in main)
    n_grid = sum(1 for nm in main if row['bones'][nm]['inGrid'])
    row.update({'collisions': coll, 'minSdfMm': round(sdf_min, 3), 'maxPenetrationMm': round(pen_max, 3),
                'minExactSurfClearMm': round(ex_min, 3), 'minExactSurfClearAllMm': round(ex_min_all, 3),
                'minLipClearUpperMm': round(lip_u, 3), 'minLipClearLowerMm': round(lip_l, 3),
                'minLipClearUpperAllMm': round(lip_u_all, 3), 'minLipClearLowerAllMm': round(lip_l_all, 3),
                'projectionDeltaMm': round(proj_exact, 3),
                'probeProjDeltaMm': round(max(row['bones'][nm]['probeProjDeltaMm'] for nm in main), 3),
                'inGridBones': n_grid, 'sdfValid': bool(n_grid == 4),
                'kinematicWouldClip': bool(ex_min < 0 or pen_max > 0)})
    rows.append(row)

out = {'clip': 'clip.json honeybebou (216 frames @ 30fps)', 'jawRad': JAWRAD,
       'nFrames': len(rows),
       'sdf': 'W10 loadTeethSdf port (120 probes, trilinear, bind pose); pen = max(0, sdf_rest - sdf) only when bone is inside the probe box; OUT-OF-BOX reads are clamped edge values and are NOT valid penetrations',
       'exact': 'closest-point distance to real teeth triangles (upper static bind; lower rotated by per-frame jaw delta, Blender space); surfClear = dist - bone radius; lip capsules W8 buildLipCapsules, lower jaw-rotated',
       'frames': rows}
json.dump(out, open(f'{WORK}/tongue_eval_honey.json', 'w'), indent=1)
json.dump(bone_mats_out, open(f'{WORK}/bone_matrices_honey.json', 'w'), indent=1)
print(f'\n== evaluated {len(rows)} frames (all) ==')
print('jawDropMm range:', round(min(r['jawDropMm'] for r in rows), 2), '..', round(max(r['jawDropMm'] for r in rows), 2))
print('frames with sdfValid (all 4 bones in probe box):', sum(1 for r in rows if r['sdfValid']), '/', len(rows))
print('frames with in-grid pen>0:', sum(1 for r in rows if r['collisions'] > 0))
print('frames kinematicWouldClip (exact<0 or in-grid pen>0):', sum(1 for r in rows if r['kinematicWouldClip']))
print('min exact surf clearance (tongue01-04):', min(r['minExactSurfClearMm'] for r in rows), 'mm')
print('min exact surf clearance (incl ik chain):', min(r['minExactSurfClearAllMm'] for r in rows), 'mm')
print('min lip clearance upper:', min(r['minLipClearUpperMm'] for r in rows), ' lower(jaw-rot):', min(r['minLipClearLowerMm'] for r in rows))
print('max exact projectionDeltaMm:', max(r['projectionDeltaMm'] for r in rows))
print('worst exact-clearance frames:', [(r['frame'], r['minExactSurfClearMm']) for r in sorted(rows, key=lambda r: r['minExactSurfClearMm'])[:5]])
print('worst in-grid pen frames:', [(r['frame'], r['maxPenetrationMm']) for r in sorted([x for x in rows if x['sdfValid']], key=lambda r: -r['maxPenetrationMm'])[:5]])
print('tongue02 worst exactSurfClearMm:', min(r['bones']['tongue02']['exactSurfClearMm'] for r in rows), 'mm')
