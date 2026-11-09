#!/usr/bin/env python3
"""verify.py — the delta table: achieved (measured on the posed rig by the
harness) vs target (the source measurement table), per beat.

Metrics (all IOD units unless noted):
  mouth height err   (achieved opening above rest) - (source mouth_h)
  mouth width err    (achieved width above rest)  - (source width above neutral)
  corner{R,L} err    |achieved corner offset - source corner offset| (head frame)
  palm angle err     angle between achieved and source palm normals (deg)
  tip-corner dist    achieved index-fingertip to her right mouth corner (IOD)

Usage: python3 verify.py <achieved.json> <source_measurements.json> <responses.json> <out.md>
"""
import json, sys
import numpy as np
from scipy.spatial.transform import Rotation as Rot

BEATS = [(0.0, 2.3, 'cup'), (2.3, 4.8, 'away'), (4.8, 6.2, 'hook'),
         (6.2, 12.0, 'pull'), (12.0, 12.6, 'return'), (12.6, 99.0, 'cup2')]


def beat_of(t):
    for a, b, n in BEATS:
        if a <= t < b:
            return n
    return 'cup2'


def main():
    ach_p, meas_p, resp_p, out_p = sys.argv[1:5]
    A = {int(k): v for k, v in json.load(open(ach_p)).items()}
    M = {f['i']: f for f in json.load(open(meas_p))['frames']}
    R = json.load(open(resp_p))
    iod = R['adri_iod_m']
    fps = 30.0

    def lip_h(m):
        return float(np.linalg.norm(np.array(m['lipUp']) - np.array(m['lipLow']))) / iod

    def mouth_w(m):
        return float(np.linalg.norm(np.array(m['cL']) - np.array(m['cR']))) / iod

    neut = R['neutral']
    h0, w0 = lip_h(neut), mouth_w(neut)
    mw_neutral = float(np.median([f['mouth_w'] for f in M.values()
                                  if f.get('beat') == 'cup' and 'mouth_w' in f]))
    _nm = R['neutral']
    _eL, _eR = np.array(_nm['eyeL']), np.array(_nm['eyeR'])
    _em0 = (_eL + _eR) / 2
    _Xn = (_eL - _eR) / np.linalg.norm(_eL - _eR)
    _up = _em0 - np.array(_nm['lipLow'])
    _Yn = _up - _Xn * np.dot(_up, _Xn)
    _Yn = _Yn / np.linalg.norm(_Yn)
    _Zn = np.cross(_Xn, _Yn)
    RAX = np.stack([_Xn, _Yn, _Zn], axis=1)
    Rq0 = Rot.from_quat(_nm['headQ']).as_matrix()

    def raw_off(a, key):
        Rq = Rot.from_quat(a['headQ']).as_matrix()
        axes = (Rq @ Rq0.T) @ RAX
        em = (np.array(a['eyeL']) + np.array(a['eyeR'])) / 2
        return axes.T @ (np.array(a[key]) - em) / iod

    neut_off = {k: np.median([raw_off(A[j], k) for j in sorted(A)[:15]], axis=0)
                for k in ('cL', 'cR')}

    rows = []
    for i in sorted(A):
        a, m = A[i], M[i]
        r = {'i': i, 'beat': beat_of(i / fps)}
        if 'mouth_h' in m:
            r['h_err'] = (lip_h(a) - h0) - m['mouth_h']
        if 'mouth_w' in m:
            r['w_err'] = (mouth_w(a) - w0) - (m['mouth_w'] - mw_neutral)
        for side, key, cn in (('R', 'cR', 'cornerR_off'), ('L', 'cL', 'cornerL_off')):
            if cn in m:
                tgt = np.array(m[cn], float)
                ach_c = raw_off(a, key) - neut_off[key]
                r[f'c{side}_err'] = float(np.linalg.norm(ach_c - tgt))
        if m.get('palm_n'):
            pn = np.array(m['palm_n'])
            pa = np.array(a['palmCam'])
            c = np.clip(np.dot(pn, pa) / (np.linalg.norm(pn) * np.linalg.norm(pa) + 1e-12), -1, 1)
            r['palm_err'] = float(np.degrees(np.arccos(c)))
        i2, i3 = np.array(a['idx2']), np.array(a['idx3'])
        seg = i3 - i2
        tip = i3 + seg / (np.linalg.norm(seg) + 1e-12) * np.linalg.norm(seg)
        r['tip_corner'] = float(np.linalg.norm(tip - np.array(a['cR']))) / iod
        rows.append(r)

    def agg(sel, k):
        v = [r[k] for r in sel if k in r]
        return (float(np.mean(np.abs(v))), float(np.max(np.abs(v)))) if v else (float('nan'),) * 2

    lines = ['# Delta table — achieved vs source target (IOD units; palm in degrees)',
             '',
             '| beat | n | mouth_h err mean/max | mouth_w err mean/max | cornerR err mean/max | '
             'cornerL err mean/max | palm err mean/max (deg) | tip-corner med (IOD) |',
             '|---|---|---|---|---|---|---|---|']
    for _, _, name in BEATS:
        sel = [r for r in rows if r['beat'] == name]
        if not sel:
            continue
        h = agg(sel, 'h_err'); w = agg(sel, 'w_err')
        cr = agg(sel, 'cR_err'); cl = agg(sel, 'cL_err'); pm = agg(sel, 'palm_err')
        tc = float(np.median([r['tip_corner'] for r in sel]))
        lines.append(f'| {name} | {len(sel)} | {h[0]:.3f} / {h[1]:.3f} | {w[0]:.3f} / {w[1]:.3f} | '
                     f'{cr[0]:.3f} / {cr[1]:.3f} | {cl[0]:.3f} / {cl[1]:.3f} | '
                     f'{pm[0]:.1f} / {pm[1]:.1f} | {tc:.3f} |')
    allh = agg(rows, 'h_err'); allw = agg(rows, 'w_err')
    allcr = agg(rows, 'cR_err'); allpm = agg(rows, 'palm_err')
    lines.append('')
    lines.append(f'Overall: mouth_h err mean {allh[0]:.3f} IOD (max {allh[1]:.3f}); '
                 f'mouth_w err mean {allw[0]:.3f} (max {allw[1]:.3f}); '
                 f'cornerR err mean {allcr[0]:.3f} (max {allcr[1]:.3f}); '
                 f'palm err mean {allpm[0]:.1f} deg (max {allpm[1]:.1f}).')
    open(out_p, 'w').write('\n'.join(lines) + '\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
