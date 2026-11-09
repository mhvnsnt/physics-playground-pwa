"""GLAM measurement pass — Angel Fernandez held examples vs the bare v2 fit.

One instrument (the repo's vendored MediaPipe FaceLandmarker) tracks every
example; all distances are reported in IOD units (iris-centre distance),
the same normalisation discipline as the matched-camera gate.

Per example it records, per eye:
  * anatomical aperture height / width (lid-margin landmarks),
  * visible iris fraction  = aperture height / iris diameter,
  * DARK EXTENT: how far the contiguous dark (liner/lash/shadow) region
    reaches above the upper lid line, in aperture heights, and how far
    it extends past the outer corner (the wing), in eye widths.
    Makeup enlarges the APPARENT eye mostly through this dark extent,
    not by moving the lid margin — so the delta table separates the two.
  * brow darkness vs a cheek skin reference, and brow-to-lid gap.
And for the mouth:
  * mouth width, upper / lower vermilion heights, total vermilion
    height / mouth width, upper:lower ratio (Ls-Sto / Sto-Li convention).

Classes are assigned by the caller (spec JSON): GLAM_VIDEO457 (her full
presented look, the fit's own source video), LIGHT_GLAM_AFRO (the
owner-supplied afro-era screenshots — lighter makeup, low source
resolution, quality-flagged), GLAM_Q34 (the 482 3/4 frame; front metrics
are foreshortened and excluded from front aggregates), BARE_RENDER
(the landed v2 fit renders — identity + her texture, NO makeup: the
layer's zero point).

Usage:
  python3 glam_measure.py --model=face_landmarker.task \
      --spec=examples.json --out=glam_metrics.json [--debug-dir=dir]
"""

import argparse
import json
import os

import numpy as np
from PIL import Image, ImageDraw

# MediaPipe 478-point topology (subject-relative naming as in the gate:
# 33/133 = subject-right eye corners, 263/362 = subject-left).
EYES = {
    'R': dict(outer=33, inner=133,
              top=[246, 161, 160, 159, 158, 157, 173],
              bottom=[7, 163, 144, 145, 153, 154, 155],
              iris_c=468, iris_b=[469, 470, 471, 472]),
    'L': dict(outer=263, inner=362,
              top=[466, 388, 387, 386, 385, 384, 398],
              bottom=[249, 390, 373, 374, 380, 382],
              iris_c=473, iris_b=[474, 475, 476, 477]),
}
BROWS = {'R': [70, 63, 105, 66, 107, 55, 65, 52, 53, 46],
         'L': [336, 296, 334, 293, 300, 285, 295, 282, 283, 276]}
LIP_TOP_OUT, LIP_BOT_OUT = 0, 17
LIP_TOP_IN, LIP_BOT_IN = 13, 14
MOUTH_L, MOUTH_R = 61, 291
CHEEK = {'R': 116, 'L': 345}
OVAL = [10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365,
        379, 400, 377, 152, 148, 176, 149, 150, 136, 172, 58, 132, 93, 234,
        127, 162, 21, 54, 103, 67, 109]
BANDS = [(0.0, 0.25), (0.25, 0.5), (0.5, 0.75), (0.75, 1.0), (1.0, 1.5),
         (1.5, 2.0)]


def make_landmarker(model_path):
    import mediapipe as mp
    from mediapipe.tasks import python as mp_python
    from mediapipe.tasks.python import vision as mp_vision
    opts = mp_vision.FaceLandmarkerOptions(
        base_options=mp_python.BaseOptions(model_asset_path=model_path),
        running_mode=mp_vision.RunningMode.IMAGE, num_faces=1,
        output_face_blendshapes=False,
        output_facial_transformation_matrixes=False)
    return mp_vision.FaceLandmarker.create_from_options(opts)


def track(landmarker, path):
    import mediapipe as mp
    res = landmarker.detect(mp.Image.create_from_file(path))
    if not res.face_landmarks:
        return None, None
    im = Image.open(path)
    L = np.array([[p.x * im.width, p.y * im.height]
                  for p in res.face_landmarks[0]])
    return L, np.asarray(im.convert('RGB'))


