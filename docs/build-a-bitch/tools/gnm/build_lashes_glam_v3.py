"""GLAM lash pass 2 — lashes_glam.glb builder.

Fork of prep_geometry.py's build_lash (v1 natural set): same fitted lid-
margin curves, same seat, same GLB writer. Only the UPPER lash changes,
to the spec measured off Angel's glam reference frames (video 457 +
detail frames; px/iris instrument, work/lash_spec_raw.json):

  measured (median over 8 eye instances):
    * dark band tip reach above the lid line: 2.83 iris diameters
      (inner 2.79 / mid 2.84 / outer 3.00) — band = lashes+liner+shadow,
      inseparable at source resolution; the build targets the band's
      OUTER ENVELOPE conservatively: curved length 2.6 iris Ø, vertical
      rise 2.2 iris Ø, curl profile below.
    * band solid (dark fraction 1.00) through the first 0.5 iris Ø
      above the lid -> geometry kept opaque/solid through 0.55 iris Ø,
      feathered clump tips above.
    * wing: 0.67 eye-widths past the outer corner (median; asymmetric
      low outliers are hair occlusion) -> build 0.60.
    * curl: PCA streak stats unusable at source res; strands read
      near-vertical off the lid -> strong curl ramp (normal lift grows
      with arc fraction, tips curl back toward the brow).
  natural v1 contrast (same instrument family): upper reach 0.40
  apertures = 0.37 iris Ø, wing 0.10 eye-widths, 3-row ribbon.

Model units are metres. GNM eyeball iris Ø (from the gate's iris
boundary landmarks on the template) = 0.190 IOD; fitted-model aperture
(anchors.json) = 0.118 IOD. IOD here = 0.06399 m.

Geometry per upper eye:
  * 13 stations along the lid curve (Catmull n_per=6 over the 6-point
    outline), extended by a 9-station wing tail at 0.60 eye-widths.
  * 7 clump rows per station: each clump is a 4-wide x 2-deep ribbon
    segment following the curl; the dense band core (rows 0-2 shade
    ~opaque dark) sits inside the first 0.55 iris Ø of rise; rows
    stagger length (0.82..1.15 of spec) so the fringe is feathered.
Lower lashes: v1 geometry reused verbatim (part of the glam set asset,
unchanged from the natural set).

Outputs (build/): lashes_glam.npz, lashes_glam.glb, lash_build_report.json
"""
import sys, json
sys.path.insert(0, '/home/hatch/workspace/_gnmfit-20261109/stage/docs/build-a-bitch/tools/gnm')
sys.path.insert(0, '/home/hatch/workspace/_gnmfit2-20261109/work')
sys.path.insert(0, '/home/hatch/workspace/_gnmglam-20261109/work/build')
import numpy as np
from matched_camera_gate import barycentric_points, forward
import glam_geom
from glam_geom import S, write_glb
import json as _json
from matched_camera_gate import load_container as _lc, forward as _fwd
from matched_camera_gate_v2 import place_eyeballs as _pe, vertex_normals as _vn
_meta2, _S2 = _lc('/home/hatch/workspace/_gnmfit-20261109/stage/docs/build-a-bitch/tools/gnm/assets/gnm_head_web.bin')
_p3 = _json.load(open('/home/hatch/workspace/_gnmcomposite-20261109/repo/docs/build-a-bitch/proving-case/gnm-fit/angel-fernandez-gnm-params-v2.json'))
_fitted3 = _fwd(_meta2, _S2, identity=_p3['gnm']['identity']['coefficients'])
placed, _off3 = _pe(_fitted3, _fwd(_meta2, _S2), _S2)
normals = _vn(placed, _S2['triangles'])
lm = barycentric_points(_S2, placed)
IOD = float(np.linalg.norm(lm[36:42].mean(0) - lm[42:48].mean(0)))

OUT = '/home/hatch/workspace/_gnmcomposite-20261109/work/lashv3'
lm_t = barycentric_points(S, forward(glam_geom.meta, S))

# iris diameter on the model: iris material verts (id 5) of the eyeball
mat = S['material_id'].astype(int).ravel()
uv_src = S['uv_source'].astype(np.int64)
render_verts = placed[uv_src]
rmat = mat[uv_src]
iris_pts = {}
for side_name, cx in (('R', lm_t[36:42].mean(0)), ('L', lm_t[42:48].mean(0))):
    sel = render_verts[rmat == 5]
    d = np.linalg.norm(sel - cx, axis=1)
    iris_pts[side_name] = sel[d < 0.02]
