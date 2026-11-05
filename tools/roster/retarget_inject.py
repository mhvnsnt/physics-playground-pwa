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
     'hips': [r'DEF-bip_pelvis', r'^hips$', r'DEF-hips', r'DEF-spine$', r'(mixamorig:)?Hips', r'^hip$', r'pelvis', r'root\.x', r'bip_pelvis', r'^spine$'],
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
            tover[ti] = L; out[ti][f] = L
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
          'extras': {'source': f'{a.src}#{a.clip}', 'method': 'tools/roster/retarget_inject.py world-space rest-delta', 'mapped': {k: tj['nodes'][tm[k]].get('name') for k in keys}}}
    for n in tnodes:
        oi = add(out[n], 'VEC4'); an['samplers'].append({'input': ti_, 'output': oi, 'interpolation': 'LINEAR'})
        an['channels'].append({'sampler': len(an['samplers'])-1, 'target': {'node': n, 'path': 'rotation'}})
    if a.drop_frozen and js.get('animations'):
        from measure_glb import measure
        import tempfile
        rep = measure(a.tgt); frozen = {c['name'] for c in rep['clips'] if c['motion'] != 'MOVES'}
        js['animations'] = [x for x in js['animations'] if x.get('name') not in frozen]
    js.setdefault('animations', []).insert(0, an)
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
