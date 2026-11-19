import sys, os, json, time
from playwright.sync_api import sync_playwright
# V4 probe: at a chosen frame, for chosen tris, print every grid
# sample's position + BodySDF value AND a raycast inside/outside
# verdict against the ACTUAL rendered body skin (three.js meshes).
# usage: probe_sdf_truth.py <frame> <tri csv> <out.json>
frame = int(sys.argv[1]); tris = [int(x) for x in sys.argv[2].split(',')]
out_path = sys.argv[3]
os.environ['PLAYWRIGHT_BROWSERS_PATH'] = '/home/hatch/workspace/_playverify-20261030/pw-browsers'
url = 'http://127.0.0.1:8843/_afro-refit-20261110/proof-stage/stage-afro-v4-norender.html?mode=after&masscol=1'
JS = None
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu-sandbox'])
    pg = b.new_page(viewport={'width': 640, 'height': 960})
    pg.on('pageerror', lambda e: print('PAGEERROR', str(e)[:300], flush=True))
    pg.goto(url, wait_until='domcontentloaded', timeout=60000)
    pg.wait_for_function('window.__ready===true', timeout=600000)
    for i in range(frame + 1):
        m = pg.evaluate('window.__stepFrame()')
    print(f'stepped to f{frame}: inside={m["inside"]} maxPen={m["maxPenM"]}', flush=True)
    res = pg.evaluate('(tris) => window.__probeTri(tris)', tris)
    b.close()
with open(out_path, 'w') as f:
    json.dump(res, f, indent=1)
print('CONTROLS:', json.dumps(res.get('__controls', {})))
for t, data in res.items():
    if t == '__controls': continue
    neg = [r for r in data['rows'] if r['sdfM'] < 0]
    print(f"tri {t} verts={data['verts']}: {len(neg)} neg samples; rayInside on neg: {[r['rayInside'] for r in neg]}")
    for r in neg[:4]:
        print('   ', r)
print('wrote', out_path)
