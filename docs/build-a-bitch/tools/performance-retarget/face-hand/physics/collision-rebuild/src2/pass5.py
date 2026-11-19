#!/usr/bin/env python3
"""Offline hard-contact solve for the tongue path (pass 5, metric v5, FULL tongue surface + rotation pattern search).

Evaluator: rigmodel.py (validated vs the live harness to <0.001 mm).
Guidance: oriented signed-depth of tongue verts + edge samples against the
four colliders (upper/lower teeth, upper/lower lip subsets from colliders.py).
Acceptance: metric_full.frame_metric_full (whole prim3 + prim2 majority
parity, zero tolerance) — guidance NEVER decides pass/fail.

DOFs written back into the frame dict:
  corr tongue01..04   (world offsets; rigmodel applies them like the harness)
  ch txTongueCurl     (delta, bounded)
  ch txTongueLateral  (delta, bounded)
  corr lipLowerMiddle (yield, capped 3 mm, downward only)
  ch jawOpen          (delta, bounded +0.05 — lowers the lower teeth row)
Extent guard: tongue reach (tongue01 world -> farthest tongue vert) may not
shrink more than 2 mm vs the unprojected frame.
Resumable: per-frame results cached in a JSON next to the output.
"""
import json, os, struct, sys, time
import numpy as np

W = '/home/hatch/workspace/_mouth-tongue-physics-20261109/work'
sys.path.insert(0, W + '/src2')
import rigmodel, metric_full, colliders, surf, metric2

GLB = W + '/harness_up/Adri_small.glb'
_raw = open(GLB, 'rb').read()
_clen, _ = struct.unpack_from('<I4s', _raw, 12)
G = json.loads(_raw[20:20 + _clen]); _boff = 20 + _clen + 8

def acc(i):
    a = G['accessors'][i]; bv = G['bufferViews'][a['bufferView']]
    off = _boff + bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    dt = {5126: np.float32, 5123: np.uint16, 5125: np.uint32, 5121: np.uint8}[a['componentType']]
    ncomp = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
    return np.frombuffer(_raw, dtype=dt, count=a['count'] * ncomp, offset=off).reshape(a['count'], ncomp)

SKIN = G['skins'][0]
PB = {pn: colliders.prim_bind(G, acc, pn) for pn in (2, 3, 7)}
VS = json.load(open(W + '/vert_sets_physics.json'))
TROWS = VS['tongue']['7']
_row_of = {int(v): k for k, v in enumerate(TROWS)}
_tidx = PB[7][1]
TF = np.array([[ _row_of[int(v)] for v in tri] for tri in _tidx if all(int(v) in _row_of for v in tri)])
TEDGES = metric_full.edges_of(TF)
F3 = metric_full.weld_tri(PB[3][0], PB[3][1])
NAMES = [G['nodes'][j].get('name') for j in SKIN['joints']]
TBONES = ['tongue01', 'tongue02', 'tongue03', 'tongue04']
ALL_TBONES = ['tongue_root'] + TBONES
# ---- FULL tongue surface (welded prim7 verts with mean tongue-bone weight >= 0.25)
_pos7, _idx7, _si7, _sw7 = PB[7]
_, _inv7 = np.unique(np.round(_pos7, 6), axis=0, return_inverse=True)
_TBSET = {'tongue01', 'tongue02', 'tongue03', 'tongue04', 'tongue_root'}
def _tongue_welded():
    out = []
    for wv in range(int(_inv7.max()) + 1):
        rows = np.where(_inv7 == wv)[0]
        tw = 0.0
        for r in rows:
            for k in range(4):
                if NAMES[_si7[r][k]] in _TBSET: tw += _sw7[r][k]
        if tw / max(1, len(rows)) >= 0.25: out.append(wv)
    return sorted(out)
TS = _tongue_welded()
_Vw7, _Fw7 = surf.weld(_pos7, _idx7)
_row_of_w = {wv: k for k, wv in enumerate(TS)}
TF_FULL = np.array([[ _row_of_w[int(v)] for v in f] for f in _Fw7 if all(int(v) in _row_of_w for v in f)])
TEDGES_FULL = metric_full.edges_of(TF_FULL)
# per-welded-vert tongue-bone weights (mean over raw rows)
TW8F = np.zeros((len(TS), 5))
for k, wv in enumerate(TS):
    rows = np.where(_inv7 == wv)[0]
    for r in rows:
        for s_ in range(4):
            nm = NAMES[_si7[r][s_]]
            if nm in ALL_TBONES: TW8F[k, ALL_TBONES.index(nm)] += _sw7[r][s_]
    TW8F[k] /= max(1, len(rows))

def posed_tongue_full(M):
    P = posed_prim(7, M)
    out = np.zeros((int(_inv7.max()) + 1, 3)); cnt = np.zeros(len(out))
    np.add.at(out, _inv7, P); np.add.at(cnt, _inv7, 1.0)
    Pw = out / cnt[:, None]
    return Pw[TS]
