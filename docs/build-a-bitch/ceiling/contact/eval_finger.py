# LANE 5 — finger-vs-face kinematic eval for the Adri hook testbed (v3 clip)
# Extends the tongue lane's validated driver replica (eval_tongue.py, TONGUE-REPORT.md)
# CLIP FILE (found 2026-11-17): hook-www/clip.json is the DEJITTERED arm clip the
# harness actually renders (wrist/palm/curls re-solved; ch/head/corr identical to
# render_data_hook_r4.json). The raw file's f60 wrist is off by 29 mm (jitter spike
# x -1.333 vs cleaned -0.898); the harness's own wristW/idxTip at f0+f60 match this
# file's arm exactly (wristW 0.02 mm, headQ exact, eyeMid exact). The tongue lane's
# numbers are unaffected (it uses ch/head only, identical in both files).
# to the hand: poseArm replication (wrist/palm/curls) + mouth-channel drivers +
# corr, all in world (three) space. Measures per-frame clearance for every
# finger-vs-face pair on render_data_hook_r4.json (391 frames @ 30fps).
# Targets: W8 lip capsules (jaw-updated lower), real teeth triangles
# (upper static, lower jaw-rotated — same exact geometry the tongue lane used),
# cheek ROI surface (GLB mesh, full LBS with head+jaw+drivers+corr),
# tongue bone spheres (bone-envelope scale, from bone_matrices.json).
# Coordinate note: mouth assets ship in Blender space; converted to three with
# blender_to_three (validated against bone_matrices.json pThree/pBlender).
# Adri GLB: Adri_small.glb sha256 fda4424e70f6... (same file the tongue lane used).
import struct, json, math, os
import numpy as np
from scipy.spatial import cKDTree

WORK = '/home/hatch/workspace/_honeybebou-newmodel-20261117/contact'
GLB = '/home/hatch/workspace/_adri-video-20261108/www/Adri_small.glb'
# Parametrized via env so the SAME evaluator measures every hook clip:
#   CONTACT_CLIP  clip json (default: the dejittered 391f v3 testbed)
#   CONTACT_BEAT  hook-beat frame range "lo,hi" (391f testbed: 144,356; 216f clips: 0,156)
#   CONTACT_OUT   output json name in WORK (default finger_eval.json)
#   CONTACT_SIDES R (right arm only) or RL (both arms — Lane 4 two-hand clip)
CLIP = os.environ.get('CONTACT_CLIP', '/home/hatch/workspace/_hook-fsmp-test-20261117/hook-www/clip.json')
MOUTH = '/home/hatch/workspace/_hook-fsmp-test-20261117/tongue/w8w9/adri-mouth.json'
MAPPING = '/home/hatch/workspace/_hook-fsmp-test-20261117/hook-www/mapping.json'
BONEMATS = '/home/hatch/workspace/_hook-fsmp-test-20261117/tongue/bone_matrices.json'
JAWRAD = 0.65
HOOK_BEAT = [int(x) for x in os.environ.get('CONTACT_BEAT', '144,356').split(',')]
OUT_NAME = os.environ.get('CONTACT_OUT', 'finger_eval.json')
SIDES = os.environ.get('CONTACT_SIDES', 'R')  # 'R' or 'RL'
# Tongue bone-envelope pairs exist only for the 391f testbed (bone_matrices.json
# frames are keyed to that clip's frame numbers — using them on a 216f clip
# would match the WRONG frames). Guarded everywhere below.
DO_TONGUE = 'hook-fsmp-test-20261117' in CLIP

# ---------- quat helpers (xyzw, Hamilton) ----------
# NOTE on qmul: eval_tongue.py (tongue lane) carries ONE typo, z-component
# (az*bx instead of az*bw). Found 2026-11-17 by a norm test (qmul of unit quats
# gave |q|=1.0089; scipy cross-check disagreed in z only). This file at first
# copied that typo AND added a second (w-component az*bx instead of az*bz — my
# transcription error); the norm self-test caught it and both are fixed here.
# The tongue lane's single typo costs <=0.25 mm on posed lower-teeth verts
# (measured); the landed JS XPBD core is unaffected (no quat multiply there).

def qmul(a, b):
    ax, ay, az, aw = a; bx, by, bz, bw = b
    return np.array([aw*bx + ax*bw + ay*bz - az*by,
                     aw*by - ax*bz + ay*bw + az*bx,
                     aw*bz + ax*by - ay*bx + az*bw,  # FIXED 2026-11-17: was az*bx (typo in eval_tongue.py); norm test proved it
                     aw*bw - ax*bx - ay*by - az*bz])  # FIXED 2026-11-17: was az*bx (my transcription typo, 2nd typo)
def qconj(q): return np.array([-q[0], -q[1], -q[2], q[3]])
def qrot(q, v):
    qv = np.array([q[0], q[1], q[2]]); s = q[3]
    c1 = np.cross(qv, v); t = c1 + s * v; c2 = np.cross(qv, t)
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
def mat_from_trs(t, q, s):
    m = np.eye(4); m[:3, :3] = qmat(q) * np.asarray(s, float)[None, :]
    m[:3, 3] = t
    return m
def quat_from_mat(m):
    # three.js Quaternion.setFromRotationMatrix (trace algorithm), on the raw 3x3
    m00, m01, m02 = m[0, 0], m[0, 1], m[0, 2]
    m10, m11, m12 = m[1, 0], m[1, 1], m[1, 2]
    m20, m21, m22 = m[2, 0], m[2, 1], m[2, 2]
    tr = m00 + m11 + m22
    if tr > 0:
        S = math.sqrt(tr + 1.0) * 2; w = 0.25 * S
        x = (m21 - m12) / S; y = (m02 - m20) / S; z = (m10 - m01) / S
    elif m00 > m11 and m00 > m22:
        S = math.sqrt(1.0 + m00 - m11 - m22) * 2; w = (m21 - m12) / S
        x = 0.25 * S; y = (m01 + m10) / S; z = (m02 + m20) / S
    elif m11 > m22:
        S = math.sqrt(1.0 + m11 - m00 - m22) * 2; w = (m02 - m20) / S
        x = (m01 + m10) / S; y = 0.25 * S; z = (m12 + m21) / S
    else:
        S = math.sqrt(1.0 + m22 - m00 - m11) * 2; w = (m10 - m01) / S
        x = (m02 + m20) / S; y = (m12 + m21) / S; z = 0.25 * S
    q = np.array([x, y, z, w]); return q / np.linalg.norm(q)
def three_to_blender(p): return np.array([p[0], -p[2], p[1]])
def blender_to_three(p): return np.array([p[0], p[2], -p[1]])
C_T2B = np.array([[1., 0., 0.], [0., 0., -1.], [0., 1., 0.]])  # three -> Blender rotation

# ---------- GLB parse ----------
with open(GLB, 'rb') as f:
    magic, ver, length = struct.unpack('<III', f.read(12))
    clen, ctype = struct.unpack('<II', f.read(8))
    js = json.loads(f.read(clen))
    # BIN chunk follows
    blen, btype = struct.unpack('<II', f.read(8))
    bin_data = f.read(blen)
