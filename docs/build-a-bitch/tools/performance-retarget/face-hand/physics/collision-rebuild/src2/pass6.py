#!/usr/bin/env python3
"""pass6 — hard-contact tongue solve, metric v5 (per-component parity).

Changes vs pass5 (root-caused from the pass5 f244 run):
1. Phase A Jacobi NO LONGER dilutes: per-bone step = weighted mean over
   ACTIVE samples only (pass5 divided by the total weight incl. inactive
   verts; guidance worst never moved in 160 iters). Steps are also applied
   in corr-PARENT space: corr values are rotated into parent space by the
   pose evaluator, so desired world offsets are converted with the parent
   rest world quat before accumulation.
2. Keep-best snapshot every iteration on guidance score
   (active_count, depth_sum) — cheap, no full-metric evals in the loop.
3. Phase B pattern search covers corr components (tongue_root..04 x/y/z)
   AND channels (txTongueCurl/Lateral/Roll, jawOpen), objective =
   (total_pen + total_seg_pen, depth_sum_of_penetrating_verts).
4. Warm start: --warm cache.json seeds each frame's DOFs from a previous
   solve (temporal continuity across the sweep).
Acceptance stays metric2.frame_metric2 via pass5.full_metric: PASS =
0 penetrating verts AND 0 penetrating edge spans (teeth per-component
parity + closed lip solid), full 131-vert tongue surface.
"""
import json, os, sys, time
import numpy as np

W = '/home/hatch/workspace/_mouth-tongue-physics-20261109/work'
sys.path.insert(0, W + '/src2')
import pass5, rigmodel, surf, metric2, sets_pose

ALL_TBONES = pass5.ALL_TBONES
TW8F = pass5.TW8F
TS = pass5.TS
TEDGES_FULL = pass5.TEDGES_FULL

# parent-space conversion: parent rest world quats per tongue bone
_LIPREF = [None]   # per-frame lip-rest tongue surface (finisher)
_LIPMASK = None    # per-frame mask: tongue verts inside the lip solid at rest
_WORST_LIP_VERTS = frozenset((29, 42))  # welded surface verts with the
# deepest rest-state lip-solid overlap (2.4/2.5mm): the two verts the
# vertical-only lip yield cannot separate (finisher finding, f300)

PARENT_Q = {}
for b in ALL_TBONES:
    node = rigmodel.SAN2NODE[b]
    par = rigmodel.PARENT[node]
    PARENT_Q[b] = rigmodel.REST_WQ[par] if par is not None else np.array([0., 0., 0., 1.])

def qrot(q, v):
    # rotate vector v by quaternion q (x,y,z,w)
    qv = np.array([q[0], q[1], q[2]]); w = q[3]
    return v + 2.0 * np.cross(qv, np.cross(qv, v) + w * v)

def depth_sum(T, M):
    """Sum of surface distances of penetrating tongue verts (guidance-grade
    objective for pattern search tie-breaking)."""
    P3 = pass5.welded_posed(3, M); P2 = pass5.welded_posed(2, M)
    tot = 0.0
    ins = metric2.inside_any(P3, pass5.COMPS3, T)
    if ins.any():
        d, _, _ = surf.tri_closest(P3, pass5.F3, T)
        tot += float(d[ins].sum())
    V2c, F2c = metric2.close_sheet(P2, pass5.F2, 0.004)
    ins2 = surf.point_parity_grid(V2c, F2c, T)
    if ins2.any():
        d2, _, _ = surf.tri_closest(P2, pass5.F2, T)
        tot += float(d2[ins2].sum())
    if _LIPREF[0] is not None and _LIPMASK is not None and _LIPMASK.any():
        d3, _, _ = surf.tri_closest(P2, pass5.F2, T)
        pen3 = _LIPMASK & (d3 < 0.0012)
        if pen3.any():
            vert_pen = (~_WORST_LIP_VERTS) & pen3
            if vert_pen.any():
                tot += 1000.0 * float(vert_pen.sum())
            worst_pen = _WORST_LIP_VERTS & pen3
            if worst_pen.any():
                push_lip = (T[worst_pen] - _LIPREF[0][worst_pen])
                tot += float(np.linalg.norm(push_lip, axis=1).sum())
    return tot

