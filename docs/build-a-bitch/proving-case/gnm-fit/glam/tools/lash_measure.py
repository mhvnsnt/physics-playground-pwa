"""LASH MEASURE — lash-specific geometry off Angel Fernandez held media.

Pass 1 (glam_measure.py) measured the whole dark band (liner + lashes +
shadow) as one extent. The owner verdict on PR #145 splits the lash strip
out on its own: how LONG are her glam strands, how THICK/DENSE is the
strip, how far does the WING run, how much CURL. This instrument walks
columns along the upper lid line and reports, per eye per frame:

  * strand reach: contiguous dark from the lid line upward, in units of
    (a) central aperture height and (b) iris diameter. Two tops are kept:
    BODY top = highest level whose 0.1-aperture bin is >=50% dark
    (the dense faux-lash band), TIP top = highest contiguous dark at all
    (sparse tips / shadow gradient included).
  * band thickness: dark fraction inside the first 0.40 apertures above
    the lid (the strip body), and the body-top height itself.
  * wing: contiguous dark along the EXTENDED lid line past the outer
    corner, in eye widths (line-relative walk; pass 1's column walk
    saturated at its 0.75 grid cap, this one walks to 2.2).
  * curl: PCA of the dark-pixel cloud in a column window — strand streak
    length along the major axis, lean angle from the lid normal, and
    vertical rise / streak length (1.0 = straight up off the lid).
  * lower lashes: same reach walk below the lower lid (control scale).

Dark = gray < skin_ref - 38, same threshold as glam_measure.py, with the
same skin reference (max of plausible cheek/forehead medians) and the
same face-oval mask. Sampling is bilinear; walks are sub-pixel.
Everything is normalised by THIS frame's iris diameter and aperture, so
the numbers transfer straight onto the fitted model's own proportions.

Usage mirrors glam_measure.py:
  python3 lash_measure.py --model=face_landmarker.task \
      --spec=examples.json --out=lash_metrics.json
"""

import argparse
import json
import os

import numpy as np
from PIL import Image

import glam_measure as gm


def bilinear(gray, xs, ys):
    h, w = gray.shape
    x0 = np.clip(np.floor(xs).astype(int), 0, w - 2)
    y0 = np.clip(np.floor(ys).astype(int), 0, h - 2)
    fx = np.clip(xs - x0, 0, 1)
    fy = np.clip(ys - y0, 0, 1)
    return (gray[y0, x0] * (1 - fx) * (1 - fy) + gray[y0, x0 + 1] * fx * (1 - fy)
            + gray[y0 + 1, x0] * (1 - fx) * fy + gray[y0 + 1, x0 + 1] * fx * fy)


def skin_reference(L, gray, iod):
    meds = []
    for li in (gm.CHEEK['R'], gm.CHEEK['L'], 10, 151):
        r = max(4, int(0.07 * iod))
        cx, cy = int(L[li][0]), int(L[li][1])
        patch = gray[max(0, cy - r):cy + r, max(0, cx - r):cx + r]
        if patch.size:
            meds.append(float(np.median(patch)))
    plaus = [m for m in meds if m < 248.0]
    return max(plaus) if plaus else 200.0


def column_walk(P_of_uv, dark_of_uv, vs):
    """Contiguous-dark reach along one column. vs ascending from 0.
    Returns (body_top, tip_top) in v units."""
    dark = np.array([dark_of_uv(v) for v in vs])
    tip = 0.0
    gap = 0
    for v, d in zip(vs, dark):
        if d:
            tip = v
            gap = 0
        else:
            gap += 1
            if gap > 2:      # >0.04 apertures of light = strand ended
                break
    # body top: bin dark fractions in 0.1-aperture bins
    body = 0.0
    nb = int(np.floor(tip / 0.1)) if tip > 0 else 0
    for b in range(nb + 1):
        m = (vs >= b * 0.1) & (vs < (b + 1) * 0.1)
        if m.sum() and dark[m].mean() >= 0.5:
            body = (b + 1) * 0.1
        else:
            break
    return body, tip