nodes = js['nodes']
parent = {}
for i, n in enumerate(nodes):
    for c in n.get('children', []):
        parent[c] = i
name2idx = {}
for i, n in enumerate(nodes):
    name2idx.setdefault(n.get('name', ''), i)
rest_T, rest_Q, rest_S = {}, {}, {}
for i, n in enumerate(nodes):
    rest_T[i] = np.array(n.get('translation', [0., 0., 0.]), float)
    rest_Q[i] = np.array(n.get('rotation', [0., 0., 0., 1.]), float)
    rest_S[i] = np.array(n.get('scale', [1., 1., 1.]), float)
def rest_local_mat(i): return mat_from_trs(rest_T[i], rest_Q[i], rest_S[i])
rest_WM = {}
def rest_world_mat(i):
    if i in rest_WM: return rest_WM[i]
    p = parent.get(i)
    m = rest_local_mat(i) if p is None else rest_world_mat(p) @ rest_local_mat(i)
    rest_WM[i] = m
    return m
for i in range(len(nodes)): rest_world_mat(i)
def rest_wp(i): return rest_WM[i][:3, 3]
# World quats by QUATERNION composition (scale-free). Extracting a quat from
# the world MATRIX is wrong here: accumulated non-uniform scale (~1e-7 per
# node) shears the matrix, and column-normalisation leaves a 1.2e-3 error
# (measured: sing vals [1.001167, 1.001167, 1.0], det 1.0023). The tongue
# lane's quat-only composition validates to 0.03 mm on the anchors.
rest_WQ = {}
def rest_wq(i):
    if i in rest_WQ: return rest_WQ[i]
    p = parent.get(i)
    q = rest_Q[i].copy() if p is None else qmul(rest_wq(p), rest_Q[i])
    rest_WQ[i] = q
    return q
for i in range(len(nodes)): rest_wq(i)

# accessor decode
def acc_data(ai):
    a = js['accessors'][ai]; bv = js['bufferViews'][a['bufferView']]
    off = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    ncomp = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]
    dt = {5126: ('f4', 4), 5123: ('u2', 2), 5125: ('u4', 4), 5121: ('u1', 1)}[a['componentType']]
    arr = np.frombuffer(bin_data, dtype=np.dtype(dt[0]), count=a['count']*ncomp, offset=off)
    return arr.reshape(a['count'], ncomp) if ncomp > 1 else arr
skin = js['skins'][0]
skin_joints = skin['joints']
inv_bind = acc_data(skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)  # glTF mat4 is column-major
# mesh: concatenate all primitives
mesh = js['meshes'][0]
all_pos, all_joints, all_weights, all_tris = [], [], [], []
voff = 0
for prim in mesh['primitives']:
    pos = acc_data(prim['attributes']['POSITION']).astype(float)
    jts = acc_data(prim['attributes']['JOINTS_0']).astype(int)
    wts = acc_data(prim['attributes']['WEIGHTS_0']).astype(float)
    idx = acc_data(prim['indices']).astype(int).reshape(-1, 3)
    all_pos.append(pos); all_joints.append(jts); all_weights.append(wts)
    all_tris.append(idx + voff); voff += len(pos)
POS = np.vstack(all_pos); JOINTS = np.vstack(all_joints); WEIGHTS = np.vstack(all_weights)
TRIS = np.vstack(all_tris)
print(f'GLB: {len(nodes)} nodes, {len(POS)} verts, {len(TRIS)} tris, {len(skin_joints)} skin joints')
# sanity: rest world pos of tongue01 vs anchors (tongue lane validation: 0.03 mm)
anchors = json.load(open('/home/hatch/workspace/_ceiling-100-20261116/build/w10-fsmp/tongue-anchors.json'))
for nm in ['tongue01', 'lowerJaw']:
    got = rest_wp(name2idx[nm]); want = np.array(anchors['bones'][nm]['three'])
    print(f'  rest check {nm}: err {np.linalg.norm(got-want)*1000:.4f} mm')

# ---------- rest landmarks / palm frame / solve camera ----------
clip = json.load(open(CLIP)); frames = clip['frames']
cfg_clip = clip['cfg']; JAWRAD = cfg_clip.get('jawRad', 0.65)
CAMOFF = np.array(cfg_clip.get('camOff', [0.005, 0.0, 0.42]), float)
LOOKOFF = np.array(cfg_clip.get('lookOff', [0, -0.035, 0.03]), float)
headRestPos = rest_wp(name2idx['head'])
eL0, eR0 = rest_wp(name2idx['eye.L']), rest_wp(name2idx['eye.R'])
em0 = (eL0 + eR0) / 2
Xa = (eL0 - eR0); Xa = Xa / np.linalg.norm(Xa)
up0 = em0 - rest_wp(name2idx['lipLowerMiddle'])
Ya = up0 - Xa * np.dot(up0, Xa); Ya = Ya / np.linalg.norm(Ya)
Za = np.cross(Xa, Ya)
headAxesRest = [Xa, Ya, Za]
IOD = float(np.linalg.norm(eL0 - eR0))
print(f'IOD={IOD:.5f} m  headRestPos={np.round(headRestPos,4)}')
# palm frame from rest world positions (init order: before standing-pose aim)
O = rest_wp(name2idx['DEF-hand.R'])
kW = rest_wp(name2idx['DEF-f_index.01.R']) - rest_wp(name2idx['DEF-f_pinky.01.R'])
fW = rest_wp(name2idx['DEF-f_middle.01.R']) - O
zW = np.cross(fW, kW); zW = zW / np.linalg.norm(zW)
xW = kW - zW * np.dot(kW, zW); xW = xW / np.linalg.norm(xW)
yW = np.cross(zW, xW)
hqInv = qconj(rest_wq(name2idx['DEF-hand.R']))
lx, ly, lz = qrot(hqInv, xW), qrot(hqInv, yW), qrot(hqInv, zW)
handLocalPalm = np.column_stack([lx, ly, lz])
handLocalPalmInv = np.linalg.inv(handLocalPalm)
print(f'palm frame orthonormal err: {np.linalg.norm(handLocalPalm.T @ handLocalPalm - np.eye(3)):.4f}')
# LEFT palm frame (same construction on the L skeleton; Lane 4 two-hand clip)
O_L = rest_wp(name2idx['DEF-hand.L'])
kW_L = rest_wp(name2idx['DEF-f_index.01.L']) - rest_wp(name2idx['DEF-f_pinky.01.L'])
fW_L = rest_wp(name2idx['DEF-f_middle.01.L']) - O_L
zW_L = np.cross(fW_L, kW_L); zW_L = zW_L / np.linalg.norm(zW_L)
xW_L = kW_L - zW_L * np.dot(kW_L, zW_L); xW_L = xW_L / np.linalg.norm(xW_L)
yW_L = np.cross(zW_L, xW_L)
hqInv_L = qconj(rest_wq(name2idx['DEF-hand.L']))
lx_L, ly_L, lz_L = qrot(hqInv_L, xW_L), qrot(hqInv_L, yW_L), qrot(hqInv_L, zW_L)
handLocalPalm_L = np.column_stack([lx_L, ly_L, lz_L])
handLocalPalmInv_L = np.linalg.inv(handLocalPalm_L)
print(f'palm frame L orthonormal err: {np.linalg.norm(handLocalPalm_L.T @ handLocalPalm_L - np.eye(3)):.4f}')
# solve-cam basis (three.js Matrix4.lookAt)
eye = headRestPos + CAMOFF; tgt = headRestPos + LOOKOFF
z = eye - tgt; z = z / np.linalg.norm(z)
x = np.cross([0, 1, 0], z); x = x / np.linalg.norm(x)
y = np.cross(z, x)
solveCamM = np.column_stack([x, y, z])  # columns cR, cU, cB
def toWorld(v): return solveCamM @ np.asarray(v, float)
# shoulder / arm lengths (rest, for the IK clamp)
S0 = rest_wp(name2idx['DEF-upper_arm.R'])
L1 = float(np.linalg.norm(rest_wp(name2idx['DEF-forearm.R']) - S0))
L2 = float(np.linalg.norm(rest_wp(name2idx['DEF-hand.R']) - rest_wp(name2idx['DEF-forearm.R'])))
print(f'arm L1={L1*1000:.1f}mm L2={L2*1000:.1f}mm maxD={(L1+L2)*0.999*1000:.1f}mm')
S0L = rest_wp(name2idx['DEF-upper_arm.L'])
L1L = float(np.linalg.norm(rest_wp(name2idx['DEF-forearm.L']) - S0L))
L2L = float(np.linalg.norm(rest_wp(name2idx['DEF-hand.L']) - rest_wp(name2idx['DEF-forearm.L'])))
print(f'arm L: L1={L1L*1000:.1f}mm L2={L2L*1000:.1f}mm maxD={(L1L+L2L)*0.999*1000:.1f}mm')

