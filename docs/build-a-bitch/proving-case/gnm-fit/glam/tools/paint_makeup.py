"""Makeup painter: composites the glam makeup layer over the v2 skin bake.

Works in UV space via the 3D position map (prep_geometry.py): every texel
knows its 3D position on the fitted head, so liner / shadow / brow / lip
work is placed by 3D distance to the measured anchor polylines — seam-safe.

Outputs (build/):
  gnm_glam_bake_v1.png     full composite (v2 bake + makeup)  <- renderer input
  gnm_glam_makeup_rgba.png makeup-only RGBA overlay (toggleable layer)
  paint_report.json        what was painted, coverage stats
"""
import json
import numpy as np
from PIL import Image

B = '/home/hatch/workspace/_gnmglam-20261109/work/build'
BAKE = '/home/hatch/workspace/_gnmfit2-20261109/work/bake_v2.png'

d = np.load(f'{B}/uv_position.npz')
pos, valid = d['pos'].astype(np.float64), d['valid']
if 'spread' in d:
    valid = valid & (d['spread'] < 0.0025)   # contested UV-sheet texels stay unpainted
    print('spread gate: contested texels excluded:', int((d['spread'] >= 0.0025).sum()))
A = json.load(open(f'{B}/anchors.json'))
IOD = A['iod_m']
bake = np.asarray(Image.open(BAKE).convert('RGB'), dtype=np.float64) / 255.0
H, W, _ = bake.shape
P = pos.reshape(-1, 3)
V = valid.ravel()

def seg_dist(P, A_, B_):
    AB = B_ - A_
    t = np.clip(((P - A_) @ AB) / (AB @ AB + 1e-18), 0, 1)
    return np.linalg.norm(P - (A_ + t[:, None] * AB), axis=1), t

def poly_dist(P, pts):
    pts = np.array(pts, float)
    best = np.full(len(P), 1e9)
    bt = np.zeros(len(P))
    for i in range(len(pts) - 1):
        dd, t = seg_dist(P, pts[i], pts[i + 1])
        m = dd < best
        best[m], bt[m] = dd[m], (i + t[m]) / (len(pts) - 1)
        # note: bt approximated by segment index fraction; enough for wing logic
    return best

def smooth(x, a, b):
    return np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))

overlay_rgb = np.zeros((len(P), 3))
overlay_a = np.zeros(len(P))
report = {}

def apply(mask, colour, alpha):
    global overlay_rgb, overlay_a
    m = mask & (alpha > overlay_a)
    overlay_rgb[m] = colour
    overlay_a[m] = np.maximum(overlay_a[m], alpha[m])

# ---------------------------------------------------------------- eyes
for side in ('R', 'L'):
    e = A['eyes'][side]
    outer, inner = np.array(e['outer']), np.array(e['inner'])
    top = [outer] + [np.array(p) for p in e['top']] + [inner]
    bot = [outer] + [np.array(p) for p in e['bot']] + [inner]
    brow = np.array(A['brows'][side])
    aperture = float(np.linalg.norm(np.mean(e['top'], 0) - np.mean(e['bot'], 0)))
    eye_w = float(np.linalg.norm(inner - outer))
    lid_c = np.mean(top, 0)
    brow_dir = brow.mean(0) - lid_c
    brow_dir = brow_dir / np.linalg.norm(brow_dir)
    # liner: band above upper margin
    d_top = poly_dist(P, top)
    rel = P - lid_c
    upness = rel @ brow_dir                       # + toward brow
    liner_band = (upness > -0.0005)
    a_liner = (1 - smooth(d_top, 0.0011, 0.0028)) * 0.96
    apply(liner_band & V, np.array([0.045, 0.038, 0.042]), a_liner * liner_band)
    report[f'{side}_liner_texels'] = int((liner_band & V & (a_liner > 0.05)).sum())
    # wing: past the outer corner, along outer->(away from inner), near lid line
    wing_dir = (outer - inner) / np.linalg.norm(outer - inner)
    relw = P - outer
    along = relw @ wing_dir
    perp = np.linalg.norm(relw - along[:, None] * wing_dir, axis=1)
    a_wing = ((1 - smooth(along, 0.10 * eye_w, 0.30 * eye_w))
              * smooth(along, -0.005 * eye_w, 0.015 * eye_w)
              * (1 - smooth(perp, 0.0008, 0.0020)) * 0.95)
    apply(V, np.array([0.045, 0.038, 0.042]), a_wing)
    report[f'{side}_wing_texels'] = int((V & (a_wing > 0.05)).sum())
    # shadow: soft warm gradient above liner toward brow
    a_shadow = (1 - smooth(d_top, 0.006, 0.016)) * smooth(d_top, 0.0012, 0.003) * 0.38 * (upness > 0)
    apply(V, np.array([0.34, 0.22, 0.16]), a_shadow)
    # lower lash line: thin, softer
    d_bot = poly_dist(P, bot)
    downness = -(rel @ brow_dir)
    a_low = (1 - smooth(d_bot, 0.0004, 0.0010)) * 0.34 * (downness > -0.0005)
    apply(V, np.array([0.10, 0.07, 0.06]), a_low)
    # brow: darken + fill toward the measured glam darkness (+21 gray levels)
    d_brow = poly_dist(P, brow.tolist())
    a_brow = (1 - smooth(d_brow, 0.0016, 0.0034)) * 0.62
    apply(V, np.array([0.13, 0.095, 0.075]), a_brow)
    report[f'{side}_brow_texels'] = int((V & (a_brow > 0.05)).sum())