IRIS_D = float(np.mean([np.linalg.norm(p.max(0) - p.min(0)) for p in iris_pts.values()])) \
    if all(len(p) for p in iris_pts.values()) else 0.190 * IOD
print('IOD m', round(IOD, 5), '| iris Ø m', round(IRIS_D, 5), '=', round(IRIS_D / IOD, 3), 'IOD')


def eye_parts(idxs):
    P = lm[idxs]
    best, pair = -1, None
    for i in range(6):
        for j in range(i + 1, 6):
            d = np.linalg.norm(P[i] - P[j])
            if d > best:
                best, pair = d, (i, j)
    c0, c1 = pair
    axis = P[c1] - P[c0]
    rest = [i for i in range(6) if i not in pair]
    top, bot = [], []
    for i in rest:
        t = ((P[i] - P[c0]) @ axis) / (axis @ axis)
        line_pt = P[c0] + t * axis
        (top if P[i][1] > line_pt[1] else bot).append(i)
    top.sort(key=lambda i: (P[i] - P[c0]) @ axis)
    bot.sort(key=lambda i: (P[i] - P[c0]) @ axis)
    centre = lm[27]
    outer, inner = (c0, c1) if abs(P[c0][0] - centre[0]) > abs(P[c1][0] - centre[0]) else (c1, c0)
    return dict(outer=idxs[outer], inner=idxs[inner],
                top=[idxs[i] for i in top], bot=[idxs[i] for i in bot])


eyes = {'R': eye_parts(list(range(36, 42))), 'L': eye_parts(list(range(42, 48)))}


def catmull(P, n_per=8):
    P = np.asarray(P, float)
    ext = np.vstack([P[0] + (P[0] - P[1]), P, P[-1] + (P[-1] - P[-2])])
    out = []
    for i in range(len(P) - 1):
        p0, p1, p2, p3 = ext[i], ext[i + 1], ext[i + 2], ext[i + 3]
        for t in np.linspace(0, 1, n_per, endpoint=False):
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t**2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t**3))
    out.append(P[-1])
    return np.array(out)


def nearest_normal(pt):
    i = int(np.argmin(((placed - pt) ** 2).sum(1)))
    return normals[i]


# ------------------------------------------------------------ glam spec
SPEC = dict(
    band_rise_iris=1.05,     # visible band reach above the eye opening
    solid_iris=0.55,         # opaque band core height
    wing_eyewidths=0.60,     # tail past outer corner
    wing_rise_iris=0.55,     # wing tip height above the corner
    rows=7,                  # clump rows per station
    row_jitter=(0.86, 1.1),  # per-row length stagger (feathered fringe)
    prof_mid=1.0, prof_inner=0.88, prof_outer=1.1,
    base_off_m=0.00055,      # v1 seat offset along surface normal
    hover_m=0.0008,          # strands hover just off the lid skin
    clump_w_frac=1.3,        # clump width / row pitch
)