def score(fr, cfg):
    wt, wq, M = pass5.pose_of(fr, cfg)
    T = pass5.posed_tongue_full(M)
    m = pass5.full_metric(T, M)
    key = (m['total_pen'] + m['total_seg_pen'], round(depth_sum(T, M) * 1000, 3))
    return key, m, T, M

def extent_of(T, M, wt):
    """Tongue extent: farthest tongue-surface vert from the tongue01 joint,
    plus the surface's min-Y (hang) and forward reach — sanity anchors vs
    the performance base (a solve that moves the tongue volume out of the
    head volume entirely is not a drape)."""
    t01 = wt[rigmodel.SAN2NODE['tongue01']]
    return dict(reach=float(np.linalg.norm(T - t01, axis=1).max()),
                centroid=T.mean(0), ymin=float(T[:, 1].min()),
                zmax=float(T[:, 2].max()))

def apply_state(fr, corr, chd, lip=None):
    fr['corr'] = {b: np.asarray(corr[b], float).tolist() for b in ALL_TBONES
                  if np.linalg.norm(corr[b]) > 1e-9}
    if lip is not None and np.linalg.norm(lip) > 1e-9:
        fr['corr']['lipLowerMiddle'] = np.asarray(lip, float).tolist()
    for k, v in chd.items():
        if abs(v) > 1e-9:
            fr['ch'][k] = v
    return fr

def guidance_full(T, M):
    """pass5.guidance pushes + lip-sample fraction of total push."""
    push, worst = pass5.guidance(T, M)
    P3 = pass5.welded_posed(3, M); P2 = pass5.welded_posed(2, M)
    E = pass5.TEDGES_FULL
    S = np.concatenate([T] + [T[E[:, 0]] * (1 - f) + T[E[:, 1]] * f
                              for f in (0.25, 0.5, 0.75)])
    V2c, F2c = metric2.close_sheet(P2, pass5.F2, 0.004)
    inlip = surf.point_parity_grid(V2c, F2c, S)
    inteeth = metric2.inside_any(P3, pass5.COMPS3, S)
    return push, worst, inlip, inteeth

def guidance_both(T, M, lmin, lmax):
    """guidance incl. the LIP-YIELD routing: lip-solid samples push the
    LIP-side bones (lipLowerMiddle gets the descent share), teeth-sample
    pushes stay on the tongue. Returns (push131, worst, lipfrac)."""
    push, worst, inlip, inteeth = guidance_full(T, M)
    E = pass5.TEDGES_FULL
    lipdesc = np.clip((lmax[1] - lmin[1]) * 1000 * 0.5, 0.0, 3.0) / 1000.0
    return push, worst, lipdesc

def guidance_split(T, M):
    """pass5.guidance + the lip-sample fraction of the total push
    magnitude (samples inside the closed lip solid vs teeth solids)."""
    push, worst = pass5.guidance(T, M)
    P3 = pass5.welded_posed(3, M); P2 = pass5.welded_posed(2, M)
    E = pass5.TEDGES_FULL
    S = np.concatenate([T] + [T[E[:, 0]] * (1 - f) + T[E[:, 1]] * f
                              for f in (0.25, 0.5, 0.75)])
    V2c, F2c = metric2.close_sheet(P2, pass5.F2, 0.004)
    inlip = int(surf.point_parity_grid(V2c, F2c, S).sum())
    inteeth = int(metric2.inside_any(P3, pass5.COMPS3, S).sum())
    tot = inlip + inteeth
    return push, worst, (inlip / tot if tot else 0.0)