# ---------------------------------------------------------------- lips
outer = np.array(A['lips_outer'])
centre = np.array(A['lip_centre'])
d_out = poly_dist(P, outer.tolist() + [outer[0].tolist()])
# current lip colour: sample bake inside the vermilion (close to outer polyline, inside mouth box)
mouth_hw = np.linalg.norm(outer[0] - outer[6]) / 2
in_box = (np.abs(P[:, 0] - centre[0]) < mouth_hw * 1.15) & (np.abs(P[:, 1] - centre[1]) < 0.014) & (P[:, 2] > centre[2] - 0.004)
lip_like = in_box & V & (bake.reshape(-1, 3)[:, 0] > bake.reshape(-1, 3)[:, 1] + 0.06)
# containment: the colour test alone catches warm shadow skin well outside
# the vermilion (paint reached 14 mm below centre). Restrict to texels whose
# surface position lies inside the lip landmark loop (xy projection) or
# within the thin overdraw ring of it.
from matplotlib.path import Path as _Path
_loop = _Path(np.stack([outer[:, 0], outer[:, 1]], 1))
inside_loop = _loop.contains_points(np.stack([P[:, 0], P[:, 1]], 1))
lip_like = lip_like & (inside_loop | (d_out < 0.0007))
med_lip = np.median(bake.reshape(-1, 3)[lip_like], 0) if lip_like.sum() > 50 else np.array([0.55, 0.30, 0.28])
print('lip texels sampled:', int(lip_like.sum()), 'median lip colour:', np.round(med_lip * 255, 1))
deep = np.clip(med_lip * np.array([0.96, 0.80, 0.84]), 0, 1)     # deeper, more saturated
# colour extent: existing lip colour + 0.7 mm overdraw beyond the outer polyline
zone = V & (inside_loop | (d_out < 0.0007))
a_lip = np.where(lip_like, 0.88, 0.80 * (1 - smooth(d_out, 0.0003, 0.0007)))
# inside the vermilion: MULTIPLY blend so the bake's own shading (cupid's
# bow, mouth line, lower-lip highlight) survives; flat deep colour only on
# the thin overdraw ring outside the vermilion
mult = bake.reshape(-1, 3) * np.array([0.90, 0.74, 0.78])
m_in = zone & lip_like & (a_lip > overlay_a)
overlay_rgb[m_in] = mult[m_in]; overlay_a[m_in] = a_lip[m_in]
m_ring = zone & ~lip_like & (a_lip > overlay_a)
overlay_rgb[m_ring] = deep; overlay_a[m_ring] = a_lip[m_ring]
report['lip_texels'] = int((zone & (a_lip > 0.05)).sum())
# gloss: soft specular on the lower-lip centre band
lower = (P[:, 1] < centre[1]) & (np.abs(P[:, 0] - centre[0]) < mouth_hw * 0.38) & lip_like
a_gloss = 0.30 * np.exp(-((P[:, 1] - (centre[1] - 0.0045)) / 0.0022) ** 2) * lower
m = lower & (a_gloss > overlay_a)
overlay_rgb[m] = np.array([1.0, 0.93, 0.90])
overlay_a[m] = a_gloss[m]
report['gloss_texels'] = int((a_gloss > 0.05).sum())


# ---------------------------------------------------------------- cleanup
# Drop overlay components not anchored at a real feature: seam-sheet texels
# of the spherical unwrap can carry foreign positions and picked up liner
# colour along the jaw crease. Keep only components within 48 px of an
# anchor texel (texel whose stored 3D position is closest to an anchor).
from scipy import ndimage
Aimg = overlay_a.reshape(H, W)
lab, ncomp = ndimage.label(Aimg > 0.03)
anchor_pts = []
for side in ('R', 'L'):
    e = A['eyes'][side]
    anchor_pts += [e['outer'], e['inner']] + e['top'] + e['bot'] + A['brows'][side]
anchor_pts += A['lips_outer'] + [A['lip_centre']]
flat_pos = pos.reshape(-1, 3)
keep_tex = []
for ap in anchor_pts:
    dd = ((flat_pos - np.array(ap)) ** 2).sum(1)
    dd[~valid.ravel()] = 1e18
    keep_tex.append(int(np.argmin(dd)))
keep_labels = set()
Hh, Ww = Aimg.shape
for t in keep_tex:
    y, x = divmod(t, Ww)
    for dy in range(-48, 49, 8):
        for dx in range(-48, 49, 8):
            yy, xx = y + dy, x + dx
            if 0 <= yy < Hh and 0 <= xx < Ww and lab[yy, xx] > 0:
                keep_labels.add(int(lab[yy, xx]))
drop = np.isin(lab, [l for l in range(1, ncomp + 1) if l not in keep_labels])
report['components_total'] = int(ncomp)
report['components_kept'] = len(keep_labels)
report['texels_dropped_cleanup'] = int((drop & (Aimg > 0.03)).sum())
overlay_a = np.where(drop.ravel() & (overlay_a > 0), 0.0, overlay_a)
overlay_rgb = np.where((drop.ravel() & (overlay_a <= 0))[:, None], 0.0, overlay_rgb)

# ---------------------------------------------------------------- composite
ov_rgb = overlay_rgb.reshape(H, W, 3)
ov_a = overlay_a.reshape(H, W, 1)
comp = bake * (1 - ov_a) + ov_rgb * ov_a
Image.fromarray((np.clip(comp, 0, 1) * 255).astype(np.uint8)).save(f'{B}/gnm_glam_bake_v1.png')
rgba = np.dstack([ov_rgb.reshape(H, W, 3), overlay_a.reshape(H, W, 1)])
Image.fromarray((np.clip(rgba, 0, 1) * 255).astype(np.uint8)).save(f'{B}/gnm_glam_makeup_rgba.png')
report['total_makeup_texels'] = int((overlay_a > 0.03).sum())
json.dump(report, open(f'{B}/paint_report.json', 'w'), indent=1)
print(json.dumps(report, indent=1))
