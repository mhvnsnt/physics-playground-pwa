#!/usr/bin/env python3
"""diag_ready.py — load a harness www dir, poll window.__ready, report __err/console."""
import http.server, os, socketserver, sys, threading, time

SHELL = os.path.expanduser(
    '~/.cache/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell')
PORT = 8996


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
    www = os.path.abspath(sys.argv[1])
    budget = int(sys.argv[2]) if len(sys.argv) > 2 else 600
    serve(www)
    msgs = []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=SHELL, headless=True,
                              args=['--no-sandbox', '--disable-dev-shm-usage',
                                    '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        pg = b.new_page(viewport={'width': 270, 'height': 480})
        pg.on('console', lambda m: msgs.append(f'CONSOLE {m.type}: {m.text[:200]}'))
        pg.on('pageerror', lambda e: msgs.append(f'PAGEERROR: {str(e)[:300]}'))
        t0 = time.time()
        pg.goto(f'http://127.0.0.1:{PORT}/index.html')
        print(f'goto done at {time.time()-t0:.1f}s', flush=True)
        ready = False
        while time.time() - t0 < budget:
            try:
                st = pg.evaluate("({ready: window.__ready===true, err: window.__err||'', bones: window.__bonesFound||0})")
            except Exception as e:
                print(f'EVAL FAILED at {time.time()-t0:.1f}s: {str(e)[:150]}', flush=True)
                break
            print(f't={time.time()-t0:.0f}s ready={st["ready"]} err={st["err"]!r} bones={st["bones"]}', flush=True)
            if st['ready']:
                ready = True
                break
            if st['err']:
                break
            time.sleep(15)
        print('RESULT ready =', ready, f'after {time.time()-t0:.1f}s', flush=True)
        for m in msgs[:30]:
            print(m, flush=True)
        b.close()


if __name__ == '__main__':
    main()