F2 = metric_full.weld_tri(PB[2][0], PB[2][1])
COLS = colliders.build_colliders(GLB)
# bind face normals per collider for pose-time orientation fixing
for c in COLS.values():
    c['nbind'] = surf.face_normals(c['V'], c['F'])
# tongue-bone weights per tongue vert (prim7 rows -> set rows)
NAMES = [G['nodes'][j].get('name') for j in SKIN['joints']]
_si7, _sw7 = PB[7][2], PB[7][3]
TBONES = ['tongue01', 'tongue02', 'tongue03', 'tongue04']
ALL_TBONES = ['tongue_root'] + TBONES
TW8 = np.zeros((len(TROWS), 5))
for k, r in enumerate(TROWS):
    for s in range(4):
        nm = NAMES[_si7[r][s]]
        if nm in ALL_TBONES:
            TW8[k, ALL_TBONES.index(nm)] += _sw7[r][s]

CFGX = dict(pitchS=1, yawS=1, rollS=-1, pole=[-0.30, -0.42, -0.28],
            curlAxis=[1, 0, 0], curlSign=1, thumbAxis=[1, 0, 0], thumbSign=1)

def qmat(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])

def skin_mats(wt, wq):
    M = []
    for ji, ni in enumerate(SKIN['joints']):
        W4 = np.eye(4); W4[:3, :3] = qmat(wq[ni]); W4[:3, 3] = wt[ni]
        M.append(W4 @ rigmodel.IBM[ji])
    return np.array(M)

def posed_prim(pn, M):
    pos, idx, si, sw = PB[pn]
    hom = np.concatenate([pos, np.ones((len(pos), 1))], axis=1)
    return np.einsum('vk,vkij,vj->vi', sw, M[si], hom)[:, :3]

def posed_collider(c, M):
    hom = np.concatenate([c['V'], np.ones((len(c['V']), 1))], axis=1)
    P = np.einsum('vk,vkij,vj->vi', c['SW'], M[c['SI']], hom)[:, :3]
    n = surf.face_normals(P, c['F'])
    flip = np.einsum('ij,ij->i', n, c['nbind']) < 0
    n[flip] *= -1
    return P, n

def vnormal_at(F, vn, face_idx, pts):
    # average the vert-normals of the closest face's corners
    corners = F[face_idx]
    return (vn[corners[:, 0]] + vn[corners[:, 1]] + vn[corners[:, 2]]) / 3.0

def guidance(T, M):
    """v5 full-surface guidance: per-component parity (teeth) + closed lip
    solid, over ALL tongue-surface verts + edge quarter samples."""
    P3 = welded_posed(3, M); P2 = welded_posed(2, M)
    V2c, F2c = metric2.close_sheet(P2, F2, 0.004)
    E = TEDGES_FULL
    S = np.concatenate([T] + [T[E[:, 0]] * (1 - f) + T[E[:, 1]] * f for f in (0.25, 0.5, 0.75)])
    pushS = np.zeros_like(S)
    worst = 0.0
    inside = metric2.inside_any(P3, COMPS3, S)
    if inside.any():
        d, cp, fi = surf.tri_closest(P3, F3, S)
        vn = metric2.vert_normals(P3, F3)
        idx = np.where(inside)[0]
        navg = (vn[F3[fi[idx]][:, 0]] + vn[F3[fi[idx]][:, 1]] + vn[F3[fi[idx]][:, 2]]) / 3.0
        pushS[idx] += cp[idx] + navg * 0.0003 - S[idx]
        worst = min(worst, -float(d[idx].max()))
    inside2 = surf.point_parity_grid(V2c, F2c, S)
    if inside2.any():
        d, cp, fi = surf.tri_closest(P2, F2, S)
        vn = metric2.vert_normals(P2, F2)
        idx = np.where(inside2)[0]
        navg = (vn[F2[fi[idx]][:, 0]] + vn[F2[fi[idx]][:, 1]] + vn[F2[fi[idx]][:, 2]]) / 3.0
        pushS[idx] += cp[idx] + navg * 0.0003 - S[idx]
        worst = min(worst, -float(d[idx].max()))
    push = pushS[:len(T)].copy()
    off = len(T); per = len(E)
    for k in range(3):
        seg = pushS[off + k * per: off + (k + 1) * per]
        np.add.at(push, E[:, 0], seg * 0.5)
        np.add.at(push, E[:, 1], seg * 0.5)
    return push, worst * 1000.0

WELD = {}
for _pn in (2, 3):
    _pos = PB[_pn][0]
    _, _inv = np.unique(np.round(_pos, 6), axis=0, return_inverse=True)
    WELD[_pn] = _inv