def solve_frame(frame, cfg, warm=None, max_iter=150, verbose=True):
    fr = json.loads(json.dumps(frame))
    fr.setdefault('corr', {}); fr.setdefault('ch', {})
    base_corr = {b: np.array(fr['corr'].get(b, [0., 0., 0.]), float) for b in ALL_TBONES}
    base_ch = {k: fr['ch'].get(k, 0.0) for k in
               ('txTongueCurl', 'txTongueLateral', 'txTongueRoll', 'jawOpen')}
    corr = {b: base_corr[b].copy() for b in ALL_TBONES}
    chd = dict(base_ch)
    if warm is not None:
        for b in ALL_TBONES:
            if b in warm.get('corr', {}):
                corr[b] = np.array(warm['corr'][b], float)
        for k in base_ch:
            if k in warm.get('ch', {}):
                chd[k] = warm['ch'][k]
    wt, wq, M = pass5.pose_of(apply_state(json.loads(json.dumps(fr)), corr, chd), cfg)
    T0 = pass5.posed_tongue_full(M)
    m0 = pass5.full_metric(T0, M)
    ext0 = extent_of(T0, M, wt)
    if verbose: print('  base metric:', json.dumps(m0), flush=True)
    if m0['PASS']:
        return fr, dict(iters=0, base=m0, final=m0, PASS=True)

    def sane(T, wt_):
        e = extent_of(T, None, wt_)
        return (abs(e['reach'] - ext0['reach']) <= 0.004 and
                np.linalg.norm(e['centroid'] - ext0['centroid']) <= 0.006 and
                abs(e['ymin'] - ext0['ymin']) <= 0.006 and
                abs(e['zmax'] - ext0['zmax']) <= 0.004)
    # ---------- Phase A: undiluted Jacobi in world space ----------
    # guidance incl. lip yield (finisher): pass5.guidance pushes tongue
    # verts out of the CLOSED LIP SOLID too — pushing the tongue out
    # through the lip sheet is impossible (the sheet wraps it); instead
    # the fraction of each push that comes from lip-solid samples is
    # routed to the lip: the lip descends by that fraction while the
    # tongue keeps the teeth-directed part. (Depth-correct alternative
    # to a pure tongue escape.)
    lipA = np.array(fr['corr'].get('lipLowerMiddle', [0., 0., 0.]), float)
    lipA0 = lipA.copy()
    lipAdir = np.array([0.0, -1.0, 0.35]); lipAdir /= np.linalg.norm(lipAdir)
    best = None  # (active_count, depth_sum, corr snapshot, chd snapshot)
    stall = 0
    for it in range(max_iter):
        apply_state(fr, corr, chd, lipA)
        wt, wq, M = pass5.pose_of(fr, cfg)
        T = pass5.posed_tongue_full(M)
        push, worst_g, lipfrac = guidance_split(T, M)
        if lipfrac > 0.02 and np.linalg.norm(lipA - lipA0) < 0.003:
            _lm = sets_pose.posed_sets(['lipLowerAll'], M)['lipLowerAll']
            _span = float(_lm[:, 1].max() - _lm[:, 1].min())
            lipA = lipA + lipAdir * min(0.0004 * lipfrac * 10 *
                                        max(_span / 0.012, 0.5), 0.0008)
        pmag = np.linalg.norm(push, axis=1)
        active = pmag > 1e-6
        nact = int(active.sum())
        if nact == 0:
            break
        dsum = float(pmag[active].sum())
        if not sane(T, wt):
            if verbose and it % 20 == 0:
                print('  A iter %d: INSANE pose (extent drift) — pushes rejected' % it, flush=True)
            corr = {b: corr[b] * 0.6 for b in ALL_TBONES}
            stall += 1
            if stall > 60: break
            continue
        if best is None or (nact, dsum) < (best[0], best[1]):
            best = (nact, dsum, {b: corr[b].copy() for b in ALL_TBONES}, dict(chd), lipA.copy())
            stall = 0
        else:
            stall += 1
        if verbose and it % 20 == 0:
            print('  A iter %d: active %d depth-sum %.2f mm worst %.2f' %
                  (it, nact, dsum * 1000, worst_g), flush=True)
        if stall > 60:
            break
        for bi, b in enumerate(ALL_TBONES):
            wcol = TW8F[:, bi]
            aw = wcol * active
            denom = aw.sum()
            if denom < 1e-6: continue
            disp = (push * aw[:, None]).sum(axis=0) / denom
            step = disp * 0.85
            nrm = np.linalg.norm(step)
            if nrm > 0.0015: step *= 0.0015 / nrm
            corr[b] = corr[b] + qrot(PARENT_Q[b], step)
    if best is not None:
        corr = {b: best[2][b].copy() for b in ALL_TBONES}; chd = dict(best[3])
        lipA = best[4].copy()
    apply_state(fr, corr, chd, lipA)
    cur_key, cur_m, _T, _M = score(fr, cfg)
    _wt, _wq, _ = pass5.pose_of(fr, cfg)
    if not sane(_T, _wt):
        # Phase A ended insane (shouldn't happen: snapshots are sanity-gated)
        corr = {b: base_corr[b].copy() for b in ALL_TBONES}; chd = dict(base_ch)
        lipA = lipA0.copy()
        apply_state(fr, corr, chd, lipA)
        cur_key, cur_m, _T, _M = score(fr, cfg)
    # ---- Phase A2 (finisher): channel-variant probes from the Phase A
    # endpoint. The Jacobi endpoint is a LOCAL minimum in corr space;
    # big txTongueCurl moves (the visible drape) leave it. Cheap: a
    # handful of full-metric evals; keep the best sane state.
    if not cur_m['PASS']:
        for dc in (0.15, 0.3, 0.45, -0.15):
            tch = dict(chd); tch['txTongueCurl'] = float(np.clip(
                chd.get('txTongueCurl', 0.0) + dc, -0.35, 1.75))
            tf = apply_state(json.loads(json.dumps(fr)), corr, tch, lipA)
            k2, m2, T2, _M2 = score(tf, cfg)
            w2, _, _ = pass5.pose_of(tf, cfg)
            if sane(T2, w2) and k2 < cur_key:
                chd, cur_key, cur_m = tch, k2, m2
                if verbose: print('  A2 curl %+0.2f -> %s' % (dc, k2), flush=True)
                if m2['PASS']:
                    out = apply_state(json.loads(json.dumps(fr)), corr, chd)
                    return out, dict(iters='A2', base=m0, final=m2, PASS=True)
    # ---- Phase A3 (finisher): lip-yield probes from the current state.
    # The lower lip yields under the tongue (PR #152's own mechanism,
    # LIP_DESCENT_CAP 4mm); descending it clears the lip-solid spans the
    # tongue alone cannot exit without escaping.
    if not cur_m['PASS']:
        _lipA = lipA.copy()
        _dirA = np.array([0.0, -1.0, 0.35]); _dirA /= np.linalg.norm(_dirA)
        for amt in (0.001, 0.002, 0.003):
            tl = _lipA + amt * _dirA
            tf = apply_state(json.loads(json.dumps(fr)), corr, chd, tl)
            k2, m2, T2, _M2 = score(tf, cfg)
            w2, _, _ = pass5.pose_of(tf, cfg)
            if sane(T2, w2) and k2 < cur_key:
                fr['corr']['lipLowerMiddle'] = tl.tolist()
                _lipA = tl
                cur_key, cur_m = k2, m2
                if verbose: print('  A3 lip %.1fmm -> %s' % (amt * 1000, k2), flush=True)
                if m2['PASS']:
                    out = apply_state(json.loads(json.dumps(fr)), corr, chd, tl)
                    return out, dict(iters='A3', base=m0, final=m2, PASS=True)
    if verbose: print('  phaseA done:', cur_key, json.dumps(cur_m), flush=True)
    if cur_m['PASS']:
        return fr, dict(iters='A', base=m0, final=cur_m, PASS=True)
    # ---------- Phase B: pattern search over corr + channels ----------
    steps_c = 0.0012
    steps_ch = {'txTongueCurl': 0.06, 'txTongueLateral': 0.06,
                'txTongueRoll': 0.06, 'jawOpen': 0.015}
    bounds_ch = {'txTongueCurl': (-0.35, 0.95), 'txTongueLateral': (-0.55, 0.55),
                 'txTongueRoll': (-0.55, 0.55), 'jawOpen': (-0.02, 0.06)}
    corr_cap = 0.030  # 30 mm max corr excursion from performance base
    def trial_ok(tf):
        key, mm, Tt, Mt = score(tf, cfg)
        wt_, wq_, _ = pass5.pose_of(tf, cfg)
        return key, mm, sane(Tt, wt_)

    global _LIPREF, _LIPMASK
    _LIPREF[0] = T0
    _LIPMASK = None
    try:
        _wt0, _wq0, _M0 = pass5.pose_of(json.loads(json.dumps(fr)), cfg)
        _P2r = pass5.welded_posed(2, _M0)
        _V2r, _F2r = metric2.close_sheet(_P2r, pass5.F2, 0.004)
        _LIPMASK = surf.point_parity_grid(_V2r, _F2r, T0)
    except Exception:
        _LIPMASK = None
    if _LIPMASK is None:
        _LIPMASK = np.zeros(len(T0), dtype=bool)
    lip0 = lipA.copy()
    lip = lip0.copy()
    lip_dir = np.array([0.0, -1.0, 0.35]); lip_dir /= np.linalg.norm(lip_dir)
    LIP_CAP = 0.003
    step_lip = 0.0006
    evals = 0
    cur_corr = {b: corr[b].copy() for b in ALL_TBONES}
    cur_ch = dict(chd)
    while evals < 200 and (steps_c > 0.00015 or max(steps_ch.values()) > 0.008):
        improved = False
        # corr coordinates
        for b in ALL_TBONES:
            for ax in range(3):
                for sgn in (1, -1):
                    if evals >= 200: break
                    trial_corr = {k: v.copy() for k, v in cur_corr.items()}
                    trial_corr[b][ax] += sgn * steps_c
                    if np.linalg.norm(trial_corr[b] - base_corr[b]) > corr_cap: continue
                    tf = apply_state(json.loads(json.dumps(fr)), trial_corr, cur_ch, lip)
                    key, mm, ok = trial_ok(tf); evals += 1
                    if ok and key < cur_key:
                        cur_corr, cur_key, cur_m = trial_corr, key, mm
                        improved = True
                        if verbose: print('  B eval %d: corr %s[%d]%+d -> %s' %
                                          (evals, b, ax, sgn, cur_key), flush=True)
                        if mm['PASS']:
                            out = apply_state(json.loads(json.dumps(fr)), cur_corr, cur_ch, lip)
                            return out, dict(iters='B%d' % evals, base=m0, final=mm, PASS=True)
        # lip-yield coordinate (finisher): the lower lip descends under
        # the resting tongue — the tissue gives way instead of the
        # tongue phasing through it.
        for sgn in (1, -1):
            if evals >= 200: break
            trial_lip = lip + sgn * step_lip * lip_dir
            if np.linalg.norm(trial_lip - lip0) > LIP_CAP: continue
            tf = apply_state(json.loads(json.dumps(fr)), cur_corr, cur_ch, trial_lip)
            key, mm, ok = trial_ok(tf); evals += 1
            if ok and key < cur_key:
                lip, cur_key, cur_m = trial_lip, key, mm
                improved = True
                step_lip = max(step_lip * 0.6, 0.00012)
                if verbose: print('  B eval %d: lip yield %+d -> %s' %
                                  (evals, sgn, cur_key), flush=True)
                if mm['PASS']:
                    out = apply_state(json.loads(json.dumps(fr)), cur_corr, cur_ch, lip)
                    return out, dict(iters='B%d' % evals, base=m0, final=mm, PASS=True)
        # channel coordinates
        for k in steps_ch:
            for sgn in (1, -1):
                if evals >= 200: break
                trial_ch = dict(cur_ch)
                trial_ch[k] = float(np.clip(cur_ch[k] + sgn * steps_ch[k],
                                            base_ch[k] + bounds_ch[k][0],
                                            base_ch[k] + bounds_ch[k][1]))
                if abs(trial_ch[k] - cur_ch[k]) < 1e-9: continue
                tf = apply_state(json.loads(json.dumps(fr)), cur_corr, trial_ch, lip)
                key, mm, ok = trial_ok(tf); evals += 1
                if ok and key < cur_key:
                    cur_ch, cur_key, cur_m = trial_ch, key, mm
                    improved = True
                    if verbose: print('  B eval %d: ch %s%+d -> %s' %
                                      (evals, k, sgn, cur_key), flush=True)
                    if mm['PASS']:
                        out = apply_state(json.loads(json.dumps(fr)), cur_corr, cur_ch, lip)
                        return out, dict(iters='B%d' % evals, base=m0, final=mm, PASS=True)
        if not improved:
            steps_c *= 0.5
            for k in steps_ch: steps_ch[k] *= 0.5
    out = apply_state(json.loads(json.dumps(fr)), cur_corr, cur_ch, lip)
    return out, dict(iters='B%d' % evals, base=m0, final=cur_m, PASS=bool(cur_m['PASS']))

