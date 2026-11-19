import sys, os, json, time
from playwright.sync_api import sync_playwright
# Measures-only pass: steps the full 160-frame choreography on the NORENDER
# stage variant (renderer.render dropped; sim + measure code byte-identical
# to stage-afro-v2.html — diff-verified). No canvas capture, so the
# SwiftShader renderer crash that killed the render run cannot occur.
# usage: shoot_measures.py <mode> <out-measures.json> <out-summary.json>
mode = sys.argv[1]
out_meas = sys.argv[2]
out_summary = sys.argv[3]
nframes = int(sys.argv[4]) if len(sys.argv) > 4 else 160
os.environ['PLAYWRIGHT_BROWSERS_PATH'] = '/home/hatch/workspace/_playverify-20261030/pw-browsers'
stage = os.environ.get('STAGE', 'stage-afro-v3-norender.html')
extra = os.environ.get('EXTRA_QS', '')
url = f'http://127.0.0.1:8843/_afro-refit-20261110/proof-stage/{stage}?mode={mode}' + extra
measures = []
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu-sandbox'])
    pg = b.new_page(viewport={'width': 640, 'height': 960})
    pg.on('pageerror', lambda e: print('PAGEERROR', str(e)[:300], flush=True))
    pg.goto(url, wait_until='domcontentloaded', timeout=60000)
    pg.wait_for_function('window.__ready===true', timeout=600000)
    print('FACTS:', json.dumps(pg.evaluate('window.__facts')), flush=True)
    t0 = time.time()
    for i in range(nframes):
        m = pg.evaluate('window.__stepFrame()')
        m['frame'] = i
        measures.append(m)
        if i % 20 == 0:
            print(f'frame {i} t={m["t"]} phase={m["phase"]} inside={m["inside"]}/{m["n"]} maxPen={m["maxPenM"]} elapsed={time.time()-t0:.0f}s', flush=True)
    b.close()
with open(out_meas, 'w') as f:
    json.dump(measures, f, indent=1)
inside_frames = [m for m in measures if m['inside'] > 0]
summary = {
    'mode': mode, 'frames': len(measures),
    'worstMaxPenM': max((m['maxPenM'] for m in measures), default=0),
    'worstInsideCount': max((m['inside'] for m in measures), default=0),
    'framesWithPenetration': len(inside_frames),
    'meanPenInsideOverRunM': (sum(m['meanPenInsideM'] * m['inside'] for m in measures) / max(1, sum(m['inside'] for m in measures))),
}
print('SUMMARY:', json.dumps(summary), flush=True)
with open(out_summary, 'w') as f:
    json.dump(summary, f, indent=1)
