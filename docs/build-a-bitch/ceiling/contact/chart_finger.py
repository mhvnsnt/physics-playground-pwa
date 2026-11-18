"""Proof charts for the Lane 5 hook contact measurement (pure-Python SVG —
system matplotlib is compiled against NumPy 1.x and fails on NumPy 2.5.4,
so no matplotlib; SVG is a first-class repo artifact anyway).

Reads finger_eval.json + projection_results.json (both in this workdir) and
writes two SVGs:
  1. contact_clearance_beat.svg — per-frame clearance (mm) over the hook
     beat [144,356] for the pairs that matter, with the -0.2 mm bar.
  2. worst_frame_f175_3d.svg — orthographic 3D view of the worst frame
     (f175): upper teeth, lip capsules, index finger segments, cheek ROI,
     before/after projection of the fingertip segment.
"""
import json
import numpy as np

WORK = '.'
fe = json.load(open(f'{WORK}/finger_eval.json'))
pr = json.load(open(f'{WORK}/projection_results.json'))
beat = [r for r in fe['frames'] if 144 <= r['frame'] <= 356]
bf = [r['frame'] for r in beat]

# ---------- chart 1: clearance ----------
W, H = 1200, 560
ML, MR, MT, MB = 70, 20, 120, 50
X0, X1 = 144, 356
Y0, Y1 = -10, 30

def X(f):
    return ML + (f - X0) / (X1 - X0) * (W - ML - MR)

def Y(v):
    return MT + (Y1 - v) / (Y1 - Y0) * (H - MT - MB)

def polyline(vals, color, width=1.6):
    pts = ' '.join(f'{X(f):.1f},{Y(v):.1f}' for f, v in zip(bf, vals)
                   if v == v)
    return f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="{width}"/>'

pairs = [('index3:teeth_upper', 'index seg3 vs UPPER TEETH (rigid)', '#c00000'),
         ('index3:lip_upper', 'index seg3 vs UPPER LIP (rigid)', '#e69138'),
         ('index3:cheek', 'index seg3 vs cheek ROI (lattice)', '#2e75b6'),
         ('index2:cheek', 'index seg2 vs cheek ROI (lattice)', '#5b9bd5'),
         ('thumb3:cheek', 'thumb seg3 vs cheek ROI (lattice)', '#70ad47')]
s = []
s.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
         f'viewBox="0 0 {W} {H}" font-family="sans-serif">')
s.append('<rect width="100%" height="100%" fill="white"/>')
s.append(f'<text x="{W/2}" y="22" text-anchor="middle" font-size="16" font-weight="bold">'
         'Adri two-hand hook (v3 testbed): finger contact clearance per frame</text>')
s.append(f'<text x="{W/2}" y="42" text-anchor="middle" font-size="12">'
         'rigid pairs FAIL the bar (teeth −4.81 mm @f175, lip −2.56 mm @f293); '
         'cheek is lattice-absorbed, not a rigid fail</text>')
for gv in range(-10, 31, 5):
    s.append(f'<line x1="{ML}" y1="{Y(gv):.1f}" x2="{W-MR}" y2="{Y(gv):.1f}" '
             f'stroke="#ddd" stroke-width="1"/>')
    s.append(f'<text x="{ML-6}" y="{Y(gv)+4:.1f}" text-anchor="end" font-size="11">{gv}</text>')
for gf in range(150, 357, 50):
    s.append(f'<text x="{X(gf):.1f}" y="{H-MB+20}" text-anchor="middle" font-size="11">{gf}</text>')
s.append(f'<text x="{W/2}" y="{H-8}" text-anchor="middle" font-size="12">'
         'clip frame (hook beat 144–356, dejittered 391f testbed)</text>')
s.append(f'<text x="18" y="{H/2}" text-anchor="middle" font-size="12" '
         f'transform="rotate(-90 18 {H/2})">clearance (mm) — negative = interpenetration</text>')
s.append(f'<line x1="{ML}" y1="{Y(0):.1f}" x2="{W-MR}" y2="{Y(0):.1f}" stroke="black" '
         'stroke-width="1" stroke-dasharray="2,3"/>')