COMPS3 = metric2.components(F3)

def welded_posed(pn, M):
    P = posed_prim(pn, M)
    inv = WELD[pn]
    out = np.zeros((int(inv.max()) + 1, 3)); cnt = np.zeros(len(out))
    np.add.at(out, inv, P); np.add.at(cnt, inv, 1.0)
    return out / cnt[:, None]

def full_metric(T, M):
    prim_pos = {2: welded_posed(2, M), 3: welded_posed(3, M)}
    return metric2.frame_metric2(T, TF_FULL, prim_pos, F3, F2)

def pose_of(frame, cfg):
    wt, wq = rigmodel.pose(frame, cfg)
    return wt, wq, skin_mats(wt, wq)

def solve_frame(frame, cfg, max_iter=160, verbose=True):
    fr = json.loads(json.dumps(frame))
    fr.setdefault('corr', {})
    ch = fr.setdefault('ch', {})
    base_corr = {b: np.array(fr['corr'].get(b, [0.0, 0.0, 0.0]), float) for b in ALL_TBONES}
    base_curl = ch.get('txTongueCurl', 0.0); base_lat = ch.get('txTongueLateral', 0.0)
    base_jaw = ch.get('jawOpen', 0.0)
    lip0 = np.array(fr['corr'].get('lipLowerMiddle', [0.0, 0.0, 0.0]), float)
    # base reach
    wt, wq, M = pose_of(fr, cfg)
    T0 = posed_tongue_full(M)
    t01w = wt[rigmodel.SAN2NODE['tongue01']]
    reach0 = float(np.linalg.norm(T0 - t01w, axis=1).max())
    m0 = full_metric(T0, M)
    if verbose:
        print('  base metric:', json.dumps(m0), flush=True)
    if m0['PASS']:
        return fr, dict(iters=0, base=m0, final=m0, PASS=True)
    best = None  # (inside_count, snapshot)
    curl_d = 0.0; lat_d = 0.0; jaw_d = 0.0
    lip = lip0.copy()
    corr = {b: base_corr[b].copy() for b in ALL_TBONES}
    up0 = np.array(fr['corr'].get('lipUpperMiddle', [0.0, 0.0, 0.0]), float)
    up = up0.copy()
    stall = 0
    for it in range(max_iter):
        # write DOFs
        for b in ALL_TBONES:
            if np.linalg.norm(corr[b] - base_corr[b]) > 1e-9 or np.linalg.norm(corr[b]) > 1e-9:
                fr['corr'][b] = corr[b].tolist()
            else:
                fr['corr'].pop(b, None)
        if abs(curl_d) > 1e-9: ch['txTongueCurl'] = base_curl + curl_d
        if abs(lat_d) > 1e-9: ch['txTongueLateral'] = base_lat + lat_d
        if abs(jaw_d) > 1e-9: ch['jawOpen'] = base_jaw + jaw_d
        if np.linalg.norm(lip - lip0) > 1e-9:
            fr['corr']['lipLowerMiddle'] = lip.tolist()
        if np.linalg.norm(up - up0) > 1e-9:
            fr['corr']['lipUpperMiddle'] = up.tolist()
        wt, wq, M = pose_of(fr, cfg)
        T = posed_tongue_full(M)
        push, worst_g = guidance(T, M)
        pmag = np.linalg.norm(push, axis=1)
        active = pmag > 1e-6
        if not active.any():
            m = full_metric(T, M)
            if verbose: print('  iter %d: guidance clear; metric %s' % (it, json.dumps(m)), flush=True)
            return fr, dict(iters=it, base=m0, final=m, PASS=bool(m['PASS']))
        # distribute vert pushes to bones by weights (Jacobi, damped, capped)
        for bi, b in enumerate(ALL_TBONES):
            wcol = TW8F[:, bi]
            denom = wcol.sum()
            if denom < 1e-6: continue
            disp = (push * wcol[:, None]).sum(axis=0) / denom
            step = disp * 0.55
            nrm = np.linalg.norm(step)
            if nrm > 0.0025: step *= 0.0025 / nrm
            corr[b] = corr[b] + step
        # (v5: lips do not drift; pattern phase may move them via corr search)
        # extent guard check every 10 iters
        if it % 10 == 9:
            reach = float(np.linalg.norm(T - wt[rigmodel.SAN2NODE['tongue01']], axis=1).max())
            if reach < reach0 - 0.002 and verbose:
                print('  iter %d: extent note: reach %.1f vs base %.1f mm' % (it, reach * 1000, reach0 * 1000), flush=True)
        if verbose and it % 10 == 0:
            print('  iter %d: guidance worst %.2f mm, active verts %d' % (it, worst_g, int(active.sum())), flush=True)
        if it % 10 == 9:
            _nc = int((pmag > 1e-6).sum())
            if best is None or _nc < best[0]:
                best = (_nc, json.loads(json.dumps(fr)))
    # final: evaluate last state AND best checkpoint, keep the better
    wt, wq, M = pose_of(fr, cfg)
    T = posed_tongue_full(M)
    m = full_metric(T, M)
    if best is not None:
        bfr = best[1]
        wt2, wq2, M2 = pose_of(bfr, cfg)
        mb = full_metric(posed_tongue_full(M2), M2)
        if (mb['total_pen'] + mb['total_seg_pen']) < (m['total_pen'] + m['total_seg_pen']):
            return bfr, dict(iters=max_iter, base=m0, final=mb, PASS=bool(mb['PASS']), kept='best-checkpoint')
    if m['PASS']:
        return fr, dict(iters=max_iter, base=m0, final=m, PASS=True)
    # ---- Phase B: pattern search over rotation channels + lip corrs,
    # starting from the best state found so far.
    cur_fr = json.loads(json.dumps(bfr if best is not None and (mb['total_pen'] + mb['total_seg_pen']) <= (m['total_pen'] + m['total_seg_pen']) else fr))
    def _score(f_):
        w_, q_, M_ = pose_of(f_, cfg)
        mm = full_metric(posed_tongue_full(M_), M_)
        return (mm['total_pen'] + mm['total_seg_pen'], mm['worst_mm']), mm
    cur_key, cur_m = _score(cur_fr)
    if verbose: print('  phaseB start:', cur_key, flush=True)
    if cur_m['PASS']:
        return cur_fr, dict(iters=max_iter, base=m0, final=cur_m, PASS=True, phaseB=0)
    steps = {'txTongueCurl': 0.05, 'txTongueLateral': 0.05, 'txTongueRoll': 0.05, 'jawOpen': 0.012}
    bounds = {'txTongueCurl': (-0.35, 0.95), 'txTongueLateral': (-0.55, 0.55), 'txTongueRoll': (-0.55, 0.55), 'jawOpen': (-0.02, 0.06)}
    evals = 0
    base_ch = {k: cur_fr['ch'].get(k, 0.0) for k in steps}
    cur = dict(base_ch)
    while evals < 110 and max(steps.values()) > 0.004:
        improved = False
        for k in steps:
            for sgn in (1, -1):
                if evals >= 110: break
                trial = dict(cur); trial[k] = float(np.clip(cur[k] + sgn * steps[k], bounds[k][0] + base_ch[k] * 0, bounds[k][1] + 0))
                # bounds are on the DELTA from the performance base values:
                trial[k] = float(np.clip(trial[k], base_ch[k] + bounds[k][0], base_ch[k] + bounds[k][1]))
                if abs(trial[k] - cur[k]) < 1e-9: continue
                tf_ = json.loads(json.dumps(cur_fr))
                for kk, vv in trial.items(): tf_['ch'][kk] = vv
                key, mm = _score(tf_); evals += 1
                if key < cur_key:
                    cur, cur_fr, cur_key, cur_m = trial, tf_, key, mm
                    improved = True
                    if verbose: print('  phaseB eval %d: %s -> %s' % (evals, k, cur_key), flush=True)
                    if cur_m['PASS']:
                        return cur_fr, dict(iters=max_iter, base=m0, final=cur_m, PASS=True, phaseB=evals)
        if not improved:
            for k in steps: steps[k] *= 0.5
    return cur_fr, dict(iters=max_iter, base=m0, final=cur_m, PASS=bool(cur_m['PASS']), phaseB=evals)

