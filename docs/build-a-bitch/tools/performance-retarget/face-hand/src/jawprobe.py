#!/usr/bin/env python3
"""jawprobe.py — calibrate the jaw articulation itself.

The v1 driver's jaw gain (0.38 rad per unit channel) is an authored constant.
This probe measures Adri's lip opening vs raw lowerJaw rotation angle on the
rig, then sets jawRad = the rotation at which her opening covers the source's
measured maximum opening (+0.05 IOD margin). One calibration, from data.

Usage: python3 jawprobe.py <www_dir> <source_measurements.json> <out.json>
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from capture import serve, open_page, log
import numpy as np


def main():
    www, meas_p, out_p = sys.argv[1], sys.argv[2], os.path.abspath(sys.argv[3])
    M = json.load(open(meas_p))['frames']
    max_mh = max(f.get('mouth_h', 0) for f in M)
    from playwright.sync_api import sync_playwright
    serve(www)
    with sync_playwright() as p:
        b, pg = open_page(p)
        iod = pg.evaluate('window.__adriIOD')
        neutral = {'ch': {}, 'head': [0, 0, 0], 'arm': None}
        pg.evaluate('(d)=>window.__applyFrame(d)', neutral)
        base = pg.evaluate('()=>window.__measure()')

        def lip_h(m):
            return float(np.linalg.norm(np.array(m['lipUp']) - np.array(m['lipLow']))) / iod

        h0 = lip_h(base)
        target = h0 + max_mh + 0.05
        log(f'h0={h0:.3f} IOD, source max mouth_h={max_mh:.3f}, target lip dist={target:.3f} IOD')
        rows = []
        thetas = [round(0.05 * i, 2) for i in range(20)]
        for th in thetas:
            pg.evaluate(f'()=>window.__rotBone("lowerJaw",{th},0,0)')
            m = pg.evaluate('()=>window.__measure()')
            rows.append({'theta': th, 'lip_h_iod': round(lip_h(m), 4)})
            log(f'  theta={th:.2f} rad -> lip {rows[-1]["lip_h_iod"]:.3f} IOD')
        pg.evaluate('(d)=>window.__applyFrame(d)', neutral)
        jaw_rad = thetas[-1]
        for r in rows:
            if r['lip_h_iod'] >= target:
                jaw_rad = r['theta']
                break
        log(f'jawRad set to {jaw_rad} rad (first angle covering the target opening)')
        json.dump({'jaw_rad': jaw_rad, 'h0_iod': round(h0, 4),
                   'target_lip_iod': round(target, 4), 'rows': rows},
                  open(out_p, 'w'))
        b.close()


if __name__ == '__main__':
    main()