s.append(f'<line x1="{ML}" y1="{Y(-0.2):.1f}" x2="{W-MR}" y2="{Y(-0.2):.1f}" stroke="red" '
         'stroke-width="1.5" stroke-dasharray="6,4"/>')
s.append(f'<text x="{ML+6}" y="{Y(-0.2)-6:.1f}" font-size="11" fill="red">'
         'acceptance bar −0.2 mm</text>')
for p, label, color in pairs:
    vals = [r['pairs'].get(p, np.nan) for r in beat]
    s.append(polyline(vals, color))
for r in pr['frames']:
    for v in (r['teeth_after'], r['lip_up_after'], r['lip_lo_after']):
        x, y = X(r['frame']), Y(v)
        s.append(f'<path d="M{x-5:.1f},{y-5:.1f} L{x+5:.1f},{y+5:.1f} '
                 f'M{x+5:.1f},{y-5:.1f} L{x-5:.1f},{y+5:.1f}" stroke="green" stroke-width="2"/>')
lx, ly = ML + 10, 66
for i, (p, label, color) in enumerate(pairs):
    col = i % 3
    row = i // 3
    x = ML + 10 + col * 390
    y = 66 + row * 20
    s.append(f'<line x1="{x}" y1="{y}" x2="{x+28}" y2="{y}" stroke="{color}" stroke-width="2.5"/>')
    s.append(f'<text x="{x+34}" y="{y+4}" font-size="11">{label}</text>')
s.append(f'<text x="{ML+10}" y="108" font-size="11" fill="green">'
         '× green = post-projection residual (all ≥ −0.00 mm; max correction 6.44 mm @f174)</text>')
s.append('</svg>')
open(f'{WORK}/contact_clearance_beat.svg', 'w').write('\n'.join(s))
print('wrote contact_clearance_beat.svg')

# ---------- chart 2: worst frame (f175), two orthographic panels ----------
# Front view (x horizontal, y vertical) + top view (x horizontal, z vertical),
# both cropped tight to the mouth, so the fingertip-vs-teeth geometry reads.
src = open('project_fingers.py').read()
cut = src.index('R3 = FINGER_R')
exec(compile(src[:cut], 'project_fingers_part', 'exec'))
R3 = FINGER_R['DEF-f_index.03.R']
f = [x for x in frames if x['i'] == 175][0]
g = frame_geom(f)
pts = g['fingers']['R']['index']
# re-derive the f175 projection translation
a, b = pts[2].copy(), pts[3].copy()
lip_up = [(ca, cb) for half, ca, cb in g['lip_world'] if half == 'upper']
for _ in range(30):
    d_teeth, ps, pt, ti, nrm = seg_tri_closest(a, b, g['up_w'], up_tris)
    c_teeth = (d_teeth - R3) * 1000
    lip_best = None
    for ca, cb in lip_up:
        d, ps2, pt2 = seg_seg_closest(a, b, ca, cb)
        c = (d - (R3 + LIP_R)) * 1000
        if lip_best is None or c < lip_best[0]:
            lip_best = (c, d, ps2, pt2)
    c_lip, d_lip, ps_l, pt_l = lip_best
    if c_teeth >= 0 and c_lip >= 0:
        break
    if c_teeth <= c_lip:
        pen = -c_teeth / 1000
        n = (ps - pt) / np.linalg.norm(ps - pt) if d_teeth > 1e-9 else nrm
        if d_teeth <= 1e-9 and np.dot((a + b) / 2 - pt, n) < 0:
            n = -n
        push = n * pen
    else:
        pen = -c_lip / 1000
        n = (ps_l - pt_l) / (np.linalg.norm(ps_l - pt_l) + 1e-15)
        push = n * pen
    a = a + push; b = b + push
proj_a, proj_b = a, b
r175 = [r for r in pr['frames'] if r['frame'] == 175][0]

