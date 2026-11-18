"""Two-hand hook clearance chart (pure-Python SVG).
Reads finger_eval_twohand.json + projection_results_twohand.json and writes
contact_clearance_twohand.svg: per-frame clearance over the beat [0,156]
for the rigid pairs (both hands) + the lattice cheek pairs, with the
-0.2 mm bar and green x markers for post-projection residuals.
"""
import json
import numpy as np

WORK = '.'
fe = json.load(open(f'{WORK}/finger_eval_twohand.json'))
pr = json.load(open(f'{WORK}/projection_results_twohand.json'))
beat = [r for r in fe['frames'] if 0 <= r['frame'] <= 156]
bf = [r['frame'] for r in beat]

W, H = 1200, 560
ML, MR, MT, MB = 70, 20, 120, 50
X0, X1 = 0, 156
Y0, Y1 = -10, 30

def X(f):
    return ML + (f - X0) / (X1 - X0) * (W - ML - MR)

def Y(v):
    return MT + (Y1 - v) / (Y1 - Y0) * (H - MT - MB)

def polyline(vals, color, width=1.6):
    pts = ' '.join(f'{X(f):.1f},{Y(v):.1f}' for f, v in zip(bf, vals) if v == v)
    return f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="{width}"/>'

pairs = [('index3:teeth_upper', 'R index seg3 vs UPPER TEETH (rigid)', '#c00000'),
         ('L-index3:teeth_upper', 'L index seg3 vs UPPER TEETH (rigid)', '#ff4d4d'),
         ('index3:lip_upper', 'R index seg3 vs UPPER LIP (rigid)', '#e69138'),
         ('L-index3:lip_upper', 'L index seg3 vs UPPER LIP (rigid)', '#f1c40f'),
         ('index3:cheek', 'R index seg3 vs cheek ROI (lattice)', '#2e75b6'),
         ('L-index3:cheek', 'L index seg3 vs cheek ROI (lattice)', '#5b9bd5')]
s = []
s.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
         f'viewBox="0 0 {W} {H}" font-family="sans-serif">')
s.append('<rect width="100%" height="100%" fill="white"/>')
s.append(f'<text x="{W/2}" y="22" text-anchor="middle" font-size="16" font-weight="bold">'
         'Adri TWO-HAND hook (Lane 4 clip-twohand.json): finger contact clearance per frame</text>')
s.append(f'<text x="{W/2}" y="42" text-anchor="middle" font-size="12">'
         'rigid pairs FAIL the bar on both hands (R teeth −3.19 mm, L teeth −4.85 mm); '
         'cheek is lattice-absorbed, not a rigid fail</text>')
for gv in range(-10, 31, 5):
    s.append(f'<line x1="{ML}" y1="{Y(gv):.1f}" x2="{W-MR}" y2="{Y(gv):.1f}" '
             f'stroke="#ddd" stroke-width="1"/>')
    s.append(f'<text x="{ML-6}" y="{Y(gv)+4:.1f}" text-anchor="end" font-size="11">{gv}</text>')
for gf in range(0, 157, 25):
    s.append(f'<text x="{X(gf):.1f}" y="{H-MB+20}" text-anchor="middle" font-size="11">{gf}</text>')
s.append(f'<text x="{W/2}" y="{H-8}" text-anchor="middle" font-size="12">'
         'clip frame (hook beat 0–156, Lane 4 two-hand clip, jawOpen_mp true jaw)</text>')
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
for i, (p, label, color) in enumerate(pairs):
    x = ML + 10 + (i % 3) * 390
    y = 66 + (i // 3) * 20
    s.append(f'<line x1="{x}" y1="{y}" x2="{x+28}" y2="{y}" stroke="{color}" stroke-width="2.5"/>')
    s.append(f'<text x="{x+34}" y="{y+4}" font-size="11">{label}</text>')
mx = max(r['correction_mm'] for r in pr['frames'])
wr = min(min(r['teeth_after'], r['lip_up_after'], r['lip_lo_after']) for r in pr['frames'])
s.append(f'<text x="{ML+10}" y="108" font-size="11" fill="green">'
         f'× green = post-projection residual (worst {wr:.2f} mm over {len(pr["frames"])} targets; '
         f'max correction {mx:.2f} mm)</text>')
s.append('</svg>')
open(f'{WORK}/contact_clearance_twohand.svg', 'w').write('\n'.join(s))
print('wrote contact_clearance_twohand.svg')
print('DONE')