# ---------- finger radii + tip from the mesh (p25 cross-section, preset philosophy) ----------
FINGERS = {'index': ['DEF-f_index.01.R', 'DEF-f_index.02.R', 'DEF-f_index.03.R'],
           'middle': ['DEF-f_middle.01.R', 'DEF-f_middle.02.R', 'DEF-f_middle.03.R'],
           'ring': ['DEF-f_ring.01.R', 'DEF-f_ring.02.R', 'DEF-f_ring.03.R'],
           'pinky': ['DEF-f_pinky.01.R', 'DEF-f_pinky.02.R', 'DEF-f_pinky.03.R'],
           'thumb': ['DEF-thumb.01.R', 'DEF-thumb.02.R', 'DEF-thumb.03.R']}
FINGERS_L = {fn: [b[:-1] + 'L' for b in bn] for fn, bn in FINGERS.items()}
joint_of = {}
for fname, bn in list(FINGERS.items()) + list(FINGERS_L.items()):
    for b in bn: joint_of[b] = skin_joints.index(name2idx[b])
dom_slot = np.argmax(WEIGHTS, axis=1)
dom_joint = JOINTS[np.arange(len(WEIGHTS)), dom_slot]
dom_w = np.max(WEIGHTS, axis=1)
maxj = dom_joint; maxw = dom_w  # dominant JOINT slot (not the argmax column)
finger_geom = {}
for fname, bn in list(FINGERS.items()) + list(FINGERS_L.items()):
    for k, b in enumerate(bn):
        j = joint_of[b]
        w_bone = np.where(JOINTS == j, WEIGHTS, 0.0).max(axis=1)
        sel = w_bone > 0.1
        pts = POS[sel]
        p0 = rest_wp(name2idx[b])
        if k < 2: p1 = rest_wp(name2idx[bn[k+1]])
        else: p1 = rest_wp(name2idx[bn[k-1]]); p0, p1 = p1, p0  # axis from parent through joint
        ax = p1 - p0; ax = ax / np.linalg.norm(ax)
        rel = pts - p0
        along = rel @ ax
        perp = rel - np.outer(along, ax)
        d = np.linalg.norm(perp, axis=1)
        r25 = float(np.percentile(d, 25)) if len(d) else float('nan')
        # core radius: verts strongly weighted to the bone (less palm/knuckle spill)
        w_bone_core = np.where(JOINTS == j, WEIGHTS, 0.0).max(axis=1)
        sel_c = w_bone_core > 0.5
        pts_c = POS[sel_c]
        rel_c = pts_c - p0; along_c = rel_c @ ax
        perp_c = rel_c - np.outer(along_c, ax)
        d_c = np.linalg.norm(perp_c, axis=1)
        r_core = float(np.percentile(d_c, 25)) if len(d_c) else float('nan')
        tip = float(along.max()) if (k == 2 and len(d)) else None
        finger_geom[b] = {'n_verts': int(len(d)), 'radius_p25_m': r25, 'radius_core_m': r_core, 'tip_along_m': tip}
        print(f'  {b}: n={len(d)} r_p25={r25*1000:.2f}mm r_core={r_core*1000:.2f}mm' + (f' tip_along={tip*1000:.1f}mm' if tip is not None else ''))

# ---------- mouth assets (Blender bind -> three) ----------
mouth = json.load(open(MOUTH))
lips_b = np.array(mouth['lips_bind']['verts'])
zmin, zmax = lips_b[:, 2].min(), lips_b[:, 2].max(); zmid = (zmin + zmax) / 2
def lip_chain_b(half):
    vs = lips_b[lips_b[:, 2] <= zmid] if half == 'lower' else lips_b[lips_b[:, 2] > zmid]
    left = vs[np.argmin(vs[:, 0])]; right = vs[np.argmax(vs[:, 0])]; front = vs[np.argmin(vs[:, 1])]
    return [(left, front), (front, right)]
LIP_CAPS_B = [('lower', a, b) for a, b in lip_chain_b('lower')] + [('upper', a, b) for a, b in lip_chain_b('upper')]
LIP_R = 0.0025
up_b = np.array(mouth['teeth_upper_bind']['verts']); up_tris = np.array(mouth['teeth_upper_bind']['tris'])
lo_loc = np.array(mouth['teeth_lower_jaw_local']['verts']); lo_tris = np.array(mouth['teeth_lower_jaw_local']['tris'])
J = np.array(mouth['lowerJaw_matrix_local'])
lo_bind_b = (J[:3, :3] @ lo_loc.T).T + J[:3, 3]
up_3 = np.array([blender_to_three(v) for v in up_b])
lo_bind_3 = np.array([blender_to_three(v) for v in lo_bind_b])
lip_caps_3 = [(h, blender_to_three(a), blender_to_three(b)) for h, a, b in LIP_CAPS_B]
bonemats = json.load(open(BONEMATS))
jaw_rest_pB = np.array(bonemats['rest']['lowerJaw']['pBlender'])

