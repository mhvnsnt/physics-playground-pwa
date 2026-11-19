#!/usr/bin/env python3
"""measure_collision.py — zero-tolerance collision acceptance for a
render_data file. Drives the harness (probe_fix), extracts FULL prim
geometry per frame, applies measure_core.frame_metrics, writes a JSON
report: per frame pen counts/depths per collider + contact counts; the
WORST frame named; frames with any penetration listed as FAILING.
Usage: measure_collision.py <render_data.json> <out_report.json> [frames...]
Resumable: report is rewritten after every frame."""
import json, os, sys
import numpy as np

WS = '/home/hatch/workspace/_mouth-tongue-physics-20261109/work'
sys.path.insert(0, os.path.join(WS, 'src'))
sys.path.insert(0, os.path.join(WS, 'src2'))
import importlib.util as _ilu
_spec = _ilu.spec_from_file_location("passmod", os.path.join(WS, 'src', 'pass.py'))
P = _ilu.module_from_spec(_spec); _spec.loader.exec_module(P)
import colliders, measure_core

GLB = os.path.join(WS, 'harness_up', 'Adri_small.glb')
COLS = colliders.build_colliders(GLB)
# tongue surface: prim7 subset (the 136 set verts) + its bind tris
_g, _acc = colliders.load_glb(GLB)
_tp, _tidx, _tsi, _tsw = colliders.prim_bind(_g, _acc, 7)
VS = json.load(open(os.path.join(WS, 'vert_sets_physics.json')))
_tong_rows = [vi for mi in sorted(VS['tongue'], key=lambda k: int(k)) if int(mi) == 7 for vi in VS['tongue'][mi]]
_row_of = {vi: r for r, vi in enumerate(_tong_rows)}
TF = []
for tri in _tidx:
    if all(v in _row_of for v in tri):
        TF.append([_row_of[v] for v in tri])
TF = np.array(TF)


def A(d):
    return np.array(d, dtype=np.float64).reshape(-1, 3)


def probe_frame(rig, frame):
    rig.apply(frame)
    verts = rig.verts()
    posed = {}
    for pm in (2, 3):
        c = rig.pg.evaluate(f'window.__probePrim({pm})')
        posed[pm] = A(c['pos'])
    c7 = rig.pg.evaluate('window.__probeCollider(7)')
    posed[7] = A(c7['pos'])
    return verts, posed


def main():
    from playwright.sync_api import sync_playwright
    data_p, out_p = sys.argv[1], sys.argv[2]
    want = [int(x) for x in sys.argv[3:]] or None
    data = json.load(open(data_p))
    sets = json.load(open(os.path.join(WS, 'vert_sets_physics.json')))
    frames = {f['i']: f for f in data['frames']}
    todo = want or sorted(frames)
    os.makedirs(os.path.dirname(os.path.abspath(out_p)), exist_ok=True)
    report = {}
    if os.path.exists(out_p):
        report = json.load(open(out_p))
    P.serve(os.path.join(WS, 'probe_fix'))
    with sync_playwright() as pw:
        rig = P.Rig(pw, sets, data.get('cfg'))
        for i in todo:
            if str(i) in report:
                continue
            verts, posed = probe_frame(rig, frames[i])
            cols_w = measure_core.assemble(COLS, posed)
            T = A(verts['tongue'])
            m = measure_core.frame_metrics(T, TF, cols_w)
            row = dict(total_pen=m['total_pen'], total_seg_pen=m['total_seg_pen'],
                       worst_depth_mm=round(m['worst_depth_mm'], 2),
                       total_contact=m['total_contact'], PASS=bool(m['PASS']))
            for k in ('upper_teeth', 'lower_teeth', 'upper_lip', 'lower_lip'):
                row[k] = dict(pen=m[k]['pen'], seg_pen=m[k]['seg_pen'],
                              worst_mm=round(max(m[k]['worst_depth_mm'], m[k]['seg_worst_mm']), 2),
                              contact=m[k]['contact'])
            report[str(i)] = row
            json.dump(report, open(out_p, 'w'), indent=1)
            print('frame', i, row, flush=True)
    fails = [i for i, r in report.items() if not r['PASS']]
    worst = max(report.items(), key=lambda kv: (kv[1]['total_pen'] + kv[1]['total_seg_pen'], kv[1]['worst_depth_mm']), default=(None, None))
    print('frames measured:', len(report), 'FAILING:', len(fails), fails[:40])
    print('WORST frame:', worst[0], worst[1])


if __name__ == '__main__':
    main()
