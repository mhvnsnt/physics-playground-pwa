#!/usr/bin/env python3
"""chin_fix.py — targeted repair of the chin-seating stage.

f14 was poisoned by a transient probe glitch mid-iteration (mindist read
the 681.61 mm sentinel; the loop dragged the chin 6 mm toward it). f33
was wrongly skipped by the no-cup gate on a glitched initial probe (its
true baseline gap is 3.52 mm); f53/f54 were skipped on the same gate and
are re-adjudicated here honestly (double-probe gate).

For each target: strip any existing pass chin/belowJaw corr, run
pass.xpbd_chin, then VERIFY with an independent double probe — if the
result is worse than the no-corr frame or physically absurd (> 50 mm),
revert to no-corr and log it.

Usage: python3 chin_fix.py <www> <sets.json> <render_data_physics.json> \
    <frames_csv> <log.json>
"""
import importlib.util, json, os, sys

_here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _here)
import numpy as np
from scipy.spatial import cKDTree

_spec = importlib.util.spec_from_file_location('physpass', os.path.join(_here, 'pass.py'))
_pm = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_pm)


def chin_mindist(rig, frame):
    rig.apply(frame)
    v = rig.verts()
    C = np.array(v['chin']).reshape(-1, 3)
    P = np.array(v['palmHand']).reshape(-1, 3)
    d, _ = cKDTree(P).query(C)
    return round(float(d.min()) * 1000, 2), int((d < 0.001).sum())


def main():
    from playwright.sync_api import sync_playwright
    www, sets_p, data_p, frames_csv, log_p = sys.argv[1:6]
    sets = json.load(open(sets_p))
    doc = json.load(open(data_p))
    frames = {f['i']: f for f in doc['frames']}
    targets = [int(x) for x in frames_csv.split(',')]
    _pm.serve(os.path.abspath(www))
    rows = []
    with sync_playwright() as p:
        rig = _pm.Rig(p, sets, doc.get('cfg'))
        for i in targets:
            fr = frames[i]
            saved_corr = json.loads(json.dumps(fr.get('corr', {})))
            for k in ('chin', 'belowJaw'):
                fr.get('corr', {}).pop(k, None)
            # honest gate: double probe, take the smaller reading
            m1, _ = chin_mindist(rig, fr)
            m2, _ = chin_mindist(rig, fr)
            m0 = min(m1, m2)
            row = {'i': i, 'mindist0_mm': m0, 'probes': [m1, m2]}
            if m0 > 12.0:
                row['status'] = 'skipped_no_cup_confirmed'
                rows.append(row)
                print('chin_fix', row, flush=True)
                continue
            lg = []
            try:
                _pm.xpbd_chin(rig, fr, lg)
            except Exception as e:
                print('chin_fix xpbd error', i, str(e)[:90], '— reopen + retry', flush=True)
                rig.reopen()
                fr['corr'] = json.loads(json.dumps(saved_corr))
                for k in ('chin', 'belowJaw'):
                    fr.get('corr', {}).pop(k, None)
                lg = []
                _pm.xpbd_chin(rig, fr, lg)
            row['xpbd'] = lg[-1] if lg else None
            mf, cf = chin_mindist(rig, fr)
            row['verified_mindist_mm'] = mf
            row['verified_contact1mm'] = cf
            if mf > m0 + 0.5 or mf > 50.0:
                for k in ('chin', 'belowJaw'):
                    fr.get('corr', {}).pop(k, None)
                row['status'] = 'REVERTED_bad_result'
            else:
                row['status'] = 'seated'
            rows.append(row)
            print('chin_fix', row, flush=True)
        rig.b.close()
    json.dump(doc, open(data_p, 'w'))
    json.dump(rows, open(log_p, 'w'), indent=1)
    print('CHIN FIX DONE')


if __name__ == '__main__':
    main()
