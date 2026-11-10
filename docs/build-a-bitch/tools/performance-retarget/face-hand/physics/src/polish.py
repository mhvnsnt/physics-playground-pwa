#!/usr/bin/env python3
"""polish.py — extent-priority polish for pen-clean overshoot frames.

The XPBD tongue projection resolved penetration on a set of frames by
spending extent (curl-driven reach beyond both the baseline solve and
the source measurement). For frames whose pen_front is AT the anatomical
floor (headroom exists), this pass walks tongueOut (then curl) back down
until the adjusted extent (base-lip-line reference, same convention as
pass.py fix 2) is within tolerance of the baseline — reverting any step
that pushes pen_front above PEN_FLOOR + 1.

Usage: python3 polish.py <www> <sets.json> <render_data_final.json> \
    <render_data_physics.json> <frames_csv> <log.json>
Writes the polished frames back into the physics data file.
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib.util

import numpy as np

_spec = importlib.util.spec_from_file_location(
    'physpass', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pass.py'))
_pm = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_pm)
Rig, serve, _lip_miny, PEN_FLOOR = _pm.Rig, _pm.serve, _pm._lip_miny, _pm.PEN_FLOOR

EXT_TOL = 0.03
PEN_CEIL = PEN_FLOOR + 1


def main():
    from playwright.sync_api import sync_playwright
    www, sets_p, final_p, phys_p, frames_csv, log_p = sys.argv[1:7]
    sets = json.load(open(sets_p))
    fin = {f['i']: f for f in json.load(open(final_p))['frames']}
    phys_doc = json.load(open(phys_p))
    phys = {f['i']: f for f in phys_doc['frames']}
    targets = [int(x) for x in frames_csv.split(',')]
    serve(os.path.abspath(www))
    rows = []
    with sync_playwright() as p:
        rig = Rig(p, sets, phys_doc.get('cfg'))
        for i in targets:
            base = json.loads(json.dumps(fin[i]))
            met_b, hf_b, _, v_b = rig.probe(base)
            base_ext = met_b['tongue_ext_below_iod']
            base_lip = _lip_miny(v_b, hf_b)
            fr = phys[i]
            state = {}

            def cur():
                met, hf, _, v = rig.probe(fr)
                ext_adj = met['tongue_ext_below_iod'] + \
                    (_lip_miny(v, hf) - base_lip) / hf[2]
                return met, ext_adj

            met, ext_adj = cur()
            pen0 = met.get('tongue_pen_front_lower', 0)
            steps = 0
            status = 'ok'
            while abs(ext_adj - base_ext) > EXT_TOL and steps < 7:
                ch = fr['ch']
                snap = dict(ch)
                err = ext_adj - base_ext
                if err > 0:
                    if ch.get('tongueOut', 0.0) > 0.06:
                        ch['tongueOut'] = round(max(
                            0.0, ch['tongueOut'] - min(0.06, err / 0.85)), 4)
                    elif ch.get('txTongueCurl', 0.0) > 0.1:
                        ch['txTongueCurl'] = round(ch['txTongueCurl'] - 0.12, 4)
                    else:
                        status = 'authority-floor'
                        break
                else:
                    ch['tongueOut'] = round(min(
                        1.0, ch.get('tongueOut', 0.0) + min(0.06, -err / 0.85)), 4)
                steps += 1
                met2, ext2 = cur()
                if met2.get('tongue_pen_front_lower', 0) > PEN_CEIL:
                    fr['ch'] = snap
                    met, ext_adj = cur()
                    status = 'pen-limited'
                    break
                met, ext_adj = met2, ext2
            rows.append({'i': i, 'status': status, 'steps': steps,
                         'pen_before': pen0,
                         'pen_after': met.get('tongue_pen_front_lower'),
                         'ext_adj': round(ext_adj, 4), 'ext_base': base_ext,
                         'tongueOut': fr['ch'].get('tongueOut'),
                         'curl': fr['ch'].get('txTongueCurl')})
            print('polish', rows[-1], flush=True)
        rig.b.close()
    json.dump(phys_doc, open(phys_p, 'w'))
    json.dump(rows, open(log_p, 'w'), indent=1)
    print('POLISH DONE', len(rows), 'frames')


if __name__ == '__main__':
    main()
