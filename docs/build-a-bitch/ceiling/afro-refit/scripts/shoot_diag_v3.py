import sys, os, json, time
from playwright.sync_api import sync_playwright
# V3 diagnosis driver: steps the choreography on a stage (norender
# recommended), calls window.__diagNow() at the requested frames and
# saves measure + region/cause diagnosis per frame.
# usage: shoot_diag_v3.py <stage> <extraQS> <dumpFrames csv> <out.json>
stage = sys.argv[1]
extra = sys.argv[2] if len(sys.argv) > 2 else ''
dumps = [int(x) for x in sys.argv[3].split(',')]
out_path = sys.argv[4]
os.environ['PLAYWRIGHT_BROWSERS_PATH'] = '/home/hatch/workspace/_playverify-20261030/pw-browsers'
url = f'http://127.0.0.1:8843/_afro-refit-20261110/proof-stage/{stage}?mode=after' + extra
result = {}
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu-sandbox'])
    pg = b.new_page(viewport={'width': 640, 'height': 960})
    pg.on('pageerror', lambda e: print('PAGEERROR', str(e)[:300], flush=True))
    pg.goto(url, wait_until='domcontentloaded', timeout=60000)
    pg.wait_for_function('window.__ready===true', timeout=600000)
    print('FACTS:', json.dumps(pg.evaluate('window.__facts')), flush=True)
    t0 = time.time()
    for i in range(max(dumps) + 1):
        m = pg.evaluate('window.__stepFrame()')
        if i in dumps:
            d = pg.evaluate('window.__diagNow()')
            result[str(i)] = {'measure': m, 'diag': d}
            print(f'DUMP frame {i}: measure inside={m["inside"]} maxPen={m["maxPenM"]} | diag inside={d["inside"]} maxPen={d["maxPenM"]} tris50={d["trisOver50mm"]} elapsed={time.time()-t0:.0f}s', flush=True)
        elif i % 20 == 0:
            print(f'frame {i} inside={m["inside"]} maxPen={m["maxPenM"]} elapsed={time.time()-t0:.0f}s', flush=True)
    b.close()
with open(out_path, 'w') as f:
    json.dump(result, f, indent=1)
print('wrote', out_path)
