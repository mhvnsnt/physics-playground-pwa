#!/usr/bin/env python3
"""capture_hook.py — drives the HOOK-TEST FSMP harness (Playwright headless-shell).

Serves hook-www/, opens index.html at 1280x720, steps the 13.03 s /
391-frame hook v3 timeline (30 fps) frame by frame, saves PNGs +
per-frame measures, then assembles the proof video with ffmpeg
(libx264, 30 fps, yuv420p).

Usage: python3 capture_hook.py [start_frame] [end_frame]
Env: HOOK_CAM=full|wide|face|tongue (default full), HOOK_TAG=<tag>
  — the frames/video/measure paths get the tag suffix.
  HOOK_PROFILE=1 — physics-only profile pass: step all frames with
  __noRender, dump measures, no screenshots, no video (poke calibration).
Resumable: frames whose PNG already exists and is >20 KB are skipped.

KILL-TRAP: never `pgrep -f "python3 capture_hook.py …"` — it matches the
caller's own shell and SIGTERMs it; use `ps aux | grep '[c]apture_hook.py'`.
"""
import http.server, json, os, socketserver, subprocess, sys, threading, time

HERE = os.path.dirname(os.path.abspath(__file__))
WWW = os.path.join(HERE, 'hook-www')
FRAMES = os.path.join(HERE, 'frames')
MEASURE = os.path.join(HERE, 'measures.json')
VIDEO = os.path.join(HERE, 'hook-fsmp-adri-20261117.mp4')
# cam=face: face close-up (cheek evidence). cam=tongue: mouth close-up.
# cam=wide: pulled-back full figure + arm. Set via env HOOK_CAM/HOOK_TAG.
CAM = os.environ.get('HOOK_CAM', '')
TAG = os.environ.get('HOOK_TAG', '')
if TAG:
    FRAMES = os.path.join(HERE, f'frames-{TAG}')
    MEASURE = os.path.join(HERE, f'measures-{TAG}.json')
    VIDEO = os.path.join(HERE, f'hook-fsmp-adri-20261117-{TAG}.mp4')
SHELL = os.path.expanduser(
    '~/.cache/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell')
PORT = 8997
TOTAL = 391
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
                                    '--use-angle=swiftshader', '--enable-unsafe-swiftshader',
                                    # Memory-constrained VM (parallel Blender lanes hold
                                    # ~2.3 GB): single-process + capped V8 heap so a
                                    # short chunk fits. A renderer crash kills the
                                    # whole browser here, so chunks stay short.
                                    '--single-process',
                                    '--js-flags=--max-old-space-size=512'])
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
            'cornerBones:', pg.evaluate('window.__cornerBones'), 'jawRad:', pg.evaluate('window.__cfg.jawRad'))
        # Pre-roll: when starting mid-timeline, step frames 0..start-1 with
        # __noRender (physics-only, no screenshots) so the physics state
        # at `start` is the true state, not the initial state. The settle
        # is nearly static, but the tongue's gravity sag (~1.2 mm) and the
        # cheek/breast rest equilibria only exist after stepping.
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
                # __noRender=true skips the (slow) swiftshader render for
                # frames whose PNG already exists — the physics step still
                # runs, so the state is rebuilt in order on a resume.
                pg.evaluate('(h)=>{window.__noRender=h;}', have)
                pg.evaluate('(i)=>window.__applyFrame(i)', i)
                m = pg.evaluate('()=>window.__measure()')
                measures[i] = m
                if not have:
                    pg.wait_for_timeout(50)
                    pg.screenshot(path=path, timeout=120000)
                if i % 30 == 0:
                    log(f'frame {i}/{end} {m["segment"]} hookMag={m["hookMagMm"]} hookHead={m.get("hookMagHeadMm")} corner={m.get("cornerDragMm")} patchMax={m.get("patchMaxDragMm")} drag={m.get("fingertipDragMm")} force={m.get("pokeForceN")} tongue={m["tongueDispMm"]} sdf={m.get("tongueSdfMm")}')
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
    # Assemble the video (only if all frames exist).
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