W2, H2 = 1100, 620
s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W2}" height="{H2}" '
     f'viewBox="0 0 {W2} {H2}" font-family="sans-serif">',
     '<rect width="100%" height="100%" fill="white"/>',
     f'<text x="{W2/2}" y="24" text-anchor="middle" font-size="16" font-weight="bold">'
     'Worst rigid frame f175: index fingertip segment vs upper teeth</text>',
     f'<text x="{W2/2}" y="46" text-anchor="middle" font-size="12">'
     f'clearance −4.81 mm before → 0.00 mm after projection (correction {r175["correction_mm"]:.2f} mm)</text>']

def panel(x0, y0, w, h, title, u_idx, v_idx, u_range, v_range):
    """Orthographic panel: point -> px via (u_idx, v_idx) world axes."""
    out = [f'<text x="{x0 + w/2}" y="{y0 - 8}" text-anchor="middle" font-size="13" '
           f'font-weight="bold">{title}</text>',
           f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="none" stroke="#999"/>']
    def P(p):
        u = (p[u_idx] - u_range[0]) / (u_range[1] - u_range[0]) * w
        v = (p[v_idx] - v_range[0]) / (v_range[1] - v_range[0]) * h
        return (x0 + u, y0 + h - v)
    def dot(p, color, r=2.5):
        x, y = P(p)
        return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{color}"/>'
    def seg(p, q, color, wd=4, dash=''):
        x1, y1 = P(p); x2, y2 = P(q)
        d = f' stroke-dasharray="{dash}"' if dash else ''
        return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                f'stroke="{color}" stroke-width="{wd}" stroke-linecap="round"{d}/>')
    for p in g['cheek_w'][::5]:
        out.append(dot(p, '#ecd9b8', 1.5))
    for p in g['up_w'][::4]:
        out.append(dot(p, '#777777', 2.5))
    for half, ca, cb in g['lip_world']:
        out.append(seg(ca, cb, 'red' if half == 'upper' else 'blue', 5))
    for k in range(3):
        out.append(seg(pts[k], pts[k + 1], 'green', 6))
    out.append(seg(proj_a, proj_b, 'lime', 6, '8,5'))
    out.append(dot(pts[3], 'darkgreen', 7))
    out.append(dot(proj_b, 'lime', 7))
    # capsule radius circle around the pre-projection fingertip (shows the overlap)
    cx, cy = P(pts[3])
    r_px = (R3 / (u_range[1] - u_range[0])) * w
    out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r_px:.1f}" fill="none" '
               f'stroke="darkgreen" stroke-width="1.5" stroke-dasharray="3,3"/>')
    out.append(f'<text x="{x0+6}" y="{y0+h-6}" font-size="11">dashed circle = fingertip capsule r=5.26 mm</text>')
    return '\n'.join(out)

s.append(panel(40, 80, 500, 440, 'FRONT view (x →, y ↑) — face-on',
               0, 1, (-0.07, 0.07), (1.55, 1.67)))
s.append(panel(560, 80, 500, 440, 'TOP view (x →, z ↑) — depth; mouth faces up',
               0, 2, (-0.07, 0.07), (0.02, 0.13)))
legend = [('#777777', 'upper teeth (points)'), ('red', 'upper lip capsule'),
          ('blue', 'lower lip capsule'), ('#ecd9b8', 'cheek ROI (points)'),
          ('green', 'index finger segs 1–3 (before)'),
          ('lime', 'index seg3 after projection (dashed)')]
for i, (color, label) in enumerate(legend):
    lx = 60 + (i % 3) * 360
    ly = H2 - 62 + (i // 3) * 24
    s.append(f'<line x1="{lx}" y1="{ly}" x2="{lx+28}" y2="{ly}" stroke="{color}" stroke-width="4"/>')
    s.append(f'<text x="{lx+34}" y="{ly+4}" font-size="12">{label}</text>')
s.append('</svg>')
open(f'{WORK}/worst_frame_f175_3d.svg', 'w').write('\n'.join(s))
print('wrote worst_frame_f175_3d.svg')
print('DONE')
