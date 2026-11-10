import json, os, sys, base64
from playwright.sync_api import sync_playwright
BASE='/home/hatch/workspace/_adri-biofilm-20261108/life-cut'
FRAMES=BASE+'/frames'; os.makedirs(FRAMES, exist_ok=True)
# 2026-11-10 lane fix: the full chromium-1243 build capture.py pointed at is
# gone from the cache; the matching headless-shell 1243 build is what every
# other lane on this box uses. Smoke-tested: page loads, __ready, frame 706
# render visually identical to f0705 from the original capture.
CHROME='/home/hatch/.cache/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell'
TOTAL=len(json.load(open(BASE+'/timeline.json'))['frames'])
todo=[i for i in range(TOTAL) if not os.path.exists(f'{FRAMES}/f{i:04d}.png')]
print('todo:', len(todo), 'of', TOTAL, flush=True)
if not todo: sys.exit(0)
with sync_playwright() as p:
    b=None; done=0; cdp=None
    for idx in todo:
        if b is None or done>=100:
            if b: b.close()
            b=p.chromium.launch(executable_path=CHROME, headless=True, args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--disable-dev-shm-usage'])
            pg=b.new_page(viewport={'width':600,'height':600})
            pg.goto('http://localhost:8979/index.html')
            pg.wait_for_function('window.__ready===true', timeout=180000)
            cdp=pg.context.new_cdp_session(pg)
            pg.evaluate(f'window.__seek({idx})')
            done=0
            print('browser (re)started at', idx, 'disp:', pg.evaluate('window.__dispMeshes'), 'err:', pg.evaluate('window.__err'), flush=True)
        else:
            cur=pg.evaluate('window.__cur()')
            while cur < idx:
                r=pg.evaluate('window.__frame()'); cur=r['i']
        pg.evaluate('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
        res=cdp.send('Page.captureScreenshot', {'format':'png','fromSurface':True})
        open(f'{FRAMES}/f{idx:04d}.png','wb').write(base64.b64decode(res['data']))
        done+=1
        if idx%200==0: print('done frame', idx, flush=True)
    if b: b.close()
print('capture pass complete', flush=True)
