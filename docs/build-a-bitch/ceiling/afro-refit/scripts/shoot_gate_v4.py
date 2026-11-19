import os, json, time, sys
from playwright.sync_api import sync_playwright
# V4 full 160-frame RENDER-TRUTH gate: per-frame vert measure +
# triDiag at the named frames. Appends one JSON line per frame to
# work/gate-v4.jsonl (restart-safe); rerunning resumes from the
# last recorded frame unless STARTFRAME is set.
os.environ['PLAYWRIGHT_BROWSERS_PATH'] = '/home/hatch/workspace/_playverify-20261030/pw-browsers'
OUT = '/home/hatch/workspace/_afro-refit-20261110/work/gate-v4.jsonl'
DIAG_FRAMES = {0, 20, 44, 64, 84, 104, 128, 133, 138, 159}
start = int(os.environ.get('STARTFRAME', '0'))
done = {}
if os.path.exists(OUT):
    for line in open(OUT):
        try:
            r = json.loads(line); done[r['frame']] = r
        except Exception:
            pass
start = max(start, (max(done) + 1) if done else 0)
print(f'resuming at frame {start} ({len(done)} already recorded)', flush=True)
url = 'http://127.0.0.1:8843/_afro-refit-20261110/proof-stage/stage-afro-v4-norender.html?mode=after&masscol=1&bake=v3'
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu-sandbox'])
    pg = b.new_page(viewport={'width': 640, 'height': 960})
    pg.on('pageerror', lambda e: print('PAGEERROR', str(e)[:300], flush=True))
    pg.goto(url, wait_until='domcontentloaded', timeout=60000)
    pg.wait_for_function('window.__ready===true', timeout=600000)
    t0 = time.time()
    for i in range(160):
        m = pg.evaluate('window.__stepFrame()')
        if i < start:
            continue
        m['frame'] = i
        if i in DIAG_FRAMES:
            td = pg.evaluate('window.__triDiag()')
            m['triDiag'] = {'trisInside': td['trisInside'], 'worstPenMm': td['worstPenMm'],
                            'byClass': td['byClass'], 'byRegion': td['byRegion']}
        with open(OUT, 'a') as f:
            f.write(json.dumps(m) + '\n')
        if i % 10 == 0 or i in DIAG_FRAMES:
            print(f"frame {i} inside={m['inside']} maxPen={m['maxPenM']} tri={m.get('triDiag', {}).get('worstPenMm', '-')} elapsed={time.time()-t0:.0f}s", flush=True)
    b.close()
print('GATE RUN COMPLETE', flush=True)