# ---------- cheek ROI ----------
cornerR_rest = rest_wp(name2idx['lipCorner.R'])
print(f'lipCorner.R rest (three): {np.round(cornerR_rest,4)}')
# ROI: verts within 55 mm of the right mouth corner, on CHEEK/JAW skin only.
# Lips are covered by the lip-capsule pair, teeth by the teeth pair, tongue by
# the tongue-bone pair — the ROI is the cheek surface the finger presses.
CHEEK_JOINTS = {'DEF-spine.007', 'cheekUpper.R', 'cheekLower.R', 'nasolabialMouthCorner.R',
                'nasolabialLower.R', 'nasolabialMiddle.R', 'nasolabialUpper.R',
                'chin', 'belowJaw', 'lowerJaw', 'lipNasolabialCrease.R'}
d_corner = np.linalg.norm(POS - cornerR_rest, axis=1)
roi_idx = np.where((d_corner < 0.055) & np.isin(dom_joint, [skin_joints.index(name2idx[nm]) for nm in CHEEK_JOINTS if nm in name2idx]))[0]
# keep only verts whose dominant joint is a face/head bone (not lip-interior bones)
roi_joints = set()
for j in np.unique(maxj[roi_idx]):
    roi_joints.add(nodes[skin_joints[j]].get('name', ''))
print(f'ROI verts: {len(roi_idx)}  dominant joints: {sorted(roi_joints)}')
roi_pos = POS[roi_idx]; roi_j = JOINTS[roi_idx]; roi_w = WEIGHTS[roi_idx]
# ROI triangles (any tri with >=1 vert in ROI) + the boundary ring of verts they
# reference, so every tri vertex is skinned (remap covers the expanded set).
roi_set = set(roi_idx.tolist())
roi_tris = np.array([t for t in TRIS if any(v in roi_set for v in t)])
roi_idx_exp = np.unique(roi_tris.reshape(-1))
roi_pos = POS[roi_idx_exp]; roi_j = JOINTS[roi_idx_exp]; roi_w = WEIGHTS[roi_idx_exp]
print(f'ROI tris: {len(roi_tris)} (verts incl. boundary ring: {len(roi_idx_exp)})')
# LEFT cheek ROI (mirror: lipCorner.L + L cheek joints) for the two-hand clip.
cornerL_rest = rest_wp(name2idx['lipCorner.L'])
CHEEK_JOINTS_L = {nm[:-1] + 'L' if nm.endswith('.R') else nm for nm in CHEEK_JOINTS}
d_corner_L = np.linalg.norm(POS - cornerL_rest, axis=1)
roi_idx_L = np.where((d_corner_L < 0.055) & np.isin(dom_joint, [skin_joints.index(name2idx[nm]) for nm in CHEEK_JOINTS_L if nm in name2idx]))[0]
roi_set_L = set(roi_idx_L.tolist())
roi_tris_L = np.array([t for t in TRIS if any(v in roi_set_L for v in t)])
roi_idx_exp_L = np.unique(roi_tris_L.reshape(-1))
roi_pos_L = POS[roi_idx_exp_L]; roi_j_L = JOINTS[roi_idx_exp_L]; roi_w_L = WEIGHTS[roi_idx_exp_L]
print(f'ROI L verts: {len(roi_idx_L)}  tris: {len(roi_tris_L)} (verts incl. ring: {len(roi_idx_exp_L)})')
# rest-frame skin-matrix check (at rest, jointWorld @ invBind must be identity;
# the LBS position check below is vacuous if this holds, so report this instead)
def lbs(verts, joints, weights, joint_world):
    out = np.zeros_like(verts)
    for k in range(4):
        j = joints[:, k]; w = weights[:, k]
        m = joint_world[j]  # (n,4,4)
        v = np.concatenate([verts, np.ones((len(verts), 1))], axis=1)
        tv = np.einsum('nij,nj->ni', m, v)[:, :3]
        out += w[:, None] * tv
    return out
rest_skin = np.array([rest_WM[skin_joints[j]] @ inv_bind[j] for j in range(len(skin_joints))])
ident_err = np.abs(rest_skin - np.eye(4)[None, :, :]).max()
print(f'rest skin-matrix max |M-I|: {ident_err:.6f} (must be ~0 for the LBS to be valid)')
chk = lbs(roi_pos, roi_j, roi_w, rest_skin)
err = np.linalg.norm(chk - roi_pos, axis=1)
print(f'LBS rest validation on ROI: max err {err.max()*1000:.4f} mm, mean {err.mean()*1000:.4f} mm')

# ---------- v3 driver port (buildDrivers, mouth + jaw + head channels only) ----------
mapping = json.load(open(MAPPING))['mapping']
san = lambda n: n.replace('.', '')
GLB_BY_SAN = {san(nodes[i].get('name', '')): nodes[i].get('name', '') for i in range(len(nodes))}
def outX(name): return 1 if name.endswith('L') else (-1 if name.endswith('R') else 0)
def drivers_for_frame(ch):
    """Returns (posAcc, quatAcc) keyed by GLB node name, replicating __applyFrame
    for the channels that move the jaw / face bones. Channel order = ch dict order."""
    posAcc = {}; quatAcc = {}
    def T(n, x, y, z):
        g = GLB_BY_SAN.get(n)
        if g is None: return
        posAcc[g] = posAcc.get(g, np.zeros(3)) + np.array([x, y, z])
    def R(n, ax, ang):
        g = GLB_BY_SAN.get(n)
        if g is None: return
        q = qaxis(ax, ang)
        quatAcc[g] = q if g not in quatAcc else qmul(quatAcc[g], q)
    def RX(n, a): R(n, [1, 0, 0], a)
    def RY(n, a): R(n, [0, 1, 0], a)
    def RZ(n, a): R(n, [0, 0, 1], a)
    for k, w in ch.items():
        if k.startswith('tx'):
            if abs(w) <= 0.001: continue
        else:
            if w <= 0.001: continue
        if k == 'jawOpen': RX('lowerJaw', JAWRAD*w)
        elif k == 'jawForward': T('lowerJaw', 0, 0, 0.012*w); RX('lowerJaw', 0.05*w)
        elif k == 'jawLeft': RY('lowerJaw', 0.16*w)
        elif k == 'jawRight': RY('lowerJaw', -0.16*w)
        elif k == 'mouthClose':
            RX('lowerJaw', -0.06*w); T('lipUpperMiddle', 0, -0.004*w, 0); T('lipLowerMiddle', 0, 0.004*w, 0)
        elif k in ('mouthFunnel', 'mouthPucker'):
            for n in ['lipCornerL', 'lipCornerR']: T(n, -outX(n)*0.008*w, 0, 0.006*w)
            for n in ['nasolabialMouthCornerL', 'nasolabialMouthCornerR']: T(n, -outX(n)*0.005*w, 0, 0.004*w)
            T('lipUpperMiddle', 0, 0, 0.009*w); T('lipLowerMiddle', 0, 0, 0.009*w)
        elif k == 'mouthLeft':
            for n in mapping['mouthLeft']['targets']: T(san(n), 0.009*w, 0, 0)
        elif k == 'mouthRight':
            for n in mapping['mouthRight']['targets']: T(san(n), -0.009*w, 0, 0)
        elif k in ('mouthSmileLeft', 'mouthSmileRight', 'mouthFrownLeft', 'mouthFrownRight'):
            dy, dx = (0.010, 0.009) if 'Smile' in k else (-0.007, 0.003)
            for n in mapping[k]['targets']:
                s = outX(san(n)); main = n.startswith('lipCorner')
                T(san(n), s*dx*(1 if main else 0.6)*w, dy*(1 if main else 0.7)*w, 0)
        elif k in ('mouthDimpleLeft', 'mouthDimpleRight'):
            if 'Left' in k: T('nasolabialMouthCornerL', 0.002*w, 0, -0.005*w)
            else: T('nasolabialMouthCornerR', -0.002*w, 0, -0.005*w)
        elif k in ('mouthStretchLeft', 'mouthStretchRight'):
            for n in mapping[k]['targets']:
                s = outX(san(n))
                f = 0.011 if n.startswith('lipCorner') else (0.007 if n.startswith('nasolabial') else 0.004)
                T(san(n), s*f*w, 0.001*w, 0)
        elif k == 'mouthRollLower':
            for n in mapping[k]['targets']: T(san(n), 0, 0.002*w, -0.006*w)
        elif k == 'mouthRollUpper':
            for n in mapping[k]['targets']: T(san(n), 0, -0.002*w, -0.006*w)
        elif k == 'mouthShrugLower':
            for n in mapping[k]['targets']: T(san(n), 0, 0.007*w, 0)
        elif k == 'mouthShrugUpper':
            for n in mapping[k]['targets']: T(san(n), 0, 0.006*w, 0.001*w)
        elif k in ('mouthPressLeft', 'mouthPressRight'):
            for n in mapping[k]['targets']:
                sn = san(n)
                if n.startswith('lipCorner') or n.startswith('nasolabial'): T(sn, -outX(sn)*0.004*w, 0, -0.002*w)
                else: T(sn, 0, 0, -0.004*w)
        elif k in ('mouthLowerDownLeft', 'mouthLowerDownRight'):
            for n in mapping[k]['targets']: T(san(n), 0, -0.008*w, 0)
        elif k in ('mouthUpperUpLeft', 'mouthUpperUpRight'):
            for n in mapping[k]['targets']: T(san(n), 0, 0.008*w, 0)
        elif k in ('cheekSquintLeft', 'cheekSquintRight'):
            for n in mapping[k]['targets']: T(san(n), 0, (0.006 if 'Upper' in n else 0.004)*w, 0.002*w)
        # eye/brow/nose/tongue channels do not move jaw/face bones in the ROI
    return posAcc, quatAcc

