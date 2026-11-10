"""Engine-stage shots (three.js composite5.html) for a lash GLB.
Usage: python3 shots_engine.py <lash_glb_name_in_stage_assets> <outdir> <tag>
Renders: full front, full q34 (+52), full profile (+90), and eye closeups
(front both eyes via small-dist cam on each eye centre; q34 near/far eye;
profile eye). All frames 720x1280 from the stage's own shot()."""
import base64, os, sys
from playwright.sync_api import sync_playwright

CHROME = '/home/hatch/.cache/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell'
LASH, OUT, TAG = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)
EYE_R = (-0.0319, 0.2996, 0.1122)
EYE_L = (0.0319, 0.2996, 0.1122)
CTR = (0, 0.3005, 0.104)

url = (f'http://127.0.0.1:8843/_gnmcomposite-20261109/v3head/composite5.html'
       f'?head=gnm_head_v3_glam.glb&lash={LASH}')

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME,
                          args=['--use-angle=swiftshader', '--no-sandbox'])
    page = b.new_page(viewport={'width': 760, 'height': 1320})
    page.goto(url)
    page.wait_for_function('window.__ready === true', timeout=120000)
    print('log:', page.evaluate('window.__log'))

    def shot(name):
        page.wait_for_timeout(150)
        open(f'{OUT}/{TAG}_{name}.png', 'wb').write(
            base64.b64decode(page.evaluate('window.shot()')))
        print('shot', name)

    def cam_ext(az, el, dist, t):
        page.evaluate(f"window.setCamExt({az},{el},{dist},{t[0]},{t[1]},{t[2]})")

    # full frames via the stage's own gate cameras
    page.evaluate("window.setCam('front')"); shot('full_front')
    page.evaluate("window.setCam('q34')"); shot('full_q34')
    cam_ext(90, 0, 0.335, CTR); shot('full_profile')
    # closeups: dist 0.085 m on each eye centre (~phone-viewable crop size)
    cam_ext(0, -4.8, 0.085, EYE_R); shot('close_front_R')
    cam_ext(0, -4.8, 0.085, EYE_L); shot('close_front_L')
    cam_ext(52, 0, 0.085, EYE_L); shot('close_q34_near_L')
    cam_ext(52, 0, 0.085, EYE_R); shot('close_q34_far_R')
    cam_ext(90, 0, 0.085, EYE_L); shot('close_profile_L')
    b.close()
print('DONE')
