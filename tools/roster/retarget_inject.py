#!/usr/bin/env python3
"""Retarget a real clip from a repo animation library onto a character's OWN skin joints and append it to the
character's original GLB as a new glTF animation. Meshes, materials, textures, morphs and the rig are untouched
(byte-preserved); only accessors/bufferViews/animation are appended to the BIN chunk.

Method (standard world-space rest-delta retarget, as in Blender/UE IK retargeters' FK chain mode):
  Q_target_world(t) = Q_src_world(t) * inv(Q_src_rest_world) * A * Q_target_rest_world
  where A swings the target's rest bone direction onto the source's rest bone direction (fixes A-pose vs T-pose).
  Local rotation = inv(parent_world(t)) * Q_target_world(t). Root translation is not transferred (in-place clip).

Usage: retarget_inject.py <source.glb> <clip name> <target.glb> <out.glb> [--fps 30] [--name NAME] [--drop-frozen]
Sources used in this repo: content/animations/ual_standard.glb (Quaternius Universal Animation Library, CC0)."""
import json, struct, sys, re, argparse
import numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from measure_glb import load, acc

# ---- quaternion helpers (x,y,z,w like glTF) ----
def qmul(a, b):
    ax, ay, az, aw = np.moveaxis(a, -1, 0); bx, by, bz, bw = np.moveaxis(b, -1, 0)
    return np.stack([aw*bx+ax*bw+ay*bz-az*by, aw*by-ax*bz+ay*bw+az*bx, aw*bz+ax*by-ay*bx+az*bw, aw*bw-ax*bx-ay*by-az*bz], -1)
def qinv(q): return q*np.array([-1, -1, -1, 1.0])
def qrot(q, v):
    p = np.concatenate([v, [0.0]]); return qmul(qmul(q, p), qinv(q))[:3]
def qbetween(u, v):
    u = u/np.linalg.norm(u); v = v/np.linalg.norm(v); c = np.dot(u, v)
    if c < -0.999999:
        ax = np.cross(u, [1, 0, 0]);
        if np.linalg.norm(ax) < 1e-6: ax = np.cross(u, [0, 1, 0])
        ax /= np.linalg.norm(ax); return np.array([*ax, 0.0])
    w = np.cross(u, v); q = np.array([*w, 1+c]); return q/np.linalg.norm(q)
def mat2q(m):
    m = m[:3, :3]/np.linalg.norm(m[:3, :3], axis=0)
    t = np.trace(m)
    if t > 0: s = np.sqrt(t+1)*2; return np.array([(m[2,1]-m[1,2])/s, (m[0,2]-m[2,0])/s, (m[1,0]-m[0,1])/s, s/4])
    i = np.argmax(np.diag(m))
    if i == 0: s = np.sqrt(1+m[0,0]-m[1,1]-m[2,2])*2; return np.array([s/4, (m[0,1]+m[1,0])/s, (m[0,2]+m[2,0])/s, (m[2,1]-m[1,2])/s])
    if i == 1: s = np.sqrt(1+m[1,1]-m[0,0]-m[2,2])*2; return np.array([(m[0,1]+m[1,0])/s, s/4, (m[1,2]+m[2,1])/s, (m[0,2]-m[2,0])/s])
    s = np.sqrt(1+m[2,2]-m[0,0]-m[1,1])*2; return np.array([(m[0,2]+m[2,0])/s, (m[1,2]+m[2,1])/s, s/4, (m[1,0]-m[0,1])/s])

class Rig:
    def __init__(s, js):
        s.js = js; s.nodes = js['nodes']; s.parent = {}
        for i, n in enumerate(s.nodes):
            for c in n.get('children', []): s.parent[c] = i
    def local(s, i):
        n = s.nodes[i]
        if 'matrix' in n:
            m = np.array(n['matrix']).reshape(4, 4).T; return m[:3, 3].copy(), mat2q(m)
        return np.array(n.get('translation', [0, 0, 0.0])), np.array(n.get('rotation', [0, 0, 0, 1.0]))
    def world(s, i, rot_override=None):
        """world (pos, rot) of node i; rot_override: dict node->local rot."""
        chain = []; j = i
        while j is not None: chain.append(j); j = s.parent.get(j)
        p = np.zeros(3); q = np.array([0, 0, 0, 1.0])
        for j in reversed(chain):
            t, r = s.local(j)
            if rot_override and j in rot_override: r = rot_override[j]
            sc = np.array(s.nodes[j].get('scale', [1, 1, 1.0]))
            p = p + qrot(q, t*1.0); q = qmul(q, r)
        return p, q

