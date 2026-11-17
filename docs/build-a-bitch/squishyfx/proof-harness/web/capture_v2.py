#!/usr/bin/env python3
"""P3 web proof capture v2: 1280x720 @30fps, fixed exposure (harness-v2.html),
two passes per model (FULL-FIGURE glute slap + ZONE glute slap) concatenated
into one 6 s video. Served Megami HELD for P1 — not in MODELS.
Garment-hide: megami-v25 only — meshes whose world bbox overlaps the glute
zone box by >35% of their own bbox volume, excluding glute zone carriers.
Usage: python3 capture_v2.py [model ...] [--serve]
Server on :8902 must be running (or pass --serve). Output: ../proof-v2/<model>/"""
import base64, json, os, subprocess, sys, time

BASE = '/home/hatch/workspace/_squishyfx-native-20261116/web/harness'
P3 = '/home/hatch/workspace/_proof-quality-upgrade-20261116/p3-squishyfx'
PROOF = os.path.join(P3, 'web', 'proof-v2')
YOUR_FILES = '/home/hatch/workspace/your_files'
MODELS = [m for m in sys.argv[1:] if not m.startswith('--')] or ['adri', 'kiriko', 'scarlett', 'madelyn', 'megami-v25']
CHROME = '/home/hatch/.cache/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell'
FPS = 30
SIM_SECONDS = 3.0
FRAMES = int(SIM_SECONDS * 60)
IDLE = 120
GARMENT_MODELS = {'megami-v25'}

srv = None
if '--serve' in sys.argv:
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8902', '--bind', '127.0.0.1'],
                           cwd=BASE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.5)

from playwright.sync_api import sync_playwright


def shot(cdp, path):
    res = cdp.send('Page.captureScreenshot', {'format': 'png', 'fromSurface': True})
    open(path, 'wb').write(base64.b64decode(res['data']))
    return os.path.getsize(path)


def overlap_frac(a_min, a_max, b_min, b_max):
    """Intersection volume / a volume."""
    iv = 1.0
    av = 1.0
    for i in range(3):
        lo = max(a_min[i], b_min[i]); hi = min(a_max[i], b_max[i])
        iv *= max(0.0, hi - lo)
        av *= max(0.0, a_max[i] - a_min[i])
    return iv / av if av > 0 else 0.0


def garment_hide(pg, model):
    """v25 only: hide non-carrier meshes heavily overlapping the glute box."""
    if model not in GARMENT_MODELS:
        return []
    rep = pg.evaluate('window.__report()') or {}
    carriers = {z['mesh'] for z in rep.get('zones', []) if z.get('zone') == 'glutes'}
    zb = pg.evaluate("window.__zoneBox('glutes')")
    if not zb:
        return []
    hide = []
    for mb in pg.evaluate('window.__meshBoxes()'):
        if mb['name'] in carriers:
            continue
        f = overlap_frac(mb['min'], mb['max'], zb['min'], zb['max'])
        if f > 0.35:
            hide.append((mb['name'], round(f, 2)))
    names = [n for n, _ in hide]
    if names:
        pg.evaluate(f'window.__hideMeshes({json.dumps(names)})')
    return hide


