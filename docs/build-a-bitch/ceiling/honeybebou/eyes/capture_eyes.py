#!/usr/bin/env python3
"""capture_eyes.py — Lane 2 eyes proof capture (Playwright headless-shell).
Adapted from the v2 capture_honey_v2.py (same logic; own port/tag/cam).
Serves eyes/hook-www/ (symlinked harness + Lane 2 iris clip.json),
opens index.html?cam=eyes, steps the 216-frame honey timeline frame by
frame, saves PNGs + per-frame measures, assembles the proof video.

Usage: python3 capture_eyes.py [start_frame] [end_frame]
Env: HOOK_CAM (default eyes), HOOK_TAG (default eyes)
Resumable: frames whose PNG already exists and is >20 KB are skipped.
Port 8928 (own — v2 used 8927, hook-test 8997).

KILL-TRAP: never `pgrep -f "python3 capture_eyes.py …"` — it matches the
caller's own shell and SIGTERMs it; use `ps aux | grep '[c]apture_eyes.py'`.
"""
import http.server, json, os, socketserver, subprocess, sys, threading, time

HERE = os.path.dirname(os.path.abspath(__file__))
WWW = os.path.join(HERE, 'hook-www')
FRAMES = os.path.join(HERE, 'frames-eyes')
MEASURE = os.path.join(HERE, 'measures-eyes.json')
VIDEO = os.path.join(HERE, 'honeybebou-adri-eyes-20261117.mp4')
CAM = os.environ.get('HOOK_CAM', 'eyes')
TAG = os.environ.get('HOOK_TAG', 'eyes')
if TAG:
    FRAMES = os.path.join(HERE, f'frames-{TAG}')
    MEASURE = os.path.join(HERE, f'measures-{TAG}.json')
    VIDEO = os.path.join(HERE, f'honeybebou-adri-{TAG}-20261117.mp4')
SHELL = os.path.expanduser(
    '~/.cache/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell')
PORT = 8928
TOTAL = 216
PROFILE = os.environ.get('HOOK_PROFILE', '') == '1'
# Chrome's temp files MUST NOT go to /tmp (96% full, 22M free): a full /tmp
# breaks the Playwright launch / GPU process -> WebGL context lost -> BLANK
# screenshots with JS still running (measures fine, canvas empty). The hook
# lane hit this exact failure and fixed it the same way (capture_twohand.py).
# Point TMPDIR at the workdir (home disk, 50G free) before launching.
TMPDIR = os.path.join(HERE, 'tmp')
os.makedirs(TMPDIR, exist_ok=True)
os.environ['TMPDIR'] = TMPDIR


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


def log(*a):
    print(' '.join(str(x) for x in a), flush=True)


def main():
    from playwright.sync_api import sync_playwright
    start = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    end = int(sys.argv[2]) if len(sys.argv) > 2 else TOTAL
    os.makedirs(FRAMES, exist_ok=True)
    measures = {}
    if os.path.exists(MEASURE):
        measures = {int(k): v for k, v in json.load(open(MEASURE)).items()}
    serve(WWW)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=SHELL, headless=True,
                              args=['--no-sandbox', '--disable-dev-shm-usage',
                                    '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        pg = b.new_page(viewport={'width': 1280, 'height': 720})
        pg.set_default_timeout(120000)
        pg.goto(f'http://127.0.0.1:{PORT}/index.html' + (f'?cam={CAM}' if CAM else ''))
        pg.wait_for_function('window.__ready===true', timeout=300000)
        err = pg.evaluate('window.__err')
        if err:
            raise RuntimeError('harness error: ' + err)
        log('ready; bones:', pg.evaluate('window.__bones'), 'adriIOD:', pg.evaluate('window.__adriIOD'),
            'tongueStep:', pg.evaluate('window.__tongueStepPresent'), 'jawRad:', pg.evaluate('window.__cfg.jawRad'))
        # Render probe: if the WebGL context is lost the screenshots come out
        # BLANK while JS/measures keep working — fail loud instead of silently
        # capturing 216 empty frames (hit 2026-11-18 ~01:03-01:19 via full /tmp).
        ctx_lost = pg.evaluate('()=>{const c=document.getElementById("c"); const gl=c.getContext("webgl2"); return gl?gl.isContextLost():"no-gl";}')
        log('webgl context lost:', ctx_lost)
        if ctx_lost is True:
            raise RuntimeError('WebGL context lost at startup — refusing to capture blanks')
        if start > 0:
            pg.evaluate('(s)=>{window.__noRender=true;}', start)
            for i in range(0, start):
                pg.evaluate('(i)=>window.__applyFrame(i)', i)
            pg.evaluate('()=>{window.__noRender=false;}')
            log(f'pre-rolled 0..{start-1} (physics-only)')
        for i in range(start, end):
            path = os.path.join(FRAMES, f'f{i:04d}.png')
            have = PROFILE or (os.path.exists(path) and os.path.getsize(path) > 20000)
            try:
                pg.evaluate('(h)=>{window.__noRender=h;}', have)
                pg.evaluate('(i)=>window.__applyFrame(i)', i)
                m = pg.evaluate('()=>window.__measure()')
                measures[i] = m
                if not have:
                    pg.wait_for_timeout(50)
                    pg.screenshot(path=path, timeout=120000)
                if i % 30 == 0:
                    log(f'frame {i}/{end} {m["segment"]} hookMag={m["hookMagMm"]} tongue={m["tongueDispMm"]}')
                    json.dump(measures, open(MEASURE, 'w'))
            except Exception as e:
                log('frame', i, 'error:', str(e)[:200], '— relaunching')
                try:
                    b.close()
                except Exception:
                    pass
                time.sleep(4)
                raise
        json.dump(measures, open(MEASURE, 'w'))
        log('CAPTURE DONE', end - start, 'frames')
        b.close()
    if PROFILE:
        log('PROFILE DONE — measures:', MEASURE)
        return
    missing = [i for i in range(TOTAL) if not (os.path.exists(os.path.join(FRAMES, f'f{i:04d}.png')) and os.path.getsize(os.path.join(FRAMES, f'f{i:04d}.png')) > 20000)]
    if missing:
        log('missing frames:', missing[:10], '... total', len(missing), '— video NOT assembled')
        return
    subprocess.run(['ffmpeg', '-y', '-framerate', '30', '-i', os.path.join(FRAMES, 'f%04d.png'),
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', VIDEO],
                   check=True, capture_output=True)
    log('video:', VIDEO, os.path.getsize(VIDEO), 'bytes')
    probe = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration,size',
                            '-show_entries', 'stream=width,height,r_frame_rate,codec_name',
                            '-of', 'json', VIDEO], capture_output=True, text=True)
    log(probe.stdout)


if __name__ == '__main__':
    main()