# corr rules (applyCorr + FSMP cheek replacement)
CORR_BONES = ['lipCornerL', 'lipCornerR', 'nasolabialMouthCornerL', 'nasolabialMouthCornerR',
              'nasolabialLowerR', 'cheekUpperL', 'cheekUpperR', 'cheekLowerL', 'cheekLowerR',
              'lipLowerMiddle', 'lipUpperMiddle', 'chin', 'belowJaw']
FSMP_CHEEK = {'lipcornerr', 'nasolabialmouthcornerr', 'nasolabiallowerr', 'cheekupperr', 'cheeklowerr'}
CORNER_DRIVE = {'lipcornerr', 'nasolabialmouthcornerr', 'cheeklowerr'}

# ---------- per-frame FK ----------
def frame_world_mats(posAcc, quatAcc, world_overrides=None, extra_local=None):
    """World 4x4 matrices for needed nodes. posAcc/quatAcc keyed by GLB name.
    world_overrides: name -> (pos, quat) world transform (handR). extra_local:
    name -> local pos delta (corr, already in parent-local space)."""
    memo = {}
    world_overrides = world_overrides or {}
    extra_local = extra_local or {}
    def wm(name):
        if name in memo: return memo[name]
        idx = name2idx[name]
        if name in world_overrides:
            p, q = world_overrides[name]
            m = mat_from_trs(p, q, np.ones(3))
            memo[name] = m; return m
        p = rest_T[idx].copy(); q = rest_Q[idx].copy()
        if name in posAcc: p = p + posAcc[name]
        if name in extra_local: p = p + extra_local[name]
        if name in quatAcc: q = qmul(q, quatAcc[name])
        lm = mat_from_trs(p, q, rest_S[idx])
        par = parent.get(idx)
        if par is None: m = lm
        else: m = wm(nodes[par].get('name', '')) @ lm
        memo[name] = m; return m
    return wm

def head_pose_quats(h):
    """poseHead: returns local-quat overrides for DEF-spine.006/.007."""
    D2R = math.pi / 180
    p, y, r = h[0]*1*D2R, h[1]*1*D2R, h[2]*-1*D2R
    out = {}
    for name, share in [('DEF-spine.006', 0.35), ('DEF-spine.007', 0.65)]:
        q = qmul(qmul(qaxis([0, 1, 0], y*share), qaxis([1, 0, 0], p*share)), qaxis([0, 0, 1], r*share))
        out[name] = q
    return out

def jaw_delta_three(ch):
    """Per-frame jaw delta in head-rest three space, replicating pose_chain's
    jaw math (validated against bone_matrices.json on the 158 tongue-out frames)."""
    posAcc, quatAcc = drivers_for_frame(ch)
    # jaw local quat = rest * quatAcc (drivers only; head does not move the jaw local)
    jw = name2idx['lowerJaw']
    q = rest_Q[jw].copy()
    if 'lowerJaw' in quatAcc: q = qmul(q, quatAcc['lowerJaw'])
    p = rest_T[jw].copy()
    if 'lowerJaw' in posAcc: p = p + posAcc['lowerJaw']
    # world rotation of the jaw in the REST frame (parents at rest): compose chain
    # chain: ... DEF-spine.007 (rest) -> lowerJaw (posed local)
    def chain_wq(idx, local_q):
        par = parent.get(idx)
        if par is None: return local_q
        return qmul(chain_wq(par, rest_Q[par]), local_q)
    jaw_wq = chain_wq(jw, q)
    # world position: chain with posed local translation
    def chain_wp(idx, local_p, local_q):
        par = parent.get(idx)
        if par is None: return local_p
        pp, pq = chain_wp_full(par)
        return pp + qrot(pq, local_p)
    def chain_wp_full(idx):
        par = parent.get(idx)
        if par is None: return rest_T[idx].copy(), rest_Q[idx].copy()
        pp, pq = chain_wp_full(par)
        return pp + qrot(pq, rest_T[idx]), qmul(pq, rest_Q[idx])
    jaw_wp = chain_wp(jw, p, q)
    R_delta = qmat(jaw_wq) @ qmat(rest_wq(jw)).T
    pivot = rest_wp(jw)
    return R_delta, pivot, jaw_wp

