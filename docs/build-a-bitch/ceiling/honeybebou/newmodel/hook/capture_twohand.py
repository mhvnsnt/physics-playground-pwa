#!/usr/bin/env python3
"""capture_twohand.py — drives the TWO-HAND harness copy (Playwright headless-shell).
Adapted from the v2 capture_honey_v2.py (same logic; port/TOTAL/cam/tag changed).
Multi-process (NO --single-process, NO 512 MB V8 cap) per the v3-proven config.
Chunks of 60 frames, fresh browser per chunk.

Harness: /tmp/hook-twohand-www/ (transient copy of the v2 hook-www with
index-twohand.html + clip-twohand.json; the v2 hook-www itself is untouched).
Frames/measures/video: lane workdir capture/ (TRANSIENT — deleted after the
proof video is assembled, uploaded to the release, and sha-verified; /tmp
was too full for 216 frames: 148M avail with other lanes' work in it).

Usage: python3 capture_twohand.py [start_frame] [end_frame]
Env: HOOK_CAM=full|wide|face|tongue (default face), HOOK_TAG=<tag> (default twohand)
  HOOK_PROFILE=1 — physics-only profile pass: step all frames with
  __noRender, dump measures, no screenshots, no video.
Resumable: frames whose PNG already exists and is >20 KB are skipped.
"""
import http.server, json, os, socketserver, subprocess, sys, threading, time

HERE = os.path.dirname(os.path.abspath(__file__))
# Harness copy stays at /tmp/hook-twohand-www (17M; the v2 hook-www is
# untouched). An attempt to move it to the workdir hit the intermittent
# child-process write block (TOOLS.md 2026-11-11: content writes fail
# with 'Operation not permitted' while builtins work) and left 0-byte
# files — reverted. /tmp is 94% full but the www copy is only 17M and
# Chrome's temp files go to TMPDIR below (workdir, 49G free).
WWW = '/tmp/hook-twohand-www'
TMPDIR = os.path.join(HERE, 'capture', 'tmp')
FRAMES = os.path.join(HERE, 'capture', 'frames-twohand')
MEASURE = os.path.join(HERE, 'capture', 'measures-twohand.json')
VIDEO = os.path.join(HERE, 'capture', 'honeybebou-adri-twohand-20261117.mp4')
CAM = os.environ.get('HOOK_CAM', 'face')
TAG = os.environ.get('HOOK_TAG', 'twohand')
if TAG and TAG != 'twohand':
    FRAMES = os.path.join(HERE, 'capture', f'frames-{TAG}')
    MEASURE = os.path.join(HERE, 'capture', f'measures-{TAG}.json')
    VIDEO = os.path.join(HERE, 'capture', f'honeybebou-adri-twohand-20261117-{TAG}.mp4')
SHELL = os.path.expanduser(
    '~/.cache/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell')
PORT = 8931  # Lane 4 own port — 8927 v2, 8997 hook-test, 8917 v1
TOTAL = 216
PROFILE = os.environ.get('HOOK_PROFILE', '') == '1'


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
    # Playwright's driver puts the browser profile under the PYTHON
    # process's TMPDIR (not the browser env) — point it at the workdir so
    # a full /tmp (94% during profile4/5) cannot break the launch.
    os.environ['TMPDIR'] = TMPDIR
    from playwright.sync_api import sync_playwright
    start = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    end = int(sys.argv[2]) if len(sys.argv) > 2 else TOTAL
    os.makedirs(FRAMES, exist_ok=True)
    os.makedirs(TMPDIR, exist_ok=True)
    measures = {}
    if os.path.exists(MEASURE):
        measures = {int(k): v for k, v in json.load(open(MEASURE)).items()}
    serve(WWW)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=SHELL, headless=True,
                              env={**os.environ, 'TMPDIR': TMPDIR},
                              args=['--no-sandbox', '--disable-dev-shm-usage',
                                    '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        pg = b.new_page(viewport={'width': 1280, 'height': 720})
        pg.set_default_timeout(120000)
        pg.goto(f'http://127.0.0.1:{PORT}/index.html' + (f'?cam={CAM}' if CAM else ''))
        pg.wait_for_function('window.__ready===true', timeout=300000)
        err = pg.evaluate('window.__err')
        if err:
            raise RuntimeError('harness error: ' + err)
        log('ready; bones:', pg.evaluate('window.__bones'), 'garmentHidden:', pg.evaluate('window.__garmentHidden || null'),
            'adriIOD:', pg.evaluate('window.__adriIOD'), 'cheekVerts:', pg.evaluate('window.__cheekVerts'),
            'cheekBindErrMm:', pg.evaluate('window.__cheekBindErrMm'), 'tongueStep:', pg.evaluate('window.__tongueStepPresent'),
            'cornerBones:', pg.evaluate('window.__cornerBones'), 'jawRad:', pg.evaluate('window.__cfg.jawRad'),
            'leftArmFound:', pg.evaluate('window.__leftArmFound'), 'leftPalm:', pg.evaluate('window.__leftPalm'))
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
                    log(f'frame {i}/{end} {m["segment"]} hookMag={m["hookMagMm"]} hookMagL={m.get("hookMagMmL")} corner={m.get("cornerDragMm")} tipCornerR={m.get("tipCornerRmm")} tipCornerL={m.get("tipCornerLmm")} patchMax={m.get("patchMaxDragMm")} tongue={m["tongueDispMm"]}')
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