SIDE = {'L': ('L', 'Left', 'l', 'left'), 'R': ('R', 'Right', 'r', 'right')}
def pats(key, sd=None):
    # Includes Source/bip_ (Qhala) + DEF-bip_* skin + Mixamo + Rigify DEF- + DAZ.
    # Prefer exact DEF-bip_* (skinned) over FK/IK/MCH helpers.
    L = {'L': ['l', 'Left', '.L', '_l', '_L'], 'R': ['r', 'Right', '.R', '_r', '_R']}
    s = sd or ''
    c = {
     'hips': [r'DEF-bip_pelvis', r'^hips$', r'DEF-hips', r'DEF-spine$', r'(mixamorig:)?Hips', r'pelvis', r'^hip$', r'root\.x', r'bip_pelvis', r'^spine$'],
     'spine1': [r'DEF-bip_spine_0', r'DEF-spine\.001', r'(mixamorig:)?Spine$', r'abdomenLower', r'spine_?01', r'spine_01\.x', r'bip_spine_0', r'spine\.001$'],
     'spine2': [r'DEF-bip_spine_1', r'DEF-spine\.002', r'(mixamorig:)?Spine1', r'abdomenUpper', r'spine_?02', r'spine_02\.x', r'bip_spine_1', r'spine\.002$'],
     'chest': [r'DEF-bip_spine_2', r'DEF-bip_spine_3', r'DEF-spine\.003', r'(mixamorig:)?Spine2', r'^chest$', r'chestLower', r'spine_?03', r'spine_03\.x', r'bip_spine_2', r'bip_spine_3', r'spine\.003$'],
     'neck': [r'DEF-bip_neck$', r'DEF-bip_neck_2', r'DEF-neck', r'DEF-spine\.004', r'(mixamorig:)?Neck', r'^neck$', r'neckLower', r'neck_?01', r'neck\.x', r'bip_neck', r'bip_neck_2', r'spine\.004$'],
     'head': [r'DEF-bip_head', r'DEF-head', r'DEF-spine\.006', r'(mixamorig:)?Head$', r'bip_head', r'^head$', r'head\.x', r'spine\.005$', r'spine\.006$'],
    }
    if key in c: return c[key]
    side = {'L': ('L', 'Left', 'l'), 'R': ('R', 'Right', 'r')}[sd]
    X, W, x = side
    return {
     'shoulder': [rf'DEF-bip_collar_{x}$', rf'DEF-shoulder\.{X}', rf'(mixamorig:)?{W}Shoulder', rf'{x}Collar', rf'clavicle_{x}', rf'shoulder\.{x}', rf'shoulder\.{X}', rf'bip_collar_{x}$'],
     'upperarm': [rf'DEF-bip_UpperArm_{x}$', rf'DEF-upper_arm\.{X}', rf'(mixamorig:)?{W}Arm', rf'{x}ShldrBend', rf'upperarm_{x}', rf'arm_stretch\.{x}', rf'bip_UpperArm_{x}$', rf'upper_arm\.{X}'],
     'forearm': [rf'DEF-bip_lowerArm_{x}$', rf'DEF-forearm\.{X}', rf'(mixamorig:)?{W}ForeArm', rf'{x}ForearmBend', rf'lowerarm_{x}', rf'forearm_stretch\.{x}', rf'bip_lowerArm_{x}$', rf'forearm\.{X}'],
     'hand': [rf'DEF-bip_hand_{x}$', rf'DEF-hand\.{X}', rf'(mixamorig:)?{W}Hand', rf'{x}Hand', rf'hand_{x}', rf'hand\.{x}', rf'hand\.{X}', rf'bip_hand_{x}$'],
     'thigh': [rf'DEF-bip_hip_{x}$', rf'DEF-thigh\.{X}', rf'(mixamorig:)?{W}UpLeg', rf'{x}ThighBend', rf'thigh_{x}', rf'thigh_stretch\.{x}', rf'bip_hip_{x}$', rf'thigh\.{X}$'],
     'shin': [rf'DEF-bip_knee_{x}$', rf'DEF-shin\.{X}', rf'(mixamorig:)?{W}Leg', rf'{x}Shin', rf'calf_{x}', rf'leg_stretch\.{x}', rf'bip_knee_{x}$', rf'shin\.{X}$'],
     'foot': [rf'DEF-bip_foot_{x}$', rf'DEF-foot\.{X}', rf'(mixamorig:)?{W}Foot', rf'{x}Foot', rf'foot_{x}', rf'foot\.{x}', rf'foot\.{X}$', rf'bip_foot_{x}$'],
    }[key]