def resample(poly, n=17):
    """Resample an (k,2) polyline to n points by arc length."""
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(poly, axis=0), axis=1))]
    if d[-1] == 0:
        return np.repeat(poly[:1], n, axis=0)
    t = np.linspace(0, d[-1], n)
    return np.stack([np.interp(t, d, poly[:, 0]),
                     np.interp(t, d, poly[:, 1])], axis=1)


def eye_frame(L, spec):
    """Local eye coords: origin at inner corner, u along inner->outer,
    v perpendicular with the upper lid at positive v."""
    inner, outer = L[spec['inner']], L[spec['outer']]
    axis = outer - inner
    width = np.linalg.norm(axis)
    ex = axis / width
    ey = np.array([-ex[1], ex[0]])
    top_c = L[spec['top']].mean(axis=0)
    if (top_c - inner) @ ey < 0:
        ey = -ey
    return inner, ex, ey, width


def to_local(P, origin, ex, ey):
    Q = P - origin
    return np.stack([Q @ ex, Q @ ey], axis=-1)


def eye_metrics(L, img, side, iod):
    spec = EYES[side]
    origin, ex, ey, width = eye_frame(L, spec)
    top = resample(np.vstack([L[spec['inner']], L[spec['top']],
                              L[spec['outer']]]))
    bot = resample(np.vstack([L[spec['inner']], L[spec['bottom']],
                              L[spec['outer']]]))
    tl = to_local(top, origin, ex, ey)
    bl = to_local(bot, origin, ex, ey)
    aperture = float(np.mean(tl[:, 1] - bl[:, 1]))
    heights = tl[:, 1] - bl[:, 1]
    n_h = len(heights)
    aperture_central = float(np.mean(heights[n_h // 4: 3 * n_h // 4]))
    aperture_max = float(np.max(heights))
    iris_b = L[spec['iris_b']]
    iris_d = float((np.linalg.norm(iris_b[0] - iris_b[2]) +
                    np.linalg.norm(iris_b[1] - iris_b[3])) / 2)
    out = {
        'aperture_h_iod': aperture / iod,
        'aperture_central_iod': aperture_central / iod,
        'aperture_max_iod': aperture_max / iod,
        'aperture_w_iod': width / iod,
        'aperture_h_over_w': aperture / width,
        'iris_diameter_iod': iris_d / iod,
        'visible_iris_fraction': aperture / iris_d if iris_d else None,
    }
    # ---- dark extent (liner / lash / shadow) ------------------------------
    gray = np.asarray(Image.fromarray(img).convert('L'), dtype=np.float64)
    # Skin reference: the brightest plausible skin patch among both cheeks,
    # forehead (10) and mid-forehead (151). In the video frames her bob
    # covers both cheek landmarks with dark hair, which poisoned a
    # cheek-only reference (dark "skin" -> nothing counts as dark ->
    # negative bands, negative brow darkness). Hair is darker than any of
    # these patches, so the max-of-medians selects skin.
    skin = 200.0
    meds = []
    for li in (CHEEK['R'], CHEEK['L'], 10, 151):
        r = max(4, int(0.07 * iod))
        cx, cy = int(L[li][0]), int(L[li][1])
        patch = gray[max(0, cy - r):cy + r, max(0, cx - r):cx + r]
        if patch.size:
            meds.append(float(np.median(patch)))
    plaus = [m for m in meds if m < 248.0]
    if plaus:
        skin = max(plaus)
    # Face-oval mask: samples outside the face silhouette (hair beside the
    # cheeks, the dark background of the gate renders) poisoned earlier
    # versions of this measure (wings and bands running to the grid cap).
    from matplotlib.path import Path as MplPath
    oval = MplPath(L[OVAL])
    # sample a grid in eye-local coords
    us = np.linspace(-0.75, 1.75, 251)
    vs = np.linspace(-1.1, 2.6, 186)
    UU, VV = np.meshgrid(us, vs)
    P = (origin[None, None, :] + (UU * width)[..., None] * ex[None, None, :] +
         (VV * aperture)[..., None] * ey[None, None, :])
    xi = np.clip(P[..., 0].astype(int), 0, gray.shape[1] - 1)
    yi = np.clip(P[..., 1].astype(int), 0, gray.shape[0] - 1)
    inside = oval.contains_points(P.reshape(-1, 2)).reshape(P.shape[:2])
    gray_g = gray[yi, xi]
    dark = (gray_g < (skin - 38)) & inside
    lid_top = np.interp(us, tl[:, 0] / width, tl[:, 1] / aperture)
    lid_bot = np.interp(us, bl[:, 0] / width, bl[:, 1] / aperture)
    # Band darkness PROFILE: mean (skin - gray) in bands above the upper
    # lid, with the mirrored bands below the lower lid as a no-makeup
    # control (under-eye carries no shadow product). Averaging over the
    # whole band makes the measure tolerant of the low source resolution
    # (IOD 49-92 px in the photographs) that defeated per-column walks.
    colsel = (UU >= 0.05) & (UU <= 0.95) & inside
    rel_a = VV - lid_top[None, :]
    rel_b = lid_bot[None, :] - VV
    prof_a, prof_b = {}, {}
    for lo, hi in BANDS:
        m = colsel & (rel_a >= lo) & (rel_a < hi)
        prof_a[f'{lo}-{hi}'] = (float(np.mean(skin - gray_g[m]))
                                if m.sum() >= 5 else None)
        m = colsel & (rel_b >= lo) & (rel_b < hi)
        prof_b[f'{lo}-{hi}'] = (float(np.mean(skin - gray_g[m]))
                                if m.sum() >= 5 else None)
    out['dark_profile_above'] = prof_a
    out['dark_profile_below'] = prof_b
    # Extent: highest band whose excess darkness over the control exceeds
    # 25 gray levels. Reported in the legacy field names.
    extent = 0.0
    for lo, hi in BANDS:
        a, b = prof_a[f'{lo}-{hi}'], prof_b[f'{lo}-{hi}']
        if a is not None and b is not None and (a - b) > 25.0:
            extent = hi
    out['dark_band_median_apertures'] = float(extent)
    out['dark_band_max_apertures'] = float(extent)
    # wing: contiguous in-mask dark columns past the outer corner, near
    # the lid line; stops at the silhouette or the first light column.
    wing = 0.0
    for j, u in enumerate(us):
        if u <= 1.0:
            continue
        near = np.abs(vs - lid_top[-1]) < 0.55
        ins = inside[near, j]
        if ins.mean() < 0.3:
            break
        if dark[near, j][ins].mean() > 0.35:
            wing = u - 1.0
        elif u > 1.05:
            break
    out['wing_extent_eye_widths'] = float(wing)
    out['apparent_h_iod'] = (aperture + out['dark_band_median_apertures']
                             * aperture) / iod
    # ---- brow -------------------------------------------------------------
    brow = L[BROWS[side]]
    brow_c = brow.mean(axis=0)
    lid_c = L[spec['top']].mean(axis=0)
    out['brow_lid_gap_iod'] = float(np.linalg.norm(brow_c - lid_c) / iod)
    vals = []
    for p in brow:
        rr = max(2, int(0.022 * iod))
        x, y = int(p[0]), int(p[1])
        vals.append(gray[max(0, y - rr):y + rr, max(0, x - rr):x + rr].mean())
    out['brow_darkness_vs_skin'] = float(skin - np.mean(vals))
    out['skin_ref_gray'] = skin
    return out


def lip_metrics(L, iod):
    d = lambda a, b: float(np.linalg.norm(L[a] - L[b]))
    upper = d(LIP_TOP_OUT, LIP_TOP_IN)
    lower = d(LIP_BOT_IN, LIP_BOT_OUT)
    opening = d(LIP_TOP_IN, LIP_BOT_IN)
    width = d(MOUTH_L, MOUTH_R)
    return {
        'mouth_width_iod': width / iod,
        'upper_vermilion_iod': upper / iod,
        'lower_vermilion_iod': lower / iod,
        'total_vermilion_iod': (upper + lower) / iod,
        'vermilion_over_width': (upper + lower) / width,
        'upper_over_lower': upper / lower if lower else None,
        'mouth_opening_iod': opening / iod,
        'lip_closed': opening < 0.30 * (upper + lower),
    }


def measure(landmarker, path):
    L, img = track(landmarker, path)
    if L is None:
        return {'path': path, 'tracked': False}
    iod = float(np.linalg.norm(L[468] - L[473]))
    row = {'path': path, 'tracked': True, 'iod_px': iod,
           'eyes': {}, 'lips': lip_metrics(L, iod)}
    for side in ('R', 'L'):
        row['eyes'][side] = eye_metrics(L, img, side, iod)
    return row


AGG_KEYS = ['aperture_h_iod', 'aperture_central_iod', 'aperture_max_iod',
            'aperture_w_iod', 'visible_iris_fraction',
            'dark_band_median_apertures', 'dark_band_max_apertures',
            'wing_extent_eye_widths', 'apparent_h_iod', 'brow_lid_gap_iod',
            'brow_darkness_vs_skin']


def aggregate(rows):
    ok = [r for r in rows if r.get('tracked')]
    agg = {}
    for side in ('R', 'L'):
        agg[side] = {}
        for k in AGG_KEYS:
            vals = [r['eyes'][side][k] for r in ok
                    if r['eyes'][side][k] is not None]
            if vals:
                agg[side][k] = {'median': float(np.median(vals)),
                                'mean': float(np.mean(vals)),
                                'min': float(np.min(vals)),
                                'max': float(np.max(vals)), 'n': len(vals)}
    for side in ('R', 'L'):
        for prof_key in ('dark_profile_above', 'dark_profile_below'):
            prof = {}
            for lo, hi in BANDS:
                k = f'{lo}-{hi}'
                vals = [r['eyes'][side][prof_key][k] for r in ok
                        if r['eyes'][side].get(prof_key, {}).get(k)
                        is not None]
                if vals:
                    prof[k] = {'median': float(np.median(vals)),
                               'n': len(vals)}
            if prof:
                agg[side][prof_key] = prof
    lips = {}
    closed = [r for r in ok if r['lips']['lip_closed']]
    for k in ['mouth_width_iod', 'upper_vermilion_iod', 'lower_vermilion_iod',
              'total_vermilion_iod', 'vermilion_over_width', 'upper_over_lower']:
        vals = [r['lips'][k] for r in closed if r['lips'][k] is not None]
        if vals:
            lips[k] = {'median': float(np.median(vals)),
                       'mean': float(np.mean(vals)),
                       'min': float(np.min(vals)), 'max': float(np.max(vals)),
                       'n': len(vals)}
    agg['lips'] = lips
    agg['n_tracked'] = len(ok)
    agg['n_lip_closed'] = len(closed)
    return agg


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--model', required=True)
    ap.add_argument('--spec', required=True,
                    help='JSON: [{path, class}, ...]')
    ap.add_argument('--out', required=True)
    ap.add_argument('--debug-dir', default=None)
    args = ap.parse_args()

    landmarker = make_landmarker(args.model)
    spec = json.load(open(args.spec))
    classes = {}
    for item in spec:
        row = measure(landmarker, item['path'])
        row['class'] = item['class']
        classes.setdefault(item['class'], []).append(row)
        print(f"{item['class']:16s} {os.path.basename(item['path']):28s} "
              f"tracked={row['tracked']}")
        if args.debug_dir and row['tracked']:
            L, img = track(landmarker, item['path'])
            im = Image.fromarray(img)
            dr = ImageDraw.Draw(im)
            for idx in ([0, 13, 14, 17, 61, 291] +
                        EYES['R']['top'] + EYES['R']['bottom'] +
                        EYES['L']['top'] + EYES['L']['bottom']):
                x, y = L[idx]
                dr.ellipse([x - 3, y - 3, x + 3, y + 3], outline=(255, 0, 0))
            os.makedirs(args.debug_dir, exist_ok=True)
            im.save(f"{args.debug_dir}/dbg_{os.path.basename(item['path'])}")
    out = {'per_image': classes,
           'aggregates': {c: aggregate(r) for c, r in classes.items()}}
    json.dump(out, open(args.out, 'w'), indent=1)
    print(f'wrote {args.out}')


if __name__ == '__main__':
    main()
