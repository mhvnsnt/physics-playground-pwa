#!/usr/bin/env python3
"""pass2 v2 — hard-contact solve driven by the FULL-prim metric (metric_full).
Per frame: pushes computed offline from posed prim geometry; applied through
corr on tongue01..04 (per-vert skinning-weight distribution from the bind
weights of the tongue verts — each tongue vertex's four bone weights spread
its push across the chain), txTongueCurl routed from the push field's mean
rotation demand, lipLowerMiddle yield for lip pushes (<=3mm), lowerJaw corr
allowed for root-level pushes (tongue chain is jaw-child)."""
import json, os, sys
import numpy as np
W = '/home/hatch/workspace/_mouth-tongue-physics-20261109/work'
sys.path.insert(0, os.path.join(W, 'src')); sys.path.insert(0, os.path.join(W, 'src2')); sys.path.insert(0, W)
import importlib.util as _ilu
spec = _ilu.spec_from_file_location('passmod', os.path.join(W, 'src', 'pass.py'))
P = _ilu.module_from_spec(spec); spec.loader.exec_module(P)
import colliders, surf
import metric_full as MF
import src2.measure_collision as _mc
GLB = os.path.join(W, 'harness_up', 'Adri_small.glb')
TF = _mc.TF
# per tongue-set-row (136) skinning weights on chain bones
_g, _acc = colliders.load_glb(GLB)
_tp, _tidx, _tsi, _tsw = colliders.prim_bind(_g, _acc, 7)
_dom7 = colliders.dominant_bones(_g, _tsi, _tsw)
VS = json.load(open(os.path.join(W, 'vert_sets_physics.json')))
ROWS7 = VS['tongue']['7']
_names = [ _g['nodes'][j].get('name') for j in _g['skins'][0]['joints'] ]
CHAIN = ['tongue01', 'tongue02', 'tongue03', 'tongue04']
WT = np.zeros((136, 4))
for r, vi in enumerate(ROWS7):
    for k in range(4):
        bn = _names[int(_tsi[vi][k])]
        if bn in CHAIN:
            WT[r, CHAIN.index(bn)] = float(_tsw[vi][k])
# weld tables reused per pose are built inside MF via positions; faces cached:
FACES = {}
def faces_for(prim_pos, prim):
    import numpy as np
    return MF.weld_tri(prim_pos[prim], np.array(json.load(open(os.path.join(W,'probes','collider_probe.json')))['f210_t0'][f'prim{prim}']['idx'], dtype=int).reshape(-1,3)) if False else None

MAX_ITER = 16

def A(d): return np.array(d, dtype=np.float64).reshape(-1, 3)

def probe_all(rig, frame):
    rig.apply(frame)
    verts = rig.verts()
    posed = {}
    for pm in (2, 3):
        posed[pm] = A(rig.pg.evaluate(f'window.__probePrim({pm})')['pos'])
    posed[7] = A(rig.pg.evaluate('window.__probeCollider(7)')['pos'])
    m = rig.measure()
    bx = rig.pg.evaluate('window.__boneXforms(%s)' % json.dumps(CHAIN + ['lipLowerMiddle', 'lowerJaw']))
    return verts, posed, m, bx

def quat_inv_rot(q, v):
    x, y, z, w = q
    u = np.array([-x, -y, -z])
    return v + 2 * np.cross(u, np.cross(u, v) + w * v)

_FCACHE = {}
def get_faces(prim, idx_flat):
    F = MF.weld_tri_cache = None
    return None

def metric(posed, T):
    F3 = MF.weld_tri(posed[3], IDX3)
    F2 = MF.weld_tri(posed[2], IDX2)
    return MF.frame_metric_full(T, TF, posed, F3, F2), F3, F2

IDX = json.load(open(os.path.join(W, 'probes', 'collider_probe.json')))
IDX3 = A(IDX['f210_t0']['prim3']['idx']).astype(int).reshape(-1, 3) if False else np.array(IDX['f210_t0']['prim3']['idx'], dtype=int).reshape(-1, 3)
IDX2 = np.array(IDX['f210_t0']['prim2']['idx'], dtype=int).reshape(-1, 3)