def eye_lashes(L, img, side, iod):
    from matplotlib.path import Path as MplPath
    spec = gm.EYES[side]
    ref = gm.eye_metrics(L, img, side, iod)
    origin, ex, ey, width = gm.eye_frame(L, spec)
    gray = np.asarray(Image.fromarray(img).convert('L'), dtype=np.float64)
    skin = skin_reference(L, gray, iod)
    oval = MplPath(L[gm.OVAL])
    top = gm.resample(np.vstack([L[spec['inner']], L[spec['top']], L[spec['outer']]]))
    bot = gm.resample(np.vstack([L[spec['inner']], L[spec['bottom']], L[spec['outer']]]))
    tl = gm.to_local(top, origin, ex, ey)
    bl = gm.to_local(bot, origin, ex, ey)
    aperture_px = float(np.mean(tl[:, 1] - bl[:, 1]))
    iris_px = ref['iris_diameter_iod'] * iod
    ap_iris = aperture_px / iris_px          # aperture in iris diameters
    lid_v = tl[:, 1] / aperture_px           # lid line, aperture units
    lid_u = tl[:, 0] / width

    def sample(u, v_ap):
        P = origin + (u * width) * ex + (v_ap * aperture_px) * ey
        if not oval.contains_point(P):
            return None
        return bilinear(gray, np.array([P[0]]), np.array([P[1]]))[0]

    def dark_at(u, v_ap):
        g = sample(u, v_ap + lid_v_at(u))
        return g is not None and g < skin - 38.0

    def lid_v_at(u):
        return float(np.interp(u, lid_u, lid_v))

    vs = np.arange(0.0, 2.21, 0.02)
    cols = {}
    for u in np.arange(0.08, 0.93, 0.04):
        u = round(float(u), 3)
        body, tip = column_walk(None, lambda v, u=u: dark_at(u, v), vs)
        # band density: dark fraction in first 0.40 apertures
        band_vs = np.arange(0.0, 0.401, 0.02)
        band_dark = np.mean([dark_at(u, v) for v in band_vs])
        # curl: PCA of dark cloud in a +-0.045 eye-width window, 0..tip
        win_vs = np.arange(0.0, tip + 1e-9, 0.03) if tip > 0.1 else np.array([])
        pts = []
        for du in (-0.045, -0.0225, 0.0, 0.0225, 0.045):
            for v in win_vs:
                if dark_at(u + du, v):
                    pts.append((du * width / aperture_px, v))  # aperture units
        lean, streak = None, None
        if len(pts) >= 6:
            P = np.array(pts)
            Pc = P - P.mean(0)
            cov = Pc.T @ Pc
            evals, evecs = np.linalg.eigh(cov)
            axis = evecs[:, -1]
            proj = Pc @ axis
            streak = float(proj.max() - proj.min())
            lean = float(np.degrees(np.arctan2(abs(axis[0]), abs(axis[1]))))
        cols[u] = {'body_ap': body, 'tip_ap': tip, 'band_dark': float(band_dark),
                   'lean_deg': lean, 'streak_ap': streak}

    def med(key, lo=0.15, hi=0.85):
        vals = [c[key] for u, c in cols.items() if lo <= u <= hi and c[key] is not None]
        return float(np.median(vals)) if vals else None

    def med_third(key, lo, hi):
        vals = [c[key] for u, c in cols.items() if lo <= u < hi and c[key] is not None]
        return float(np.median(vals)) if vals else None

    # wing: walk the extended lid line past the outer corner
    slope = (lid_v[-1] - lid_v[int(0.85 * (len(lid_v) - 1))]) / 0.15  # ap per eye-width
    wing = 0.0
    miss = 0
    for u in np.arange(1.02, 2.21, 0.025):
        v_line = lid_v[-1] + (u - 1.0) * slope
        hit = False
        for dv in np.arange(-0.18, 0.19, 0.06):
            P = origin + (u * width) * ex + ((v_line + dv) * aperture_px) * ey
            if not oval.contains_point(P):
                continue
            g = bilinear(gray, np.array([P[0]]), np.array([P[1]]))[0]
            if g < skin - 38.0:
                hit = True
                break
        if hit:
            wing = float(u - 1.0)
            miss = 0
        else:
            miss += 1
            if miss >= 2:
                break

    # lower lashes: reach below the lower lid line (control scale)
    bot_v = bl[:, 1] / aperture_px
    bot_u = bl[:, 0] / width
    low_tips = []
    for u in np.arange(0.15, 0.86, 0.05):
        base = float(np.interp(u, bot_u, bot_v))
        cnt = 0.0
        gap = 0
        for v in np.arange(0.02, 0.81, 0.02):
            P = origin + (u * width) * ex + ((base - v) * aperture_px) * ey
            g = None
            if oval.contains_point(P):
                g = bilinear(gray, np.array([P[0]]), np.array([P[1]]))[0]
            if g is not None and g < skin - 38.0:
                cnt = float(v)
                gap = 0
            else:
                gap += 1
                if gap > 2:
                    break
        low_tips.append(cnt)

    body_ap, tip_ap = med('body_ap'), med('tip_ap')
    streak_ap = med('streak_ap')
    return {
        'aperture_over_iris': ap_iris,
        'strand_body_apertures': body_ap,
        'strand_body_iris': body_ap * ap_iris if body_ap is not None else None,
        'strand_tip_apertures': tip_ap,
        'strand_tip_iris': tip_ap * ap_iris if tip_ap is not None else None,
        'strand_tip_eye_widths': tip_ap * aperture_px / width if tip_ap is not None else None,
        'band_dark_frac_0_0.4ap': med('band_dark'),
        'wing_extent_eye_widths': wing,
        'lean_deg_mid': med('lean_deg'),
        'streak_len_apertures': streak_ap,
        'streak_len_iris': streak_ap * ap_iris if streak_ap is not None else None,
        'curl_rise_over_streak': (tip_ap / streak_ap) if (tip_ap and streak_ap) else None,
        'tip_by_third': {'inner': med_third('tip_ap', 0.08, 0.36),
                         'mid': med_third('tip_ap', 0.36, 0.64),
                         'outer': med_third('tip_ap', 0.64, 0.93)},
        'lower_tip_apertures': float(np.median(low_tips)) if low_tips else None,
        'lower_tip_iris': float(np.median(low_tips)) * ap_iris if low_tips else None,
    }