def glam_upper(side):
    """Faux-lash band on a CYLINDRICAL frame around the eyeball.

    Root cause of two failed builds (documented in GLAM-LASHES.md): the
    fitted GNM eye outline wraps the eyeball — its "top" landmarks sit
    ~7.8 mm above the opening but hug the ball, so any frame built from
    lid-point pairs inherits the ball's dome and reads as strands
    sprouting mid-lid or floating. The band is therefore built in eye
    coordinates instead: origin = eyeball centre (measured from the
    material-4/5 verts), up = the opening's own axis (outer->inner
    corner chord tilted by the corner height difference), forward =
    head forward. Each station is an angle theta across the opening;
    the strand runs from the upper opening rim upward in the
    (up, forward) plane at constant lateral position — a curtain, like
    a real strip lash. Curl = forward bow growing with height.
    Reach/solid/wing per SPEC (measured)."""
    e = eyes[side]
    ctr2d = lm[e['top'] + e['bot']].mean(0) if False else None
    # eyeball centre from render verts of materials 4/5 near this eye
    mat_all = S['material_id'].astype(int).ravel()
    uv_src_l = S['uv_source'].astype(np.int64)
    rv = placed[uv_src_l]; rm = mat_all[uv_src_l]
    ref = lm[[e['outer'], e['inner']]].mean(0)
    sel = rv[(rm == 4) | (rm == 5)]
    d = np.linalg.norm(sel - ref, axis=1)
    ball = sel[d < 0.02]
    C = ball.mean(0)
    R_ball = float(np.linalg.norm(ball - C, axis=1).mean())
    corner_o, corner_i = lm[e['outer']], lm[e['inner']]
    lat = corner_i - corner_o
    eye_w = float(np.linalg.norm(lat))
    lat = lat / eye_w
    up = np.array([0.0, 1.0, 0.0])
    up = up - lat * (up @ lat); up = up / np.linalg.norm(up)
    fwd = np.cross(lat, up)
    if side == 'R':
        fwd = -fwd if fwd[2] < 0 else fwd
    else:
        fwd = -fwd if fwd[2] < 0 else fwd
    # opening rim points in eye frame
    top_all = [lm[e['outer']]] + [lm[i] for i in e['top']] + [lm[e['inner']]]
    bot_all = [lm[e['outer']]] + [lm[i] for i in e['bot']] + [lm[e['inner']]]
    axv = corner_i - corner_o
    def rim_at(P):
        t = ((P - corner_o) @ axv) / (axv @ axv)
        return t
    top_curve = catmull(np.array(sorted(top_all, key=rim_at)), 8)
    bot_curve = catmull(np.array(sorted(bot_all, key=rim_at)), 8)
    RISE = SPEC['band_rise_iris'] * IRIS_D
    pitch = eye_w / 26.0
    verts, cols, tris_out = [], [], []
    voff = 0

    def emit_station(anchor3, reach, prof_name):
        nonlocal voff, verts, cols, tris_out
        nrm = nearest_normal(anchor3)
        base = anchor3 + nrm * SPEC['base_off_m']
        for r in range(SPEC['rows']):
            jit = SPEC['row_jitter'][0] + (SPEC['row_jitter'][1] - SPEC['row_jitter'][0]) * \
                ((r * 0.61803 + (anchor3[0] * 977.0) % 1.0 + r * 0.31) % 1.0)
            rr = reach * jit
            if rr <= 0:
                continue
            lat_off = (r - (SPEC['rows'] - 1) / 2) * pitch / SPEC['rows']
            root = base + lat * lat_off
            w_half = 0.5 * pitch / SPEC['rows'] * SPEC['clump_w_frac']
            shade = 0.045 if r < 3 else 0.06
            ring = []
            # v3-seat: keep the LANDED curl; ADD a ball-clearance bow that
            # rises fast (sin^0.7 over the first half of the arc), peaks at
            # mid-arc and returns to the landed path at the tip (envelope
            # unchanged). The aperture sits in the strand's first ~45% of
            # arc on this model (opening 0.5 iris dia vs band rise 1.05).
            BOW_PEAK = 0.0028
            for tt in (0.0, 0.2, 0.45, 0.7, 1.0):
                bow = BOW_PEAK * np.sin(np.pi * tt) ** 0.7
                c = root + up * (rr * tt) + fwd * (0.30 * rr * tt * tt + SPEC['hover_m'] * tt + bow)
                hw = w_half * (1.0 - 0.5 * tt)
                ring.append((c - lat * hw, c + lat * hw))
            idx = []
            for a, b in ring:
                verts += [a, b]; cols += [shade, shade]
                idx += [voff, voff + 1]; voff += 2
            for k in range(len(ring) - 1):
                a, b, c2, d2 = idx[2 * k], idx[2 * k + 1], idx[2 * k + 2], idx[2 * k + 3]
                tris_out += [[a, b, c2], [b, d2, c2]]

    n_st = 27
    for i in range(n_st):
        u = i / (n_st - 1)                               # 0 outer -> 1 inner
        prof = SPEC['prof_mid'] + (SPEC['prof_inner'] - SPEC['prof_mid']) * max(0.0, (u - 0.55) / 0.45) \
            + (SPEC['prof_outer'] - SPEC['prof_mid']) * max(0.0, (0.3 - u) / 0.3)
        j = min(int(u * (len(top_curve) - 1)), len(top_curve) - 1)
        # anchor on the BASE of the upper lid: the fitted outline's top
        # landmarks ride the eyeball dome (up to 7.8 mm above the opening
        # at mid-eye); project the anchor down the local `up` axis by the
        # lid's own top-bottom separation so the band roots at the opening
        # rim like a real strip. Corners (separation ~0) are untouched.
        jb = min(int(u * (len(bot_curve) - 1)), len(bot_curve) - 1)
        sep = float(np.linalg.norm(top_curve[j] - bot_curve[jb]))
        anchor = top_curve[j] - up * sep * 0.92
        emit_station(anchor, RISE * prof, 'lid')
    # wing: stations past the outer corner along -lat, rising
    corner_top = top_curve[0]
    for k in range(1, 9):
        f = k / 8.0
        anchor = corner_top - lat * (SPEC['wing_eyewidths'] * eye_w * f) \
            + up * (SPEC['wing_rise_iris'] * IRIS_D * f ** 1.3)
        emit_station(anchor, SPEC['wing_rise_iris'] * IRIS_D * (1 - 0.3 * f), 'wing')
    return np.array(verts), np.array(tris_out), np.array(cols)