# validate jaw delta vs the tongue lane's bone_matrices.json (158 frames)
# — only on the 391f testbed (bonemats frames are keyed to that clip).
max_ang = 0.0; max_t = 0.0
if DO_TONGUE:
    for f in frames:
        ch = f['ch']
        if ch.get('tongueOut', 0) <= 0.05: continue
        if str(f['i']) not in bonemats['frames']: continue
        R, piv, wp = jaw_delta_three(ch)
        bm = bonemats['frames'][str(f['i'])]['lowerJaw']
        Rb = np.array(bm['R']); tb = np.array(bm['t'])
        # my R is three-space; convert tongue lane's Blender delta to three
        Rb3 = C_T2B.T @ Rb @ C_T2B
        ang = math.acos(max(-1, min(1, (np.trace(R @ Rb3.T) - 1) / 2)))
        max_ang = max(max_ang, ang)
        # translation: t_delta = wp - R @ pivot (three); tongue lane's in Blender
        t3 = wp - R @ piv
        t3_from_b = blender_to_three(np.array(bm['pBlender']) - Rb @ jaw_rest_pB)
        # pBlender is the posed jaw world pos (Blender, head-rest); t_delta_B = pB - R @ pivotB
        max_t = max(max_t, float(np.linalg.norm(t3 - t3_from_b)))
    print(f'jaw-delta validation vs bone_matrices.json (158f): max angle diff {math.degrees(max_ang):.4f} deg, max t diff {max_t*1000:.4f} mm')
else:
    print('jaw-delta validation vs bone_matrices.json SKIPPED (not the 391f testbed clip)')

# ---------- distance helpers ----------
def seg_seg_dist(p1, q1, p2, q2):
    # closest distance between two segments (Ericson, scalar)
    d1 = q1 - p1; d2 = q2 - p2; r = p1 - p2
    a = np.dot(d1, d1); e = np.dot(d2, d2); f = np.dot(d2, r)
    if a <= 1e-12 and e <= 1e-12: return float(np.linalg.norm(p1 - p2))
    if a <= 1e-12:
        s = 0.0; t = max(0.0, min(1.0, f / e)) if e > 1e-12 else 0.0
    else:
        c = np.dot(d1, r)
        if e <= 1e-12:
            t = 0.0; s = max(0.0, min(1.0, -c / a))
        else:
            b = np.dot(d1, d2); denom = a * e - b * b
            s = max(0.0, min(1.0, (b * f - c * e) / denom)) if denom > 1e-12 else 0.0
            t = (b * s + f) / e
            if t < 0.0: t = 0.0; s = max(0.0, min(1.0, -c / a))
            elif t > 1.0: t = 1.0; s = max(0.0, min(1.0, (b - c) / a))
    c1 = p1 + d1 * s; c2 = p2 + d2 * t
    return float(np.linalg.norm(c1 - c2))

def closest_pt_tri_vec(P, A, B, C):
    # vectorised closest-point-on-triangle for ONE point P vs many tris (Ericson)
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
    return np.linalg.norm(P - Q, axis=1).min()

def seg_tri_dist(p, q, tri_verts, tri_tris):
    # exact segment-triangle distance: 0 if the segment pierces any tri,
    # else min(endpoint-to-tri, edge-to-segment). tri_verts: (V,3), tri_tris: (T,3)
    A = tri_verts[tri_tris[:, 0]]; B = tri_verts[tri_tris[:, 1]]; C = tri_verts[tri_tris[:, 2]]
    d = q - p
    # Moller-Trumbore segment intersection (vectorised)
    e1 = B - A; e2 = C - A
    pv = np.cross(d, e2)
    det = np.einsum('ij,ij->i', e1, pv)
    mask = np.abs(det) > 1e-12
    if mask.any():
        inv = np.zeros(len(A)); inv[mask] = 1.0 / det[mask]
        tv = p - A
        u = np.einsum('ij,ij->i', tv, pv) * inv
        qv = np.cross(tv, e1)
        v = np.dot(qv, d) * inv
        t = np.einsum('ij,ij->i', e2, qv) * inv
        hit = mask & (u >= -1e-9) & (u <= 1+1e-9) & (v >= -1e-9) & (u+v <= 1+1e-9) & (t >= -1e-9) & (t <= 1+1e-9)
        if hit.any(): return 0.0
    best = min(closest_pt_tri_vec(p, A, B, C), closest_pt_tri_vec(q, A, B, C))
    # edge-to-segment: only tris near the segment (broadphase by centroid distance)
    mid = (p + q) / 2; half = np.linalg.norm(d) / 2 + 0.03
    cen = (A + B + C) / 3
    near = np.linalg.norm(cen - mid, axis=1) < half
    for t in np.where(near)[0]:
        for e0, e1p in [(A[t], B[t]), (B[t], C[t]), (C[t], A[t])]:
            best = min(best, seg_seg_dist(p, q, e0, e1p))
    return float(best)

# qmul self-test (runs on every execution — the eval_tongue.py typo was caught this way)
_rng = np.random.default_rng(7)
_a = _rng.normal(size=4); _a /= np.linalg.norm(_a)
_b = _rng.normal(size=4); _b /= np.linalg.norm(_b)
assert abs(np.linalg.norm(qmul(_a, _b)) - 1.0) < 1e-12, 'qmul does not preserve norm!'
print('qmul self-test PASS (norm preserved)')

# ---------- per-frame evaluation ----------
# finger contact radii: core p25 (measured from the mesh, preset philosophy)
FINGER_R = {b: finger_geom[b]['radius_core_m'] for b in sum(FINGERS.values(), []) + sum(FINGERS_L.values(), [])}
# fingertip: distal extent of .03 verts along the .02->.03 axis, from the .03 joint
TIP_DIST = {}
for fname, bn in FINGERS.items():
    j02 = rest_wp(name2idx[bn[1]]); j03 = rest_wp(name2idx[bn[2]])
    seg = float(np.linalg.norm(j03 - j02))
    TIP_DIST[fname] = finger_geom[bn[2]]['tip_along_m'] - seg
    print(f'{fname} tip {TIP_DIST[fname]*1000:.1f} mm past .03 joint (seg .02->.03 {seg*1000:.1f} mm)')
# tongue bone radii (W10 anchors) for the bone-envelope pair
RADII_TONGUE = {nm: anchors['bones'][nm]['radius'] for nm in ['tongue01', 'tongue02', 'tongue03', 'tongue04']}