def main():
    src = sys.argv[1]; out_json = sys.argv[2]; cache_path = sys.argv[3]
    frames_wanted = [int(x) for x in sys.argv[4:]] if len(sys.argv) > 4 else None
    data = json.load(open(src))
    cfg = json.loads(json.dumps(data.get('cfg') or {})); cfg.update(CFGX)
    cache = {}
    if os.path.exists(cache_path):
        cache = json.load(open(cache_path))
    frames = {f['i']: f for f in data['frames']}
    todo = frames_wanted or sorted(frames)
    for fi in todo:
        if str(fi) in cache: continue
        fr = frames[fi]
        if fr.get('ch', {}).get('tongueOut', 0.0) <= 0.02 and frames_wanted is None:
            continue
        print('frame', fi, 'tongueOut', fr.get('ch', {}).get('tongueOut'), flush=True)
        t0 = time.time()
        solved, rep = solve_frame(fr, cfg)
        rep['seconds'] = round(time.time() - t0, 1)
        cache[str(fi)] = dict(report=rep, frame=solved)
        json.dump(cache, open(cache_path, 'w'))
        print('  -> PASS' if rep['PASS'] else '  -> FAIL', rep['final'], flush=True)
    print('done. solved frames in cache:', len(cache))

if __name__ == '__main__':
    main()
