import os, json, sys
from playwright.sync_api import sync_playwright
# V4 surgical probe: step to a frame, take __triDiag's worst tri,
# then call liftTriInteriors one round at a time (maxStep lifted to
# 20mm) and re-measure THAT tri after each extra round, printing its
# corners, worst sample, SDF and gradient so the parent can see
# whether the lift converges or oscillates on it.
frame = int(sys.argv[1]) if len(sys.argv) > 1 else 0
os.environ['PLAYWRIGHT_BROWSERS_PATH'] = '/home/hatch/workspace/_playverify-20261030/pw-browsers'
url = 'http://127.0.0.1:8843/_afro-refit-20261110/proof-stage/stage-afro-v4-norender.html?mode=after&masscol=1'
JS = r'''
() => {
  const td = window.__triDiag();
  const top = td.top[0];
  const out = { before: { trisInside: td.trisInside, worstPenMm: td.worstPenMm, top } };
  const sys = window.__strandSys;
  const idx = window.__strandMeshes[0].mesh.geometry.index.array;
  const tri = top.tri;
  out.triBefore = window.__triFocus(tri);
  out.rounds = [];
  for (let r = 0; r < 6; r++) {
    const st = sys.liftTriInteriors(window.__deformBuf, idx, { rounds: 1, maxStep: 0.02 });
    out.rounds.push({ liftWorstPenM: st.worstPenM, liftedVerts: st.liftedVerts, tri: window.__triFocus(tri) });
  }
  const td2 = window.__triDiag();
  out.after = { trisInside: td2.trisInside, worstPenMm: td2.worstPenMm };
  return out;
}
'''
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu-sandbox'])
    pg = b.new_page(viewport={'width': 640, 'height': 960})
    pg.on('pageerror', lambda e: print('PAGEERROR', str(e)[:300], flush=True))
    pg.goto(url, wait_until='domcontentloaded', timeout=60000)
    pg.wait_for_function('window.__ready===true', timeout=600000)
    for i in range(frame + 1):
        pg.evaluate('window.__stepFrame()')
    res = pg.evaluate(JS)
    b.close()
print(json.dumps(res, indent=1))
