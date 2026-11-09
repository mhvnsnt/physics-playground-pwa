#!/usr/bin/env python3
"""capture.py — drives the Three.js retarget harness (Playwright headless-shell).

Modes:
  calib   : channel response sweeps -> responses.json (mouth height/width and
            corner offsets vs channel value, measured on the posed rig)
  capture : apply a render_data file frame by frame, save PNGs + the achieved
            geometry export (__measure) per frame. Resumable: frames whose PNG
            already exists and is >20 KB are skipped (their measures are
            re-taken only if --remeasure is passed).

Usage:
  python3 capture.py calib  <www_dir> <out.json>
  python3 capture.py capture <www_dir> <render_data.json> <frames_dir> <achieved.json>
"""
import http.server, json, os, socketserver, sys, threading, time

SHELL = os.path.expanduser(
    '~/.cache/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell')
PORT = 8993


def serve(www):
    os.chdir(www)

    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass

    socketserver.ThreadingTCPServer.allow_reuse_address = True
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), Quiet)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def open_page(p):
    b = p.chromium.launch(executable_path=SHELL, headless=True,
                          args=['--no-sandbox', '--disable-dev-shm-usage',
                                '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': 540, 'height': 960})
    pg.set_default_timeout(90000)
    pg.goto(f'http://127.0.0.1:{PORT}/index.html')
    pg.wait_for_function('window.__ready===true', timeout=300000)
    err = pg.evaluate('window.__err')
    if err:
        raise RuntimeError('harness error: ' + err)
    return b, pg


def log(*a):
    print(' '.join(str(x) for x in a), flush=True)


def do_calib(www, out_path):
    from playwright.sync_api import sync_playwright
    out_path = os.path.abspath(out_path)
    serve(www)
    with sync_playwright() as p:
        b, pg = open_page(p)
        iod = pg.evaluate('window.__adriIOD')
        palm = pg.evaluate('window.__palmLocal')
        log('adri IOD (m):', iod, 'palmLocal:', palm)
        neutral = {'ch': {}, 'head': [0, 0, 0], 'arm': None}
        pg.evaluate('(d)=>window.__applyFrame(d)', neutral)
        base = pg.evaluate('()=>window.__measure()')
        log('neutral measure ok; lip dist:',
            round(((base['lipUp'][0]-base['lipLow'][0])**2 + (base['lipUp'][1]-base['lipLow'][1])**2 +
                   (base['lipUp'][2]-base['lipLow'][2])**2) ** 0.5 / iod, 4), 'IOD')

        def sweep(chmap_list):
            rows = []
            for chmap in chmap_list:
                d = {'ch': chmap, 'head': [0, 0, 0], 'arm': None}
                pg.evaluate('(d)=>window.__applyFrame(d)', d)
                m = pg.evaluate('()=>window.__measure()')
                rows.append({'ch': chmap, 'm': m})
            return rows

        vals = [round(0.1 * i, 2) for i in range(11)]
        out = {'adri_iod_m': iod, 'palm_local': palm, 'neutral': base}
        import time as _t
        for name, maps in [('jawOpen', [{'jawOpen': v} for v in vals]),
                           ('stretchPair', [{'mouthStretchLeft': v, 'mouthStretchRight': v} for v in vals]),
                           ('smilePair', [{'mouthSmileLeft': v, 'mouthSmileRight': v} for v in vals]),
                           ('stretchR', [{'mouthStretchRight': v} for v in vals]),
                           ('lowerDownPair', [{'mouthLowerDownLeft': v, 'mouthLowerDownRight': v} for v in vals])]:
            t0 = _t.time()
            out[name] = sweep(maps)
            log(f'sweep {name} done in {_t.time()-t0:.0f}s')
        pg.evaluate('(d)=>window.__applyFrame(d)', neutral)
        json.dump(out, open(out_path, 'w'))
        log('wrote', out_path)
        b.close()