ORDER = ['hips', 'spine1', 'spine2', 'chest', 'neck', 'head'] + [f'{k}.{s}' for s in 'LR' for k in ['shoulder', 'upperarm', 'forearm', 'hand', 'thigh', 'shin', 'foot']]
CHILD = {'hips': 'spine1', 'spine1': 'spine2', 'spine2': 'chest', 'chest': 'neck', 'neck': 'head', 'shoulder': 'upperarm', 'upperarm': 'forearm', 'forearm': 'hand', 'thigh': 'shin', 'shin': 'foot'}

def _root_of(rig, i):
    while i in rig.parent:
        i = rig.parent[i]
    return i

def build_map(rig, joints):
    """Map body roles -> node indices. Prefer Source/bip_ bones on one coherent
    armature (same root as hips). Duplicate names (metarig vs Rigify) used to
    let the higher joint index win and pin head/collar on the wrong rig —
    that left mesh upper body stuck while hips moved (Jay t32)."""
    # name -> list of joint indices (duplicates kept)
    by_name = {}
    for i in joints:
        n = rig.nodes[i].get('name', '') or ''
        by_name.setdefault(n, []).append(i)
    m = {}
    preferred_root = None
    for k in ORDER:
        base, _, sd = k.partition('.')
        chosen = None
        for p in pats(base, sd or None):
            hits = []
            for n, idxs in by_name.items():
                if re.fullmatch(p, n):
                    hits.extend(idxs)
            if not hits:
                continue
            # Prefer DEF-bip_* skin bones, then bip_, over FK/IK/MCH helpers
            def _pref(n):
              n = n or ''
              if n.startswith('DEF-bip_') and not n.endswith(('.001','.002')): return 0
              if n.startswith('DEF-') and 'bip_' in n: return 1
              if n.startswith('bip_') and '_fk' not in n and '_ik' not in n: return 2
              if n in ('hips','chest','head','neck'): return 3
              return 9
            ranked = sorted(hits, key=lambda i: (_pref(rig.nodes[i].get('name')), i))
            pool = ranked
            if preferred_root is not None:
                same = [i for i in pool if _root_of(rig, i) == preferred_root]
                if same:
                    pool = same
            # Prefer lower index within pool (metarig usually earlier than Rigify copy)
            chosen = sorted(pool)[0]
            break
        if chosen is not None:
            m[k] = chosen
            if k == 'hips':
                preferred_root = _root_of(rig, chosen)
    return m