AGG = ['aperture_over_iris', 'strand_body_apertures', 'strand_body_iris',
       'strand_tip_apertures', 'strand_tip_iris', 'strand_tip_eye_widths',
       'band_dark_frac_0_0.4ap', 'wing_extent_eye_widths', 'lean_deg_mid',
       'streak_len_apertures', 'streak_len_iris', 'curl_rise_over_streak',
       'lower_tip_apertures', 'lower_tip_iris']


def aggregate(rows):
    ok = [r for r in rows if r.get('tracked')]
    agg = {'n_tracked': len(ok)}
    for side in ('R', 'L'):
        agg[side] = {}
        for k in AGG:
            vals = [r['eyes'][side][k] for r in ok
                    if r['eyes'][side].get(k) is not None]
            if vals:
                agg[side][k] = {'median': float(np.median(vals)),
                                'mean': float(np.mean(vals)),
                                'min': float(np.min(vals)),
                                'max': float(np.max(vals)), 'n': len(vals)}
        for t in ('inner', 'mid', 'outer'):
            vals = [r['eyes'][side]['tip_by_third'][t] for r in ok
                    if r['eyes'][side]['tip_by_third'].get(t) is not None]
            if vals:
                agg[side][f'tip_{t}_apertures'] = {'median': float(np.median(vals)), 'n': len(vals)}
    return agg


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--model', required=True)
    ap.add_argument('--spec', required=True)
    ap.add_argument('--out', required=True)
    args = ap.parse_args()

    landmarker = gm.make_landmarker(args.model)
    spec = json.load(open(args.spec))
    classes = {}
    for item in spec:
        L, img = gm.track(landmarker, item['path'])
        if L is None:
            row = {'path': item['path'], 'tracked': False}
        else:
            iod = float(np.linalg.norm(L[468] - L[473]))
            row = {'path': item['path'], 'tracked': True, 'iod_px': iod,
                   'eyes': {s: eye_lashes(L, img, s, iod) for s in ('R', 'L')}}
        row['class'] = item['class']
        classes.setdefault(item['class'], []).append(row)
        print(f"{item['class']:16s} {os.path.basename(item['path']):28s} tracked={row['tracked']}")
    out = {'per_image': classes,
           'aggregates': {c: aggregate(r) for c, r in classes.items()}}
    json.dump(out, open(args.out, 'w'), indent=1)
    print(f'wrote {args.out}')


if __name__ == '__main__':
    main()