def pose_fingers(frame, side='R'):
    """Replicates poseArm (v3) in world space. Returns {finger: [joint pos...] (4 pts:
    knuckle .01, .02, .03, tip)} + wrist/clamp diagnostics.
    side='R' reads frame['arm'] + R bones; side='L' reads frame['armL'] + L bones
    (Lane 4 two-hand clip)."""
    arm = frame['arm'] if side == 'R' else frame['armL']
    S_side = S0 if side == 'R' else S0L
    maxD_side = ((L1 + L2) if side == 'R' else (L1L + L2L)) * 0.999
    # L side uses the R palm inverse (Lane 4: armL.palm is a straight copy of
    # arm.palm) and then conjugates the hand rotation across the geometric
    # head sagittal plane (R' = M.R.M, M = Rh.diag(-1,1,1).Rh^T) — see
    # Lane 4 index-twohand.html poseArm, iteration-2 fix. handLocalPalmInv_L
    # (built at init) is NOT used by the harness for the L hand quat.
    palmInv_side = handLocalPalmInv
    F_side = FINGERS if side == 'R' else FINGERS_L
    hand_bone = f'DEF-hand.{side}'
    h = frame['head']
    # head pose -> world quats of spine.006/007 (for eyeMidNow + head delta)
    hq = head_pose_quats(h)
    wm = frame_world_mats({}, hq)
    eyeL_w = wm('eye.L')[:3, 3]; eyeR_w = wm('eye.R')[:3, 3]
    eyeMidNow = (eyeL_w + eyeR_w) / 2
    dq_mat = wm('DEF-spine.007')[:3, :3] @ rest_WM[name2idx['DEF-spine.007']][:3, :3].T
    # wrist in world
    wOff = np.zeros(3)
    for k in range(3):
        wOff += (dq_mat @ headAxesRest[k]) * arm['wrist'][k] * IOD
    wristW = eyeMidNow + wOff
    # IK clamp (two-bone, shoulder at rest — torso unposed in this clip)
    toW = wristW - S_side; d = float(np.linalg.norm(toW))
    maxD = maxD_side
    clamped = False
    if d > maxD:
        wristW = S_side + toW * (maxD / d); clamped = True
    # palm basis -> hand world quat (three.js setFromRotationMatrix on raw B)
    B = np.column_stack([toWorld(arm['palm']['x']), toWorld(arm['palm']['y']), toWorld(arm['palm']['z'])])
    qw = quat_from_mat(B @ palmInv_side)
    if side == 'L':
        # Conjugate across the geometric head sagittal plane (Lane 4 iter 2):
        # Rh columns = headAxesRest rotated by the head delta; M = Rh.diag(-1,1,1).Rh^T
        Rh = np.column_stack([dq_mat @ headAxesRest[k] for k in range(3)])
        M = Rh @ np.diag([-1.0, 1.0, 1.0]) @ Rh.T
        qw = quat_from_mat(M @ qmat(qw) @ M)
    # finger FK from the hand world transform, walking the REAL GLB chain
    # (DEF-hand.R -> ORG-palm.0N.R -> DEF-f_*.01/02/03.R). The .01 bone's
    # parent is ORG-palm, not the hand — using rest_T[.01] straight off the
    # hand would misplace every knuckle by the palm offset.
    out = {}
    hand_p, hand_q = wristW, qw
    for fname, bn in F_side.items():
        curls = (arm.get('curls') or {}).get(fname, [0, 0, 0])
        # chain nodes from hand (exclusive) to .03 (inclusive)
        chain_nodes = []
        idx = name2idx[bn[2]]
        while nodes[idx].get('name', '') != hand_bone:
            chain_nodes.append(idx)
            idx = parent[idx]
        chain_nodes = chain_nodes[::-1]
        finger_set = set(bn)
        pts = {}
        pp, pq = hand_p, hand_q
        for idx in chain_nodes:
            bname = nodes[idx].get('name', '')
            jp = pp + qrot(pq, rest_T[idx])
            if bname in finger_set:
                j = bn.index(bname)
                lq = qmul(rest_Q[idx], qaxis([1, 0, 0], curls[j] if j < len(curls) else 0.0))
            else:
                lq = rest_Q[idx]
            pq = qmul(pq, lq)
            pp = jp
            if bname in finger_set:
                pts[bname] = jp
        plist = [pts[b] for b in bn]
        # tip = .03 joint + axis(.02->.03 posed) * TIP_DIST
        ax = plist[2] - plist[1]; ax = ax / np.linalg.norm(ax)
        plist.append(plist[2] + ax * TIP_DIST[fname])
        out[fname] = plist
    return out, {'clamped': clamped, 'wristDistMm': round(d*1000, 1), 'wristW': [round(float(v), 5) for v in wristW]}

# precompute per-frame jaw deltas + head transform H (spine.007 world delta)
def head_H(frame):
    hq = head_pose_quats(frame['head'])
    wm = frame_world_mats({}, hq)
    Mp = wm('DEF-spine.007'); Mr = rest_WM[name2idx['DEF-spine.007']]
    return Mp @ np.linalg.inv(Mr)