# lower lashes: v1 geometry verbatim (from build/lashes.npz, split by the
# same construction: v1 npz order is R-up, R-lo, L-up, L-lo blocks; rebuild
# lowers directly with prep_geometry's algorithm instead — deterministic)
def build_lower(side):
    e = eyes[side]
    pts = [lm[e['outer']]] + [lm[i] for i in e['bot']] + [lm[e['inner']]]
    ax = lm[e['inner']] - lm[e['outer']]
    pts = sorted(pts, key=lambda p: (p - lm[e['outer']]) @ ax)
    curve = catmull(np.array(pts), 16)
    aperture = float(np.linalg.norm(np.mean([lm[i] for i in e['top']], 0) - np.mean([lm[i] for i in e['bot']], 0)))
    max_len = 0.11 * aperture
    tail_dir = curve[0] - curve[3]
    tail_dir = tail_dir / (np.linalg.norm(tail_dir) + 1e-12)
    tail = curve[0] + tail_dir * 0.10 * np.linalg.norm(lm[e['inner']] - lm[e['outer']])
    curve = np.vstack([tail, curve])
    verts, cols = [], []
    n = len(curve)
    for i, p in enumerate(curve):
        s = i / (n - 1)
        nrm = nearest_normal(p)
        tang = curve[min(i + 1, n - 1)] - curve[max(i - 1, 0)]
        tang = tang / (np.linalg.norm(tang) + 1e-12)
        d = np.cross(tang, nrm); d = d / (np.linalg.norm(d) + 1e-12)
        if d[1] * -1.0 < 0:
            d = -d
        prof = np.sin(np.pi * np.clip(1 - s, 0, 1)) ** 0.8
        ripple = 1 + 0.035 * np.sin(s * 46.0)
        L = max_len * max(prof, 0.05) * ripple
        base = p + nrm * 0.00055
        mid = base + d * (L * 0.52) + nrm * 0.00105
        tip = base + d * L + nrm * 0.00095
        verts += [base, mid, tip]
        cols += [0.10, 0.10, 0.15]
    verts = np.array(verts)
    tris_out = []
    for i in range(n - 1):
        a, b = i * 3, (i + 1) * 3
        tris_out += [[a, b, a + 1], [b, b + 1, a + 1], [a + 1, b + 1, a + 2], [b + 1, b + 2, a + 2]]
    return verts, np.array(tris_out), np.array(cols)


all_v, all_t, all_c = [], [], []
voff = 0
report = {'spec': SPEC, 'iod_m': IOD, 'iris_d_m': IRIS_D, 'iris_d_iod': IRIS_D / IOD}
for side in ('R', 'L'):
    for fn, tag in ((glam_upper, 'glam_upper'), (build_lower, 'lower_v1')):
        v, t, c = fn(side)
        all_v.append(v); all_t.append(t + voff); all_c.append(c)
        report[f'{side}_{tag}'] = {'verts': len(v), 'tris': len(t)}
        voff += len(v)
LV = np.vstack(all_v); LT = np.vstack(all_t); LC = np.concatenate(all_c)
np.savez(f'{OUT}/lashes_glam.npz', verts=LV.astype(np.float32), tris=LT.astype(np.int64),
         shade=LC.astype(np.float32))
write_glb(f'{OUT}/lashes_glam.glb', LV, LT)
json.dump(report, open(f'{OUT}/lash_build_report.json', 'w'), indent=1)
print('lashes_glam:', LV.shape, LT.shape)
print(json.dumps(report, indent=1))
print('wrote lashes_glam.glb')