def run_pass(pg, cdp, outdir, model, pass_name, first_load):
    """One slap pass. First pass loads the page; later passes __resetSim
    (B2-proven: a second GLB reload while the old page holds its morph
    arrays OOM-kills the tab — measured 2026-11-16, and again in the v2
    adri pilot when goto-per-pass crashed the page at full frame 77)."""
    if first_load:
        pg.goto(f'http://127.0.0.1:8902/harness-v2.html?model={model}&preset={model}&w=1280&h=720', timeout=60000)
        pg.wait_for_function('window.__ready===true || window.__err', timeout=300000)
        err = pg.evaluate('window.__err')
        if err:
            return {'pass': pass_name, 'error': f'LOAD ERR: {err}'}
    else:
        pg.evaluate('window.__resetSim()')
    hidden = garment_hide(pg, model)
    pg.evaluate("window.__setCamFull('glutes')" if pass_name == 'full'
                else "window.__setCam('glutes')")
    pg.evaluate(f'window.__run({IDLE})')
    r = pg.evaluate("window.__slap('glutes', 1.0, 'sphere')")
    if not r.get('ok'):
        return {'pass': pass_name, 'error': f"slap failed: {r}"}
    frames_dir = os.path.join(outdir, f'frames_{pass_name}')
    import shutil as _sh
    if os.path.isdir(frames_dir):
        _sh.rmtree(frames_dir)  # stale frames from a crashed run would corrupt the encode
    os.makedirs(frames_dir, exist_ok=True)
    peak_val, peak_f = 0.0, -1
    fi = 0
    for f in range(FRAMES):
        st = pg.evaluate('window.__stepOnly()')
        pk = st['peak']['_overall']
        if pk > peak_val:
            peak_val, peak_f = pk, f
        if f % 2 == 0:
            pg.evaluate('window.__render()')
            shot(cdp, os.path.join(frames_dir, f'fr{fi:03d}.png'))
            fi += 1
    tr = pg.evaluate('window.__trace()')
    video_path = os.path.join(outdir, f'{pass_name}.mp4')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', str(FPS),
                    '-i', os.path.join(frames_dir, 'fr%03d.png'),
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', video_path], check=True)
    # peak still = the captured frame nearest the peak sim frame
    peak_idx = peak_f // 2
    import shutil
    peak_still = os.path.join(outdir, f'{pass_name}_peak.png')
    shutil.copy(os.path.join(frames_dir, f'fr{peak_idx:03d}.png'), peak_still)
    return {'pass': pass_name, 'garmentHidden': hidden, 'peakMm': round(peak_val, 1), 'peakFrame': peak_f,
            'peakTimeS': round(peak_f / 60.0, 2),
            'settleS': round(((tr.get('settleFrame') or -1) - (tr.get('slapFrame') or 0)) / 60.0, 2) if tr.get('settleFrame') else None,
            'video': video_path, 'peakStill': peak_still, 'frames': fi}


results = {}
with sync_playwright() as p:
    for m in MODELS:
        b = p.chromium.launch(executable_path=CHROME, headless=True,
                              args=['--use-gl=angle', '--use-angle=swiftshader', '--no-sandbox',
                                    '--disable-dev-shm-usage', '--enable-unsafe-swiftshader'])
        outdir = os.path.join(PROOF, m)
        os.makedirs(outdir, exist_ok=True)
        pg = b.new_page(viewport={'width': 1280, 'height': 720})
        pg.on('pageerror', lambda e: print('  PAGEERROR', str(e)[:200], flush=True))
        cdp = pg.context.new_cdp_session(pg)
        model_results = {'model': m}
        try:
            first = True
            for pass_name in ['full', 'zone']:
                pass_mp4 = os.path.join(outdir, f'{pass_name}.mp4')
                if os.path.exists(pass_mp4):
                    print(m, pass_name, 'SKIP (pass mp4 exists)', flush=True)
                    model_results[pass_name] = {'video': pass_mp4, 'skipped': True}
                    first = False
                    continue
                try:
                    res = run_pass(pg, cdp, outdir, m, pass_name, first)
                    first = False
                except Exception as e:
                    print(m, pass_name, 'PASS ERR:', type(e).__name__, str(e)[:200], flush=True)
                    model_results[pass_name] = {'error': f'{type(e).__name__}: {str(e)[:200]}'}
                    continue
                if res.get('error'):
                    print(m, pass_name, res['error'], flush=True)
                    model_results[pass_name] = res
                    continue
                if res.get('garmentHidden'):
                    print(m, 'garment-hidden:', res['garmentHidden'], flush=True)
                print(m, pass_name, json.dumps({k: res.get(k) for k in ('peakMm', 'peakTimeS', 'settleS', 'frames')}), flush=True)
                model_results[pass_name] = res
            # concat full + zone into the deliverable
            if isinstance(model_results.get('full'), dict) and model_results['full'].get('video') \
               and isinstance(model_results.get('zone'), dict) and model_results['zone'].get('video'):
                final = os.path.join(YOUR_FILES, f'sqfx-native-b2-{m}-glute-slap-v2-20261116.mp4')
                lst = os.path.join(outdir, 'concat.txt')
                with open(lst, 'w') as fh:
                    fh.write(f"file '{model_results['full']['video']}'\nfile '{model_results['zone']['video']}'\n")
                subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0',
                                '-i', lst, '-c', 'copy', final], check=True)
                model_results['final'] = final
                print(m, 'FINAL:', final, os.path.getsize(final), 'bytes', flush=True)
        finally:
            pg.close(); b.close()
        results[m] = model_results
        with open(os.path.join(PROOF, 'results-v2.json'), 'w') as f:
            json.dump(results, f, indent=1)

print('wrote proof-v2/results-v2.json', flush=True)
if srv:
    srv.send_signal(signal.SIGTERM)