def sample(js, b, anim, nodes, fps):
    tr = {}; dur = 0
    for ch in anim['channels']:
        if ch['target']['path'] != 'rotation' or ch['target'].get('node') not in nodes: continue
        sm = anim['samplers'][ch['sampler']]; t = acc(js, b, sm['input'])[:, 0]; v = acc(js, b, sm['output'])
        if sm.get('interpolation') == 'CUBICSPLINE': v = v.reshape(len(t), 3, 4)[:, 1]
        tr[ch['target']['node']] = (t, v); dur = max(dur, t.max())
    n = max(2, int(round(dur*fps))+1); T = np.linspace(0, dur, n); out = {}
    for nd, (t, v) in tr.items():
        res = np.empty((n, 4))
        for c in range(4): res[:, c] = np.interp(T, t, v[:, c])
        out[nd] = res/np.linalg.norm(res, axis=1, keepdims=True)
    return T, out

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('clip'); ap.add_argument('tgt'); ap.add_argument('out')
    ap.add_argument('--fps', type=float, default=30); ap.add_argument('--name'); ap.add_argument('--drop-frozen', action='store_true')
    ap.add_argument('--no-secondary', action='store_true', help='skip twist/finger/toe expand')
    ap.add_argument('--upright-hips', action='store_true', help='correct pelvis so world +Y stays up')
    a = ap.parse_args()
    sj, sb = load(a.src); tj, tb_ = load(a.tgt); raw = open(a.tgt, 'rb').read()
    S = Rig(sj); Tg = Rig(tj)
    sjoints = sj['skins'][0]['joints']; tjoints = sorted({j for s in tj['skins'] for j in s['joints']})
    sm = build_map(S, sjoints); tm = build_map(Tg, tjoints)
    keys = [k for k in ORDER if k in sm and k in tm]
    if len(keys) < 12: raise SystemExit(f'BLOCKED: only {len(keys)} of {len(ORDER)} body bones map on {a.tgt}: {keys}')
    anim = next(x for x in sj['animations'] if x.get('name') == a.clip)
    T, srot = sample(sj, sb, anim, set(sm.values()), a.fps)
    # rest data
    def restdir(R, m, k, i):
        base, _, sd = k.partition('.'); ck = CHILD.get(base)
        ck = (ck + ('.'+sd if sd else '')) if ck else None
        if ck and ck in m: return R.world(m[ck])[0]-R.world(i)[0]
        return None
    pre = {}
    for k in keys:
        si, ti = sm[k], tm[k]; Rs = S.world(si)[1]; Rt = Tg.world(ti)[1]
        ds, dt = restdir(S, sm, k, si), restdir(Tg, tm, k, ti)
        A = qbetween(dt, ds) if ds is not None and dt is not None and np.linalg.norm(ds) > 1e-6 and np.linalg.norm(dt) > 1e-6 else np.array([0, 0, 0, 1.0])
        pre[k] = (Rs, A, Rt)
    tnodes = [tm[k] for k in keys]; out = {n: np.empty((len(T), 4)) for n in tnodes}
    for f in range(len(T)):
        sover = {n: srot[n][f] for n in srot}
        tover = {}
        for k in keys:  # ORDER is parent-first
            si, ti = sm[k], tm[k]; Rs, A, Rt = pre[k]
            Ws = S.world(si, sover)[1]
            Q = qmul(qmul(qmul(Ws, qinv(Rs)), A), Rt)
            par = Tg.parent.get(ti)
            Pw = Tg.world(par, tover)[1] if par is not None else np.array([0, 0, 0, 1.0])
            L = qmul(qinv(Pw), Q); L /= np.linalg.norm(L)
            if f and np.dot(L, out[ti][f-1]) < 0: L = -L
            # t61-v3 upright: swing so REST-up axis stays world +Y (Genesis hip
            # rest has local +Y -> world -Y; forcing raw local +Y flipped pelvis 180°).
            if a.upright_hips and k == 'hips':
                Pw = Tg.world(Tg.parent.get(ti), tover)[1] if Tg.parent.get(ti) is not None else np.array([0.,0.,0.,1.])
                Ww = qmul(Pw, L)
                rest_up_local = qrot(qinv(Rt), np.array([0., 1., 0.]))
                up = qrot(Ww, rest_up_local)
                n = np.linalg.norm(up)
                if n > 1e-8:
                    up /= n
                    if float(np.dot(up, np.array([0., 1., 0.]))) < 0.98:
                        Ww = qmul(qbetween(up, np.array([0., 1., 0.])), Ww)
                        L = qmul(qinv(Pw), Ww); L /= np.linalg.norm(L)
                        if f and np.dot(L, out[ti][f-1]) < 0: L = -L
            # Soften legs toward rest so Genesis proportions don't read as a deep squat.
            if a.upright_hips and (k.startswith('thigh.') or k.startswith('shin.')):
                rest_l = Tg.local(ti)[1]; rest_l = rest_l / np.linalg.norm(rest_l)
                if np.dot(L, rest_l) < 0: L = -L
                sl = 0.40
                d = float(np.clip(np.dot(L, rest_l), -1, 1))
                if d > 0.9995:
                    L = L + sl * (rest_l - L); L = L / np.linalg.norm(L)
                else:
                    th = np.arccos(d); s = np.sin(th)
                    L = (np.sin((1 - sl) * th) * L + np.sin(sl * th) * rest_l) / s
                if f and np.dot(L, out[ti][f - 1]) < 0: L = -L
            tover[ti] = L; out[ti][f] = L

    an_extras_sec = {'secondary': 0}
    # ---- SECONDARY_EXPAND: drive twists / chestUpper / neckUpper / fingers / toes from primaries ----
    # Genesis/Rigify have hundreds of deform bones; study/UAL sources only carry ~20 FK jobs.
    # Industry FK retargeters (UE IK Retargeter secondary, Blender Copy Rotation+influence)
    # propagate primary motion onto twist/finger/toe chains automatically.
    def _find_named(rig, joints, patterns):
        by = {}
        for i in joints:
            n = rig.nodes[i].get('name','') or ''
            by.setdefault(n, []).append(i)
        for p in patterns:
            for n, idxs in by.items():
                if re.fullmatch(p, n):
                    return sorted(idxs)[0]
        return None
    def _qslerp(a, b, t):
        a = a/np.linalg.norm(a); b = b/np.linalg.norm(b)
        if np.dot(a,b) < 0: b = -b
        d = np.dot(a,b)
        if d > 0.9995: q = a + t*(b-a); return q/np.linalg.norm(q)
        th = np.arccos(np.clip(d,-1,1)); s = np.sin(th)
        return (np.sin((1-t)*th)*a + np.sin(t*th)*b)/s
    def _delta_from_rest(rest_q, local_q):
        return qmul(local_q, qinv(rest_q))
    # Collect secondary targets keyed by node index
    sec_specs = []  # list of (node_idx, parent_key_or_None, mode, amount, finger_meta)
    # Twists: half of bend parent local delta
    twist_map = [
        ('upperarm.L', [r'lShldrTwist', r'DEF-upper_arm\.L\.001', r'upperarm_twist_l', r'DEF-upper_arm_twist\.L', r'armtwist1\.L', r'armtwist2\.L']),
        ('upperarm.R', [r'rShldrTwist', r'DEF-upper_arm\.R\.001', r'upperarm_twist_r', r'DEF-upper_arm_twist\.R', r'armtwist1\.R', r'armtwist2\.R']),
        ('forearm.L', [r'lForearmTwist', r'DEF-forearm\.L\.001', r'lowerarm_twist_l', r'DEF-forearm_twist\.L', r'armtwist3\.L']),
        ('forearm.R', [r'rForearmTwist', r'DEF-forearm\.R\.001', r'lowerarm_twist_r', r'DEF-forearm_twist\.R', r'armtwist3\.R']),
        ('thigh.L', [r'lThighTwist', r'DEF-thigh\.L\.001', r'thigh_twist_l', r'DEF-thigh_twist\.L']),
        ('thigh.R', [r'rThighTwist', r'DEF-thigh\.R\.001', r'thigh_twist_r', r'DEF-thigh_twist\.R']),
    ]
    for pk, pats in twist_map:
        if pk not in tm: continue
        # all matches (Pond has armtwist1/2/3)
        by = {}
        for i in tjoints:
            n = Tg.nodes[i].get('name','') or ''
            by.setdefault(n, []).append(i)
        for pat in pats:
            for n, idxs in by.items():
                if re.fullmatch(pat, n):
                    ni = sorted(idxs)[0]
                    if ni not in out and all(s[0]!=ni for s in sec_specs):
                        sec_specs.append((ni, pk, 'twist', 0.55, None))
    # Spine fill-ins: chestUpper from chest, neckUpper from neck, abdomenUpper if spine2 missing motion
    for role, pats, src_key, amt in [
        ('chestUpper', [r'^chestUpper$', r'DEF-spine\.004$', r'chest_upper'], 'chest', 0.65),
        ('neckUpper', [r'^neckUpper$', r'DEF-spine\.005$', r'neck_upper'], 'neck', 0.7),
        ('abdomenUpper', [r'^abdomenUpper$'], 'spine1', 0.5),
    ]:
        if src_key not in tm: continue
        ni = _find_named(Tg, tjoints, pats)
        if ni is not None and ni not in out and ni not in tm.values():
            sec_specs.append((ni, src_key, 'follow', amt, None))
    # Fingers: curl from hand motion energy (procedural, study BVH has no finger channels)
    # Genesis lIndex1 + Rigify f_index.01.L / DEF-f_index.01.L + thumb.01.L
    finger_jobs = []
    for side in 'LR':
        for digit, dname in [('index','Index'),('middle','Mid'),('ring','Ring'),('pinky','Pinky')]:
            for ji, suf in [(1,'01'),(2,'02'),(3,'03')]:
                finger_jobs.append((side, ji, dname, [
                    rf'^{side.lower()}{dname}{ji}$',
                    rf'^f_{digit}\.{suf}\.{side}$',
                    rf'^DEF-f_{digit}\.{suf}\.{side}$',
                    rf'^{digit}\.{suf}\.{side}$',
                ]))
        for ji, suf in [(1,'01'),(2,'02'),(3,'03')]:
            finger_jobs.append((side, ji, 'Thumb', [
                rf'^{side.lower()}Thumb{ji}$',
                rf'^thumb\.{suf}\.{side}$',
                rf'^DEF-thumb\.{suf}\.{side}$',
            ]))
    for side, joint_i, dname, pats in finger_jobs:
        hand_key = f'hand.{side}'
        if hand_key not in tm: continue
        ni = _find_named(Tg, tjoints, pats)
        if ni is None or ni in out: continue
        if any(s[0]==ni for s in sec_specs): continue
        sec_specs.append((ni, hand_key, 'finger', 0.35 + 0.12*joint_i, {'side': side, 'joint': joint_i, 'name': dname}))
    for side, hand_key in [('L','hand.L'),('R','hand.R')]:
        if hand_key not in tm: continue
        for cname in [f'{side.lower()}Carpal{i}' for i in range(1,5)]:
            ni = _find_named(Tg, tjoints, [rf'^{cname}$'])
            if ni is not None and ni not in out and all(s[0]!=ni for s in sec_specs):
                sec_specs.append((ni, hand_key, 'finger', 0.15, {'side': side, 'joint': 0, 'name': cname}))
    # Toes from foot (Genesis + Rigify toe.L + DEF-toe.L + small toes)
    for side, foot_key in [('L','foot.L'),('R','foot.R')]:
        if foot_key not in tm: continue
        for pname in [rf'^{side.lower()}Toe$', rf'^toe\.{side}$', rf'^DEF-toe\.{side}$',
                      rf'^{side.lower()}BigToe(_2)?$', rf'^bigToe(_2)?\.{side}$',
                      rf'^{side.lower()}SmallToe\d(_2)?$', rf'^smallToe\d(_2)?\.{side}$']:
            for i in tjoints:
                n = Tg.nodes[i].get('name','') or ''
                if re.fullmatch(pname, n) and i not in out and all(s[0]!=i for s in sec_specs):
                    sec_specs.append((i, foot_key, 'toe', 0.4, None))
    # Pond/Rigify spine.002/.003/.004/.005 follow chain if not already primary
    spine_follow = [
        (r'^spine\.002$', 'spine1', 0.55),
        (r'^spine\.003$', 'chest', 0.6),
        (r'^spine\.004$', 'neck', 0.65),
        (r'^spine\.005$', 'head', 0.5),
    ]
    for pat, src_key, amt in spine_follow:
        if src_key not in tm: continue
        ni = _find_named(Tg, tjoints, [pat])
        if ni is not None and ni not in out and ni not in tm.values() and all(s[0]!=ni for s in sec_specs):
            sec_specs.append((ni, src_key, 'follow', amt, None))
    # Head look residual: if head primary nearly frozen, add neck-derived micro-motion onto head
    # (handled in write loop via amplify)

    # Rest locals for secondaries
    sec_rest = {ni: Tg.local(ni)[1].copy() for ni,_,_m,_a,_f in sec_specs}
    primary_rest = {tm[k]: Tg.local(tm[k])[1].copy() for k in keys}

    # Hand energy over clip for finger curl envelope
    hand_energy = {}
    for hk in ('hand.L','hand.R'):
        if hk not in tm or tm[hk] not in out: continue
        arr = out[tm[hk]]
        # angular change vs frame 0
        e = np.zeros(len(T))
        q0 = arr[0]
        for f in range(len(T)):
            d = abs(np.dot(arr[f], q0)); e[f] = 1.0 - min(1.0, d)
        # also frame-to-frame
        for f in range(1, len(T)):
            d = abs(np.dot(arr[f], arr[f-1])); e[f] = max(e[f], (1.0-min(1.0,d))*4)
        hand_energy[hk] = e

    # Amplify near-frozen primaries (head/hands/spine) so mapped channels actually move
    AMP_KEYS = {'head': 2.8, 'neck': 1.6, 'hand.L': 2.2, 'hand.R': 2.2, 'chest': 1.4, 'spine2': 1.3}
    if a.upright_hips or a.no_secondary:
        AMP_KEYS = {}  # amplify + tumbling STUDY fight upright locomotion
    if a.no_secondary:
        sec_specs = []
        print('SECONDARY skipped (--no-secondary)')
    for k, mul in AMP_KEYS.items():
        if k not in tm or tm[k] not in out: continue
        ni = tm[k]; arr = out[ni]; rest = primary_rest[ni]
        # measure max deviation
        mx = 0.0
        for f in range(len(T)):
            mx = max(mx, 1.0 - min(1.0, abs(np.dot(arr[f], rest))))
        if mx < 0.02:  # nearly frozen relative to rest — amplify deltas
            for f in range(len(T)):
                delta = _delta_from_rest(rest, arr[f])
                # scale rotation angle of delta
                # delta as quat; blend toward amplified
                # q = slerp(rest, local, mul) roughly via delta^mul approx slerp
                t = min(mul, 3.0)
                # convert: new = slerp(identity_delta applied, ...)
                # simpler: slerp(rest, arr[f], t) clamped
                arr[f] = _qslerp(rest, arr[f], t)
                arr[f] /= np.linalg.norm(arr[f])
            out[ni] = arr

    # Write secondary curves
    for ni, pk, mode, amt, meta in sec_specs:
        rest = sec_rest[ni]
        parent_ni = tm[pk]
        par_rest = primary_rest[parent_ni]
        arr = np.empty((len(T), 4))
        for f in range(len(T)):
            if mode == 'twist' or mode == 'follow':
                # partial copy of parent local delta onto secondary rest
                pdelta = _delta_from_rest(par_rest, out[parent_ni][f])
                # scale quat rotation: slerp(I, pdelta, amt)
                I = np.array([0.,0.,0.,1.])
                scaled = _qslerp(I, pdelta, amt)
                L = qmul(scaled, rest); L /= np.linalg.norm(L)
            elif mode == 'finger':
                # curl around local X (glTF) proportional to hand energy + sin phase
                en = float(hand_energy.get(pk, np.zeros(len(T)))[f])
                joint = (meta or {}).get('joint', 1)
                phase = 0.35 * joint + 0.15 * np.sin(T[f] * 6.0 + (0.4 if (meta or {}).get('side')=='R' else 0))
                ang = -(0.15 + en * 1.1 + phase) * amt  # curl inward
                # local X rotation quat
                half = ang * 0.5
                curl = np.array([np.sin(half), 0., 0., np.cos(half)])
                if 'Thumb' in ((meta or {}).get('name') or ''):
                    curl = np.array([0., np.sin(half*0.7), np.sin(half*0.4), np.cos(half*0.7)])
                    curl /= np.linalg.norm(curl)
                L = qmul(curl, rest); L /= np.linalg.norm(L)
            elif mode == 'toe':
                pdelta = _delta_from_rest(par_rest, out[parent_ni][f])
                I = np.array([0.,0.,0.,1.])
                scaled = _qslerp(I, pdelta, amt)
                L = qmul(scaled, rest); L /= np.linalg.norm(L)
            else:
                L = rest.copy()
            if f and np.dot(L, arr[f-1]) < 0: L = -L
            arr[f] = L
        out[ni] = arr
        tnodes.append(ni)
    # de-dupe tnodes preserving order
    seen=set(); tnodes[:] = [n for n in tnodes if not (n in seen or seen.add(n))]
    an_extras_sec = {'secondary': len(sec_specs), 'secondary_modes': sorted({m for _,_,m,_,_ in sec_specs})}
    print('SECONDARY', len(sec_specs), 'total_channels', len(tnodes), an_extras_sec)



    if a.upright_hips:
        print('UPRIGHT_HIPS applied in FK loop')

    # ---- append to target GLB ----
    js = tj; binb = bytearray(tb_)
    def add(arr, typ, mn=None, mx=None):
        while len(binb) % 4: binb.append(0)
        off = len(binb); data = arr.astype('<f4').tobytes(); binb.extend(data)
        js['bufferViews'].append({'buffer': 0, 'byteOffset': off, 'byteLength': len(data)})
        acc_ = {'bufferView': len(js['bufferViews'])-1, 'componentType': 5126, 'count': len(arr), 'type': typ}
        if mn is not None: acc_['min'] = mn; acc_['max'] = mx
        js['accessors'].append(acc_); return len(js['accessors'])-1
    ti_ = add(T.reshape(-1, 1), 'SCALAR', [float(T.min())], [float(T.max())])
    an = {'name': a.name or f'{a.clip}__retarget_ual', 'channels': [], 'samplers': [],
          'extras': {'source': f'{a.src}#{a.clip}', 'method': 'tools/roster/retarget_inject.py world-space rest-delta + secondary expand', 'mapped': {k: tj['nodes'][tm[k]].get('name') for k in keys}, 'secondary': an_extras_sec}}
    for n in tnodes:
        oi = add(out[n], 'VEC4'); an['samplers'].append({'input': ti_, 'output': oi, 'interpolation': 'LINEAR'})
        an['channels'].append({'sampler': len(an['samplers'])-1, 'target': {'node': n, 'path': 'rotation'}})
    if a.drop_frozen and js.get('animations'):
        from measure_glb import measure
        import tempfile
        rep = measure(a.tgt); frozen = {c['name'] for c in rep['clips'] if c['motion'] != 'MOVES'}
        js['animations'] = [x for x in js['animations'] if x.get('name') not in frozen]
    # Replace same-named clip if present (avoid duplicate Walk upright+old tumble)
    js.setdefault('animations', [])
    aname = an['name']
    js['animations'] = [x for x in js['animations'] if x.get('name') != aname]
    js['animations'].insert(0, an)
    while len(binb) % 4: binb.append(0)
    js['buffers'][0]['byteLength'] = len(binb)
    jb = json.dumps(js, separators=(',', ':')).encode()
    while len(jb) % 4: jb += b' '
    total = 12+8+len(jb)+8+len(binb)
    with open(a.out, 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, total)); f.write(struct.pack('<II', len(jb), 0x4E4F534A)); f.write(jb)
        f.write(struct.pack('<II', len(binb), 0x004E4942)); f.write(binb)
    print('RETARGET', a.tgt, '->', a.out, 'mapped', len(keys), '/', len(ORDER), keys if len(keys) < len(ORDER) else 'all')
if __name__ == '__main__': main()