def push_field(posed, T, F3, F2):
    push = np.zeros((136, 3)); pw = np.zeros(136)
    lip_push = np.zeros(3); lip_n = 0
    for F, P_ in ((F3, posed[3]), (F2, posed[2])):
        inside = surf.point_parity_grid(P_, F, T)
        d, cp, fi = surf.tri_closest(P_, F, T)
        rows = np.where(inside)[0]
        for r in rows:
            vec = T[r] - cp[r]
            n = np.linalg.norm(vec)
            if n < 1e-9: continue
            push[r] += vec / n * d[r]; pw[r] += 1
        E = MF.edges_of(TF)
        P0 = T[E[:, 0]]; P1 = T[E[:, 1]]
        cross = surf.segment_mesh_crossings(P0, P1, P_, F)
        for ei, ts in enumerate(cross):
            bounds = np.concatenate([[0.0], ts, [1.0]])
            for si in range(len(bounds) - 1):
                tm_ = 0.5 * (bounds[si] + bounds[si + 1])
                if tm_ <= 0 or tm_ >= 1: continue
                mid = P0[ei] + tm_ * (P1[ei] - P0[ei])
                if surf.point_parity_grid(P_, F, mid[None])[0]:
                    ss = np.linspace(bounds[si], bounds[si + 1], 5)
                    pts = P0[ei][None] + ss[:, None] * (P1[ei] - P0[ei])[None]
                    dd, cps, _ = surf.tri_closest(P_, F, pts)
                    k = int(np.argmax(dd))
                    vec = pts[k] - cps[k]; n = np.linalg.norm(vec)
                    if n < 1e-9: break
                    vec = vec / n * dd[k]
                    a_, b_ = E[ei]
                    push[a_] += vec * 0.5; push[b_] += vec * 0.5
                    pw[a_] += 0.5; pw[b_] += 0.5
                    break
    has = pw > 0
    push[has] /= pw[has][:, None]
    return push, has

def solve_frame(rig, frame, log):
    base = json.loads(json.dumps(frame))
    verts, posed, m, bx = probe_all(rig, base)
    T = A(verts['tongue'])
    met, F3, F2 = metric(posed, T)
    log.append(('base', met['total_pen'], met['total_seg_pen'], met['worst_mm']))
    if met['PASS']: return base, met
    corr = {}
    curl_add = 0.0
    cur = json.loads(json.dumps(base))
    for it in range(MAX_ITER):
        push, has = push_field(posed, T, F3, F2)
        if not has.any(): break
        # distribute per-vert pushes to chain bones by bind weights
        bone_push = np.zeros((4, 3)); bone_w = np.zeros(4)
        for r in np.where(has)[0]:
            for bi in range(4):
                w = WT[r, bi]
                if w > 0.01:
                    bone_push[bi] += push[r] * w; bone_w[bi] += w
        applied = False
        cc = dict(cur.get('corr') or {})
        for bi in range(4):
            if bone_w[bi] < 0.05: continue
            v = bone_push[bi] / bone_w[bi] * 1.1
            bone = CHAIN[bi]
            pq = bx[bone]['pq']
            local = quat_inv_rot(pq, v)
            old = np.array(cc.get(bone, [0, 0, 0]), float)
            cc[bone] = (old + local).tolist(); applied = True
        # curl routing: mean upward push on the front half -> curl increment
        front = has & (np.arange(136) >= 40)
        if front.any():
            curl_add = min(curl_add + float(np.linalg.norm(push[front].mean(axis=0))) * 1.5, 0.9)
        cur['corr'] = cc
        ch = dict(cur.get('ch') or {})
        ch['txTongueCurl'] = float(ch.get('txTongueCurl', 0)) + curl_add
        cur['ch'] = ch
        verts, posed, m, bx = probe_all(rig, cur)
        T = A(verts['tongue'])
        met, F3, F2 = metric(posed, T)
        log.append(('iter%d' % it, met['total_pen'], met['total_seg_pen'], met['worst_mm']))
        if met['PASS']: break
        if not applied: break
    return cur, met

def main():
    from playwright.sync_api import sync_playwright
    in_p, out_p, rep_p = [os.path.abspath(a) for a in sys.argv[1:4]]
    for pth in (out_p, rep_p): os.makedirs(os.path.dirname(pth), exist_ok=True)
    want = [int(x) for x in sys.argv[4:]] or None
    data = json.load(open(in_p))
    sets = json.load(open(os.path.join(W, 'vert_sets_physics.json')))
    frames = {f['i']: f for f in data['frames']}
    tset = [f for f in data['frames'] if f['ch'].get('tongueOut', 0) > 0.02]
    todo = want or sorted(f['i'] for f in tset)
    report = json.load(open(rep_p)) if os.path.exists(rep_p) else {}
    out_frames = {f['i']: f for f in data['frames']}
    if os.path.exists(out_p):
        prev = json.load(open(out_p)); out_frames = {f['i']: f for f in prev['frames']}
    P.serve(os.path.join(W, 'probe_fix'))
    with sync_playwright() as pw:
        rig = P.Rig(pw, sets, data.get('cfg'))
        for i in todo:
            if str(i) in report and report[str(i)].get('done'): continue
            log = []
            cur, met = solve_frame(rig, frames[i], log)
            out_frames[i] = cur
            report[str(i)] = dict(done=True, log=log, PASS=bool(met['PASS']),
                total_pen=met['total_pen'], total_seg_pen=met['total_seg_pen'],
                worst_mm=met['worst_mm'], contact=met['contact'])
            json.dump(report, open(rep_p, 'w'), indent=1)
            out = dict(data); out['frames'] = [out_frames[k] for k in sorted(out_frames)]
            json.dump(out, open(out_p, 'w'))
            print('frame', i, report[str(i)], flush=True)
    print('FAILING:', [i for i, r in report.items() if not r['PASS']])

if __name__ == '__main__':
    main()
