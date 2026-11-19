import sys, os, json, time
from playwright.sync_api import sync_playwright
# Segment measures pass: steps from frame 0 (deterministic trajectory,
# incl. collideMass temporal state) but RECORDS only [segStart, segEnd).
# usage: shoot_measures_seg.py <mode> <segStart> <segEnd> <out.json>
mode = sys.argv[1]
seg_start = int(sys.argv[2]); seg_end = int(sys.argv[3]); out_path = sys.argv[4]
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
    t0 = time.time()
    for i in range(seg_end):
        m = pg.evaluate('window.__stepFrame()')
        if i >= seg_start:
            m['frame'] = i
            measures.append(m)
        if i % 20 == 0:
            print(f'frame {i} inside={m["inside"]} maxPen={m["maxPenM"]} elapsed={time.time()-t0:.0f}s', flush=True)
    b.close()
with open(out_path, 'w') as f:
    json.dump(measures, f, indent=1)
print(f'SEGMENT DONE {seg_start}-{seg_end}: {len(measures)} frames', flush=True)
