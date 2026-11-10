#!/usr/bin/env python3
"""teeth_probe.py — does the mouthUpperUp ARKit channel move the teeth
band-edge metric where the lipUpperMiddle corr could not?

The pass's upper-lip retraction corr (lipUpperMiddle bone) had a measured
slope of exactly 0.0 on the NDC teeth-exposure metric — that bone does
not drive the inner band edge. This probe adds deltas to the existing
mouthUpperUpLeft/Right channels (whose mapping targets ARE the upper-lip
band bones) on the physics data at f210/f300 and measures the exposure
response with measure_physics.teeth_metrics.

Usage: python3 teeth_probe.py <www> <sets.json> <render_data_physics.json>
"""
import importlib.util, json, os, sys

_here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _here)


def _load(name, fn):
    spec = importlib.util.spec_from_file_location(name, os.path.join(_here, fn))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


_pm = _load('physpass', 'pass.py')
_mm = _load('measure_physics', 'measure_physics.py')


def main():
    from playwright.sync_api import sync_playwright
    www, sets_p, data_p = sys.argv[1:4]
    sets = json.load(open(sets_p))
    data = json.load(open(data_p))
    frames = {f['i']: f for f in data['frames']}
    _pm.serve(os.path.abspath(www))
    with sync_playwright() as p:
        rig = _pm.Rig(p, sets, data.get('cfg'))
        for fi in (210, 300):
            base = json.loads(json.dumps(frames[fi]))
            for delta in (0.0, 0.15, 0.30):
                d = json.loads(json.dumps(base))
                for k in ('mouthUpperUpLeft', 'mouthUpperUpRight'):
                    d['ch'][k] = round(min(1.0, d['ch'].get(k, 0.0) + delta), 4)
                rig.apply(d)
                ndc = rig.pg.evaluate(_mm.NDC_JS)
                tm = _mm.teeth_metrics(ndc)
                print('teeth_probe f', fi, 'upperUp +', delta,
                      '-> upper', tm.get('upperTeeth_exposed'),
                      'lower', tm.get('lowerTeeth_exposed'),
                      'aperture', tm.get('aperture_band_ndc_med'), flush=True)
        rig.b.close()


if __name__ == '__main__':
    main()