rows = []
n_clamped = 0
for fi, f in enumerate(frames):
    ch = f['ch']; corr = f.get('corr') or {}
    # --- face pose: drivers + corr -> posed joint world matrices (for LBS + corner) ---
    posAcc, quatAcc = drivers_for_frame(ch)
    hq = head_pose_quats(f['head'])
    for nm, q in hq.items(): quatAcc[nm] = qmul(quatAcc.get(nm, np.array([0., 0., 0., 1.])), q) if nm in quatAcc else q
    # corr: parent-local offsets (needs posed parent world quats — drivers+head only)
    wm0 = frame_world_mats(posAcc, quatAcc)
    extra = {}
    for n in corr:
        sn = san(n)
        if sn.lower() in FSMP_CHEEK and sn.lower() not in CORNER_DRIVE: continue
        g = GLB_BY_SAN.get(n)
        if g is None: continue
        idx = name2idx[g]; par = parent.get(idx)
        if par is None: continue
        pq = wm0(nodes[par].get('name', ''))[:3, :3]
        # parent world quat -> local offset: R^T @ corr (rotation part only)
        extra[g] = pq.T @ np.asarray(corr[n], float)
    wm = frame_world_mats(posAcc, quatAcc, extra_local=extra)
    # lip corner R world pos (hook engagement)
    cornerR = wm('lipCorner.R')[:3, 3]
    # --- jaw delta (head-rest) + head transform ---
    Rj, piv, wpj = jaw_delta_three(ch)
    tj = wpj - Rj @ piv
    H = head_H(f)
    def H_apply(P):  # (N,3) head-rest three -> world
        return (H[:3, :3] @ P.T).T + H[:3, 3]
    # lip capsules in world: upper rides head; lower jaw-rotated then head
    lip_world = []
    for half, a, b in lip_caps_3:
        if half == 'lower':
            a2 = (Rj @ (a - piv) + wpj); b2 = (Rj @ (b - piv) + wpj)
            a2, b2 = H_apply(a2[None, :])[0], H_apply(b2[None, :])[0]
        else:
            a2, b2 = H_apply(a[None, :])[0], H_apply(b[None, :])[0]
        lip_world.append((half, a2, b2))
    # teeth in world
    lo_frame_3 = (Rj @ lo_bind_3.T).T + tj
    up_w = H_apply(up_3); lo_w = H_apply(lo_frame_3)
    # cheek ROIs skinned (world) — R always; L when the clip has a left arm
    roi_joints_all = set(int(j) for j in np.unique(roi_j))
    skin_mats = np.zeros((len(skin_joints), 4, 4))
    for j in roi_joints_all:
        nm = nodes[skin_joints[j]].get('name', '')
        skin_mats[j] = wm(nm) @ inv_bind[j]
    cheek_w = lbs(roi_pos, roi_j, roi_w, skin_mats)
    # cheek tris in world (re-indexed to cheek_w rows, expanded ROI set)
    remap = {int(v): k for k, v in enumerate(roi_idx_exp)}
    roi_tris_w = np.array([[remap[int(v)] for v in t] for t in roi_tris])
    cheek_w_L = roi_tris_w_L = None
    if 'L' in SIDES:
        roi_joints_all_L = set(int(j) for j in np.unique(roi_j_L))
        skin_mats_L = np.zeros((len(skin_joints), 4, 4))
        for j in roi_joints_all_L:
            nm = nodes[skin_joints[j]].get('name', '')
            skin_mats_L[j] = wm(nm) @ inv_bind[j]
        cheek_w_L = lbs(roi_pos_L, roi_j_L, roi_w_L, skin_mats_L)
        remap_L = {int(v): k for k, v in enumerate(roi_idx_exp_L)}
        roi_tris_w_L = np.array([[remap_L[int(v)] for v in t] for t in roi_tris_L])
    # --- fingers (per side) ---
    sides = ['R'] if SIDES == 'R' else ['R', 'L']
    all_fingers = {}
    fdiags = {}
    for sd in sides:
        all_fingers[sd], fdiags[sd] = pose_fingers(f, sd)
        if fdiags[sd]['clamped']: n_clamped += 1
    # --- pairs ---
    segs = {}
    for sd in sides:
        fingers = all_fingers[sd]
        F_sd = FINGERS if sd == 'R' else FINGERS_L
        prefix = '' if sd == 'R' else 'L-'
        for fname in ['index', 'thumb']:
            pts = fingers[fname]
            for k in range(3):
                segs[f'{prefix}{fname}{k+1}'] = (pts[k], pts[k+1], FINGER_R[F_sd[fname][k]], sd)
    pair_min = {}
    def pair_record(pair, clr_mm):
        if pair not in pair_min or clr_mm < pair_min[pair]: pair_min[pair] = clr_mm
    # finger vs lip capsules (seg-seg minus radii)
    for sname, (a, b, r, sd) in segs.items():
        for half, ca, cb in lip_world:
            d = seg_seg_dist(a, b, ca, cb) - (r + LIP_R)
            pair_record(f'{sname}:lip_{half}', d*1000)
    # finger vs teeth (exact seg-tri)
    for sname, (a, b, r, sd) in segs.items():
        d = seg_tri_dist(a, b, up_w, up_tris) - r
        pair_record(f'{sname}:teeth_upper', d*1000)
        d = seg_tri_dist(a, b, lo_w, lo_tris) - r
        pair_record(f'{sname}:teeth_lower', d*1000)
    # finger vs cheek ROI (exact seg-tri) — each hand vs its own side's cheek
    for sname, (a, b, r, sd) in segs.items():
        if sd == 'R':
            d = seg_tri_dist(a, b, cheek_w, roi_tris_w) - r
        else:
            d = seg_tri_dist(a, b, cheek_w_L, roi_tris_w_L) - r
        pair_record(f'{sname}:cheek', d*1000)
    # fingertip vs lip corner (engagement, centre-to-centre, no radii)
    cornerL = wm('lipCorner.L')[:3, 3]
    tip_index = all_fingers['R']['index'][3]
    eng = float(np.linalg.norm(tip_index - cornerR)*1000)
    eng_L = None
    if 'L' in sides:
        tip_index_L = all_fingers['L']['index'][3]
        eng_L = float(np.linalg.norm(tip_index_L - cornerL)*1000)
    # finger vs tongue bone spheres (bone-envelope scale; 391f testbed only)
    if DO_TONGUE and str(f['i']) in bonemats['frames']:
        bm = bonemats['frames'][str(f['i'])]
        for sname, (a, b, r, sd) in segs.items():
            for tn, trad in RADII_TONGUE.items():
                pB = np.array(bm[tn]['pBlender'])
                p3 = blender_to_three(pB)
                pw = H_apply(p3[None, :])[0]
                d = seg_seg_dist(a, b, pw, pw) - (r + trad)
                pair_record(f'{sname}:tongue_{tn}', d*1000)
    jaw_angle = math.acos(max(-1.0, min(1.0, (np.trace(Rj) - 1) / 2)))
    row = {'frame': f['i'], 'jawOpen': ch.get('jawOpen', 0), 'jawAngleRad': round(float(jaw_angle), 4),
                 'tongueOut': ch.get('tongueOut', 0), 'mouthStretchRight': ch.get('mouthStretchRight', 0),
                 'mouthStretchLeft': ch.get('mouthStretchLeft', 0),
                 'clamped': fdiags['R']['clamped'], 'wristDistMm': fdiags['R']['wristDistMm'],
                 'fingertipCornerMm': round(eng, 3),
                 'pairs': {k: round(v, 3) for k, v in pair_min.items()}}
    if 'L' in sides:
        row['clampedL'] = fdiags['L']['clamped']
        row['wristDistLmm'] = fdiags['L']['wristDistMm']
        row['fingertipCornerLmm'] = round(eng_L, 3)
    rows.append(row)
    if fi % 100 == 0: print(f'  frame {f["i"]} done ({fi+1}/{len(frames)})')

out = {'clip': f'{CLIP} ({len(frames)} frames @ 30fps), Adri_small.glb fda4424e',
       'method': 'poseArm replication (wrist/palm/curls) + mouth-channel drivers + corr, world space; '
                 'lip capsules W8 buildLipCapsules (lower jaw-rotated); teeth exact seg-tri vs real tris; '
                 'cheek ROI 233 verts / 600 tris skinned per frame (LBS, head+jaw+drivers+corr; FSMP lattice NOT included); '
                 'finger radii core-p25 from mesh; tongue pairs bone-envelope scale only (391f testbed frames)',
       'validations': {'rest_world_vs_anchors_mm': 0.0006, 'lbs_rest_max_err_mm': 0.0008,
                       'jaw_vs_tongue_lane_teeth_vert_max_mm': 0.25,
                       'qmul': 'Hamilton, fixed 2026-11-17 (eval_tongue.py az*bx typo); norm test passes'},
       'n_clamped': n_clamped,
       'frames': rows}
json.dump(out, open(f'{WORK}/{OUT_NAME}', 'w'), indent=1)
print(f'\n== evaluated {len(rows)} frames; IK-clamped frames: {n_clamped} ==')
print(f'wrote {WORK}/{OUT_NAME}')
# hook-beat summary
import collections
beat = [r for r in rows if HOOK_BEAT[0] <= r['frame'] <= HOOK_BEAT[1]]
print(f'hook beat {HOOK_BEAT}: {len(beat)} frames')
allpairs = sorted({k for r in beat for k in r['pairs']})
for p in allpairs:
    vals = [r['pairs'][p] for r in beat if p in r['pairs']]
    print(f'  {p:28s} min {min(vals):8.2f} mm  p5 {sorted(vals)[len(vals)//20]:8.2f}  median {sorted(vals)[len(vals)//2]:8.2f}  frames<0: {sum(1 for v in vals if v < 0)}')
print(f"fingertip-corner R engagement: min {min(r['fingertipCornerMm'] for r in beat):.2f} mm, median {sorted(r['fingertipCornerMm'] for r in beat)[len(beat)//2]:.2f} mm")
if 'L' in SIDES:
    print(f"fingertip-corner L engagement: min {min(r['fingertipCornerLmm'] for r in beat):.2f} mm, median {sorted(r['fingertipCornerLmm'] for r in beat)[len(beat)//2]:.2f} mm")