_NSHARDS = [1]

def tile(vals, n, k):
    # contiguous balanced shards
    q, r = divmod(len(vals), n)
    parts, i = [], 0
    for j in range(n):
        sz = q + (1 if j < r else 0)
        parts.append(vals[i:i + sz]); i += sz
    return parts[k] if k < len(parts) else []

def main():
    src, out_json, cache_path = sys.argv[1], sys.argv[2], sys.argv[3]
    frames_wanted = [int(x) for x in sys.argv[4:]] if len(sys.argv) > 4 else None
    data = json.load(open(src))
    cfg = json.loads(json.dumps(data.get('cfg') or {})); cfg.update(pass5.CFGX)
    cache = {}
    if os.path.exists(cache_path):
        cache = json.load(open(cache_path))
    import glob as _glob
    sibs = _glob.glob(os.path.join(W, 'probes', 'pass6_cache*.json'))
    cache_path = os.path.abspath(cache_path)
    ow = os.environ.get('PASS6_OWN')
    if ow:
        keep_tag = ('_w' if ow == 'w' else '_t')
        sibs = [x for x in sibs
                if os.path.abspath(x) == cache_path
                or keep_tag in os.path.basename(x)]
    for sib in sorted(sibs):
        sp = sib
        if os.path.abspath(sp) != cache_path:
            try:
                sib_cache = json.load(open(sp))
            except Exception:
                continue
            for k in sib_cache:
                if k not in cache:
                    cache[k] = sib_cache[k]
    frames = {f['i']: f for f in data['frames']}
    if os.environ.get('PASS6_SHARD'):
        _n, _k = (int(x) for x in os.environ['PASS6_SHARD'].split('/'))
        _NSHARDS[0] = _n
        cands = sorted(frames) if frames_wanted is None else sorted(frames_wanted)
        if os.environ.get('PASS6_TONGUE_ONLY'):
            data_f = {f['i']: f for f in data['frames']}
            cands = [fi for fi in cands
                     if data_f[fi].get('ch', {}).get('tongueOut', 0.0) > 0.02]
        frames_wanted = tile(cands, _n, _k)
        print('shard %d/%d: %d frames %s' % (_k, _n, len(frames_wanted),
              frames_wanted[:3]), flush=True)
    todo = frames_wanted or sorted(frames)
    last_warm = None
    for fi in todo:
        if str(fi) in cache: 
            last_warm = cache[str(fi)]['frame']
            continue
        fr = frames[fi]
        if fr.get('ch', {}).get('tongueOut', 0.0) <= 0.02 and frames_wanted is None:
            continue
        print('frame', fi, 'tongueOut', fr.get('ch', {}).get('tongueOut'), flush=True)
        t0 = time.time()
        warm = None
        if last_warm is not None and (_NSHARDS[0] == 1 or
                                      os.environ.get('PASS6_WARM_SHARD')):
            warm = {'corr': last_warm.get('corr', {}),
                    'ch': {k: last_warm['ch'][k] for k in
                           ('txTongueCurl', 'txTongueLateral', 'txTongueRoll', 'jawOpen')
                           if k in last_warm.get('ch', {})}}
        solved, rep = solve_frame(fr, cfg, warm=warm)
        rep['seconds'] = round(time.time() - t0, 1)
        cache[str(fi)] = dict(report=rep, frame=solved)
        json.dump(cache, open(cache_path, 'w'))
        last_warm = solved
        print('  -> PASS' if rep['PASS'] else '  -> FAIL', rep['final'], flush=True)
    print('done. solved frames in cache:', len(cache))

if __name__ == '__main__':
    main()
