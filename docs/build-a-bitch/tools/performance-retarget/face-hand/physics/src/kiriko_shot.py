#!/usr/bin/env python3
"""kiriko_shot.py — universality proof stills on Kiriko (Genesis-8 rig).

Same pass, second model: harness_kiriko/ is the harness_up copy with the
GLB swapped and a bone name-map shim (tongue01-04 identical). Two poses:
  A base    : jawOpen + tongueOut only (the pre-pass behaviour)
  B physics : + txTongueLateral/Curl/Roll/Sway at the pass's calibrated
              Adri values (lateral -0.42, curl 0.55*tongueOut, roll 0.3*lat)
Usage: python3 kiriko_shot.py <www_dir> <out_dir>
"""
import http.server, os, socketserver, sys, threading

SHELL = os.path.expanduser(
    '~/.cache/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell')
PORT = 8998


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


def main():
    from playwright.sync_api import sync_playwright
    www, out_dir = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
    os.makedirs(out_dir, exist_ok=True)
    serve(www)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=SHELL, headless=True,
                              args=['--no-sandbox', '--disable-dev-shm-usage',
                                    '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        pg = b.new_page(viewport={'width': 540, 'height': 960})
        pg.goto(f'http://127.0.0.1:{PORT}/index.html')
        pg.wait_for_function('window.__ready===true', timeout=600000)
        err = pg.evaluate('window.__err')
        print('kiriko ready, err =', repr(err), 'bones =',
              pg.evaluate('window.__bonesFound'), flush=True)
        if err:
            raise RuntimeError('harness error: ' + err)
        pg.evaluate("()=>window.__setCfg({camOff:[0,-0.01,0.46], lookOff:[0,-0.045,0.02]})")

        def shot(pose, name):
            pg.evaluate('(o)=>window.__kirikoPose(o)', pose)
            pg.wait_for_timeout(400)
            path = os.path.join(out_dir, name)
            for attempt in range(3):
                pg.evaluate("()=>window.__render()")
                pg.wait_for_timeout(250)
                pg.screenshot(path=path, timeout=120000)
                if os.path.getsize(path) > 10000:
                    break
                print('shot', name, 'suspiciously small, retry', attempt, flush=True)
            print('shot', name, os.path.getsize(path), 'bytes', flush=True)

        shot({'jaw': 0.85, 'tongueOut': 0.9}, 'kiriko_tongue_base.png')
        shot({'jaw': 0.85, 'tongueOut': 0.9, 'lat': -0.42, 'curl': 0.5,
              'roll': -0.13, 'sway': 0.35, 'phase': 0.25},
             'kiriko_tongue_physics.png')
        b.close()
    print('kiriko stills written to', out_dir)


if __name__ == '__main__':
    main()
