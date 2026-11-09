#!/usr/bin/env python3
"""solve_framing.py — frame the render camera to match the SOURCE video's
framing, measured from the tracked source landmarks (cup beat):
  source IOD = 0.283 of frame width; eye line at 0.365 of frame height.
Solves camOff.z and lookOff.y by projecting the rig's measured eye positions
through the virtual camera (fov 33, 540x960). No screenshots, no eyeballing.

Usage: python3 solve_framing.py <www_dir> <render_data.json> <out framing.json>
"""
import json, os, sys, threading, http.server, socketserver
import numpy as np

PORT = 8995
TANV = np.tan(np.radians(33 / 2))
ASPECT = 540 / 960
TARGET_IOD_PX = 0.283 * 540      # cup-beat median, measured from the source
TARGET_EYE_Y = 0.365 * 960


def project(P, C, L):
    fwd = L - C; fwd /= np.linalg.norm(fwd)
    right = np.cross(fwd, [0, 1, 0]); right /= np.linalg.norm(right)
    upv = np.cross(right, fwd)
    v = P - C
    xc, yc, zc = v @ right, v @ upv, v @ fwd
    ndc_x = xc / (zc * TANV * ASPECT)
    ndc_y = yc / (zc * TANV)
    return np.array([(ndc_x + 1) / 2 * 540, (1 - ndc_y) / 2 * 960])


def main():
    www, data_p, out_p = map(os.path.abspath, sys.argv[1:4])
    os.chdir(www)
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), http.server.SimpleHTTPRequestHandler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    from playwright.sync_api import sync_playwright
    data = json.load(open(os.path.abspath(data_p)))
    with sync_playwright() as p:
        b = p.chromium.launch(
            executable_path='/home/hatch/.cache/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell',
            args=['--enable-unsafe-swiftshader', '--use-gl=angle', '--use-angle=swiftshader', '--no-sandbox'])
        pg = b.new_page(viewport={'width': 540, 'height': 960})
        pg.goto(f'http://127.0.0.1:{PORT}/index.html')
        pg.wait_for_function('window.__ready===true', timeout=90000)
        A = np.array(pg.evaluate('()=>window.__headPos'), float)
        pg.evaluate('(o)=>window.__setCfg(o)', data['cfg'])
        pg.evaluate('(d)=>window.__applyFrame(d)', data['frames'][30])
        m = pg.evaluate('()=>window.__measure()')
        b.close()
    httpd.shutdown()
    eL, eR = np.array(m['eyeL']), np.array(m['eyeR'])
    eye_mid = (eL + eR) / 2

    def residuals(x):
        z, look_y = x
        C = A + np.array([0.005, 0.0, z])
        L = A + np.array([0.0, look_y, 0.03])
        pL, pR = project(eL, C, L), project(eR, C, L)
        iod_px = abs(pR[0] - pL[0])
        eye_y = (pL[1] + pR[1]) / 2
        return np.array([iod_px - TARGET_IOD_PX, eye_y - TARGET_EYE_Y])

    x = np.array([0.71, -0.035])
    for _ in range(30):
        r = residuals(x)
        if np.max(np.abs(r)) < 0.3:
            break
        J = np.zeros((2, 2))
        for j in range(2):
            dx = np.zeros(2); dx[j] = 1e-4
            J[:, j] = (residuals(x + dx) - r) / 1e-4
        x = x - np.linalg.solve(J, r)
    z, look_y = x
    out = {'camOff': [0.005, 0.0, round(float(z), 4)], 'lookOff': [0.0, round(float(look_y), 4), 0.03]}
    json.dump(out, open(out_p, 'w'), indent=1)
    print('framing solved:', out, 'residuals(px):', residuals(x).round(2))


if __name__ == '__main__':
    main()
