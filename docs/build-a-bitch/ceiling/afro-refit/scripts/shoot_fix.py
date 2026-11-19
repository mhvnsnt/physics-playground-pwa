import sys, os, json, time, base64
from playwright.sync_api import sync_playwright
# usage: shoot_proof.py <mode> <outdir> [frames] [extra-query]
mode = sys.argv[1]
outdir = sys.argv[2]
nframes = int(sys.argv[3]) if len(sys.argv) > 3 else 160
startframe = int(os.environ.get('STARTFRAME', '0'))
extra = sys.argv[4] if len(sys.argv) > 4 else ''
os.makedirs(outdir, exist_ok=True)
os.environ['PLAYWRIGHT_BROWSERS_PATH'] = '/home/hatch/workspace/_playverify-20261030/pw-browsers'
stage = os.environ.get('STAGE', 'stage-afro-v2-fr.html')
url = f'http://127.0.0.1:8843/_afro-refit-20261110/proof-stage/{stage}?mode={mode}' + extra
measures = []
MEASPATH = f'{outdir}/../measures-{mode}.json'
if os.environ.get('PRESERVE_MEASURES') and os.path.exists(MEASPATH):
    prev = json.load(open(MEASPATH))
    if prev and prev[0].get('frame') == 0:
        measures = prev
        print(f'PRESERVE_MEASURES: kept {len(prev)} measures already on disk', flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu-sandbox'])
    pg = b.new_page(viewport={'width': 640, 'height': 960})
    pg.set_default_timeout(600000)
    pg.on('pageerror', lambda e: print('PAGEERROR', str(e)[:300], flush=True))
    pg.on('console', lambda m: print('CONSOLE', m.type, m.text[:200], flush=True) if m.type == 'error' else None)
    pg.goto(url, wait_until='domcontentloaded', timeout=60000)
    pg.wait_for_function('window.__ready===true', timeout=600000)
    print('FACTS:', json.dumps(pg.evaluate('window.__facts')), flush=True)
    if os.environ.get('DIAG'):
        pg.screenshot(path=f'{outdir}/diag-bind.png', timeout=120000)
        print('DIAG bind still saved', flush=True)
        b.close()
        sys.exit(0)
    t0 = time.time()
    if startframe > 0:
        pg.evaluate('window.__renderOn = false')
    for i in range(nframes):
        if i == startframe:
            pg.evaluate('window.__renderOn = true')
        m = pg.evaluate('window.__stepFrame()')
        if i < startframe:
            continue
        m['frame'] = i
        if i < len(measures) and measures[i].get('frame') == i:
            measures[i] = m
        else:
            measures.append(m)
        # Capture via canvas.toDataURL (stage sets preserveDrawingBuffer:true).
        # CDP Page.screenshot kept timing out (120 s) under box load and killed
        # the finisher-5/7 runs; toDataURL is the body lane's proven pattern.
        # Capture-path only — sim + SDF measurement untouched. Fallback kept.
        shot = pg.evaluate("() => { const c = document.querySelector('canvas'); return c ? c.toDataURL('image/png') : null; }")
        if shot and shot.startswith('data:image/png;base64,') and len(shot) > 10000:
            with open(f'{outdir}/f{i:03d}.png', 'wb') as fh:
                fh.write(base64.b64decode(shot.split(',', 1)[1]))
        else:
            pg.screenshot(path=f'{outdir}/f{i:03d}.png', timeout=120000)
        if i % 20 == 0:
            print(f'frame {i} t={m["t"]} inside={m["inside"]}/{m["n"]} maxPen={m["maxPenM"]} elapsed={time.time()-t0:.0f}s', flush=True)
    b.close()
with open(MEASPATH, 'w') as f:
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
with open(f'{outdir}/../summary-{mode}.json', 'w') as f:
    json.dump(summary, f, indent=1)