def do_capture(www, data_path, frames_dir, achieved_path):
    from playwright.sync_api import sync_playwright
    data_path, frames_dir, achieved_path = map(os.path.abspath, (data_path, frames_dir, achieved_path))
    data = json.load(open(data_path))
    frames = data['frames']
    N = len(frames)
    os.makedirs(frames_dir, exist_ok=True)
    achieved = {}
    if os.path.exists(achieved_path):
        achieved = {int(k): v for k, v in json.load(open(achieved_path)).items()}
    serve(www)
    with sync_playwright() as p:
        def open_cfg():
            bb, pp = open_page(p)
            if data.get('cfg'):
                pp.evaluate('(o)=>window.__setCfg(o)', data['cfg'])
            return bb, pp
        b, pg = open_cfg()
        if data.get('cfg'):
            log('cfg applied:', data['cfg'])
        done = 0
        i = 0
        while i < N:
            path = os.path.join(frames_dir, f'f{i:04d}.png')
            have = os.path.exists(path) and os.path.getsize(path) > 20000
            try:
                pg.evaluate('(d)=>window.__applyFrame(d)', frames[i])
                m = pg.evaluate('()=>window.__measure()')
                achieved[i] = m
                if not have:
                    pg.wait_for_timeout(60)
                    pg.screenshot(path=path, timeout=120000)
                done += 1
                if done % 50 == 0:
                    log('captured', i + 1, '/', N)
                    json.dump(achieved, open(achieved_path, 'w'))
                i += 1
                if i % 120 == 0 and i < N:
                    log('periodic restart at', i)
                    try:
                        b.close()
                    except Exception:
                        pass
                    b, pg = open_page(p)
            except Exception as e:
                log('frame', i, 'error:', str(e)[:110], '— relaunching')
                try:
                    b.close()
                except Exception:
                    pass
                time.sleep(4)
                for rk in range(6):
                    try:
                        b, pg = open_cfg()
                        break
                    except Exception as e2:
                        log('relaunch retry', rk, str(e2)[:90])
                        time.sleep(8)
        json.dump(achieved, open(achieved_path, 'w'))
        log('CAPTURE DONE', N)
        try:
            b.close()
        except Exception:
            pass


def do_measure(www, data_path, achieved_path, start_i=0, end_i=None):
    """Pose frames [start_i, end_i) and record __measure() output, merging
    into achieved_path (saved before exit). Driven chunk-by-chunk from the
    shell with an external timeout: a wedged renderer costs one chunk."""
    from playwright.sync_api import sync_playwright
    data_path, achieved_path = map(os.path.abspath, (data_path, achieved_path))
    data = json.load(open(data_path))
    frames = data['frames']
    end_i = len(frames) if end_i is None else min(end_i, len(frames))
    achieved = {}
    if os.path.exists(achieved_path):
        achieved = {int(k): v for k, v in json.load(open(achieved_path)).items()}
    serve(www)
    with sync_playwright() as p:
        b, pg = open_page(p)
        if data.get('cfg'):
            pg.evaluate('(o)=>window.__setCfg(o)', data['cfg'])
        pg.evaluate('()=>{window.__noRender=true;}')
        for i in range(start_i, end_i):
            if i in achieved:
                continue
            pg.evaluate('(d)=>window.__applyFrame(d)', frames[i])
            achieved[i] = pg.evaluate('()=>window.__measure()')
            if i % 20 == 19:
                json.dump(achieved, open(achieved_path, 'w'))
        b.close()
    json.dump(achieved, open(achieved_path, 'w'))
    log('MEASURE chunk', start_i, end_i, 'banked', len(achieved))


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'measure':
        do_measure(sys.argv[2], sys.argv[3], sys.argv[4],
                   int(sys.argv[5]) if len(sys.argv) > 5 else 0,
                   int(sys.argv[6]) if len(sys.argv) > 6 else None)
    elif mode == 'calib':
        do_calib(sys.argv[2], sys.argv[3])
    elif mode == 'capture':
        do_capture(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5])
    else:
        raise SystemExit('mode must be calib|capture')
