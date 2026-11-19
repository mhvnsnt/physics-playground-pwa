#!/usr/bin/env python3
"""solve_gaze.py — apply the gaze fix to every frame of a render-data
file and measure the gaze error before/after (centroid space).

Per frame, per eye:
  rest   = frame with all gaze channels zeroed -> iris centroid c0 and
           pure-channel response vectors rp (pitch up, per 0.30 rad) and
           ry (yaw out, per 0.30 rad), measured on THIS frame.
  target = c0 + rp * net_pitch_units + ry * net_yaw_units, where the net
           units come from the TRACKED blendshapes (net = Up-Down,
           Out-In). This is the centroid position the uncapped,
           non-cancelling driver response would have produced.
  before = centroid with the delivered channels (error vs target, mm).
  solve  = txEyePitch/txEyeYaw (bone radians) via the 2x2 response
           system: the tx channels share the drivers' axes, so
           response per radian = rp / 0.30 (resp. ry / 0.30); solve
           [rp ry] @ (w_p, w_y) = (target - c0) in the least-squares
           sense over the two dominant components, then verify by pose.
  after  = centroid with eyeLook* zeroed + txEye* applied (error, mm).

Writes the fixed frames' ch back into the output JSON and a report JSON
with per-frame errors + worst frames named.
Usage: solve_gaze.py <in.json> <out.json> <report.json>
"""
import json, sys, copy
import numpy as np

W = '/home/hatch/workspace/_mouth-tongue-physics-20261109/work'
sys.path.insert(0, W + '/src2')
import pass5, gaze

UPK = {'L': 'eyeLookUpLeft', 'R': 'eyeLookUpRight'}
OUTK = {'L': 'eyeLookOutLeft', 'R': 'eyeLookOutRight'}


def variant(frame, mods, zero=True):
    t = copy.deepcopy(frame)
    if zero:
        for k in list(t['ch'].keys()):
            if k.startswith('eyeLook') or k.startswith('txEye'):
                t['ch'][k] = 0.0
    t['ch'].update(mods)
    return t


def frame_gaze(frame, cfg):
    ch = frame['ch']
    (pl, yl), (pr, yr) = gaze.net_gaze(ch)
    nets = {'L': (pl, yl), 'R': (pr, yr)}
    rest = variant(frame, {})
    c0, _ = gaze.iris_centroids(rest, cfg)
    cb, _ = gaze.iris_centroids(frame, cfg)
    res = {}
    tx = {}
    for side in ('L', 'R'):
        rp_frame = variant(frame, {UPK[side]: 1.0})
        ry_frame = variant(frame, {OUTK[side]: 1.0})
        cp, _ = gaze.iris_centroids(rp_frame, cfg)
        cy, _ = gaze.iris_centroids(ry_frame, cfg)
        rp = (cp[side] - c0[side]) * 1000.0  # mm per 0.30 rad
        ry = (cy[side] - c0[side]) * 1000.0
        p_net, y_net = nets[side]
        tgt = c0[side] + (rp * p_net + ry * y_net) / 1000.0
        err_b = float(np.linalg.norm((cb[side] - tgt) * 1000.0))
        # solve tx (radians): response per rad = rp/0.30, ry/0.30 (mm/rad)
        A = np.stack([rp / 0.30, ry / 0.30], axis=1)  # 3x2 mm per rad
        bvec = (tgt - c0[side]) * 1000.0
        sol, *_ = np.linalg.lstsq(A, bvec, rcond=None)
        tx[side] = sol  # (pitch_rad, yaw_rad)
        res[side] = dict(target=tgt, err_before_mm=err_b, rp=rp, ry=ry)
    # apply tx and verify
    fixed = variant(frame, {})
    fixed['ch']['txEyePitchL'] = round(float(tx['L'][0]), 5)
    fixed['ch']['txEyeYawL'] = round(float(tx['L'][1]), 5)
    fixed['ch']['txEyePitchR'] = round(float(tx['R'][0]), 5)
    fixed['ch']['txEyeYawR'] = round(float(tx['R'][1]), 5)
    ca, _ = gaze.iris_centroids(fixed, cfg)
    for side in ('L', 'R'):
        res[side]['err_after_mm'] = float(
            np.linalg.norm((ca[side] - res[side]['target']) * 1000.0))
        res[side]['tx'] = [round(float(x), 4) for x in tx[side]]
    return fixed, res


def main():
    src, out_p, rep_p = sys.argv[1], sys.argv[2], sys.argv[3]
    data = json.load(open(src))
    cfg = dict(data.get('cfg') or {}); cfg.update(pass5.CFGX)
    rows = []
    worst_b = (0, None); worst_a = (0, None)
    for f in data['frames']:
        fixed, res = frame_gaze(f, cfg)
        f['ch'] = fixed['ch']
        eb = max(res['L']['err_before_mm'], res['R']['err_before_mm'])
        ea = max(res['L']['err_after_mm'], res['R']['err_after_mm'])
        if eb > worst_b[0]: worst_b = (eb, f['i'])
        if ea > worst_a[0]: worst_a = (ea, f['i'])
        rows.append(dict(i=f['i'],
                         L=dict(b=round(res['L']['err_before_mm'], 3),
                                a=round(res['L']['err_after_mm'], 3),
                                tx=res['L']['tx']),
                         R=dict(b=round(res['R']['err_before_mm'], 3),
                                a=round(res['R']['err_after_mm'], 3),
                                tx=res['R']['tx'])))
        if f['i'] % 50 == 0:
            print('gaze frame', f['i'], 'err max before %.2f after %.2f mm'
                  % (eb, ea), flush=True)
    json.dump(data, open(out_p, 'w'))
    rep = dict(worst_before=dict(mm=round(worst_b[0], 3), frame=worst_b[1]),
               worst_after=dict(mm=round(worst_a[0], 3), frame=worst_a[1]),
               mean_before_mm=round(float(np.mean(
                   [max(r['L']['b'], r['R']['b']) for r in rows])), 3),
               mean_after_mm=round(float(np.mean(
                   [max(r['L']['a'], r['R']['a']) for r in rows])), 3),
               rows=rows)
    json.dump(rep, open(rep_p, 'w'), indent=1)
    print('GAZE DONE worst before', rep['worst_before'],
          'worst after', rep['worst_after'],
          'mean', rep['mean_before_mm'], '->', rep['mean_after_mm'])


if __name__ == '__main__':
    main()
