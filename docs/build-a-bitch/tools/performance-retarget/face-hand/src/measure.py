#!/usr/bin/env python3
"""measure.py — measure the SOURCE performance. This table is the target spec
for the solve and a deliverable in its own right.

Everything is expressed in IOD units (inter-ocular distance = distance between
the iris centres, |lm468 - lm473|) so it transfers across faces/cameras without
scale guessing — and matches the target rig's eyeball-centre distance.

Per frame:
  mouth_h      inner-lip opening height  |lm13 - lm14| / IOD
  mouth_w      mouth width               |lm61 - lm291| / IOD
  corner{L,R}  mouth-corner offset from neutral, in the HEAD frame (IOD)
  jaw_drop     chin (lm152) head-frame drop from neutral (IOD)
  palm_n       palm-plane normal in camera space, from hand lm 0/5/17:
               f = P9-P0 (finger dir), k = P5-P17 (knuckle axis, index-pinky),
               n = normalise(cross(f, k))  -> points OUT of the palm (right hand)
  palm_cam_deg angle between palm_n and the camera axis (0 = palm square to camera)
  tongue_ext   tongue extension below the lower lip, from HSV segmentation of
               the source frames (IOD); a measurement, not an envelope

Physical viewer space (right-handed): X right, Y UP, Z toward viewer.
Point from a landmark: (x*W, -y*H, -z*W). All cross products are taken in
this space (cross products in the y-down listing are mirrored - that was
the v2 pass-1 palm defect). The head frame is GEOMETRIC, built from the
landmarks themselves (no face-matrix convention): origin = nose (lm1),
X = toward her left (iris 468 -> 473), Y = up (chin -> eye line),
Z = X x Y (out of the face). Palm normal: n = cross(f, k) in physical
space = the palm-side normal for the right hand (verified against the
source stills: cup -> up, pull -> away from camera). palm_n is reported
in physical coords, matching the harness palmCam.

Usage: python3 measure.py <tracked_v2.json> <out_dir> [src_frames_dir]
"""
import json, os, sys
import numpy as np

BEATS = [(0.0, 2.3, 'cup'), (2.3, 4.8, 'away'), (4.8, 6.2, 'hook'),
         (6.2, 12.0, 'pull'), (12.0, 12.6, 'return'), (12.6, 99.0, 'cup2')]


def beat_of(t):
    for a, b, name in BEATS:
        if a <= t < b:
            return name
    return 'cup2'


def cam(p, W, H):
    """Landmark -> physical viewer space (x right, y up, z toward viewer)."""
    return np.array([p[0] * W, -p[1] * H, -p[2] * W], float)


def head_frame(lm, W, H):
    """Geometric head frame: returns (origin, X, Y, Z, iod_px)."""
    eR = cam(lm[468], W, H)          # her right iris
    eL = cam(lm[473], W, H)          # her left iris
    eye_mid = (eR + eL) / 2
    iod = float(np.linalg.norm(eL - eR))
    X = (eL - eR) / iod
    up_raw = eye_mid - cam(lm[152], W, H)
    Y = up_raw - X * np.dot(up_raw, X)
    Y = Y / np.linalg.norm(Y)
    Z = np.cross(X, Y)
    return cam(lm[1], W, H), X, Y, Z, iod


def pick_hand(f):
    pick, best = None, -1.0
    for h in f.get('hands', []):
        lm = h['lm']
        inframe = sum(1 for p in lm if -0.03 <= p[0] <= 1.03 and -0.03 <= p[1] <= 1.03)
        score = inframe + (2.0 if h['handedness'] == 'Right' else 0.0)
        if score > best:
            best, pick = score, h
    if pick is None or best < 8:
        return None
    return pick


def main():
    tracked_path, out_dir = sys.argv[1], sys.argv[2]
    frames_dir = sys.argv[3] if len(sys.argv) > 3 else None
    os.makedirs(out_dir, exist_ok=True)
    D = json.load(open(tracked_path))
    W, H, fps = D['width'], D['height'], D['fps']
    fr = D['frames']
    N = len(fr)

    rows = []
    # neutral reference: median head-frame geometry over the first 15 face frames
    neut = []
    for f in fr[:15]:
        if 'flm' not in f:
            continue
        lm = f['flm']
        o, X, Y, Z, iod = head_frame(lm, W, H)
        def hf(idx):
            d = cam(lm[idx], W, H) - o
            return np.array([d @ X, d @ Y, d @ Z]) / iod
        neut.append({'cR': hf(61), 'cL': hf(291), 'chin': hf(152)})  # lm61 = her RIGHT corner (canonical-face labelling, verified vs the pull still)
    med = {k: np.median([n[k] for n in neut], axis=0) for k in neut[0]}

    tongue = measure_tongue(frames_dir, fr, W, H) if frames_dir else [None] * N

    for i, f in enumerate(fr):
        t = i / fps
        r = {'i': i, 't': round(t, 3), 'beat': beat_of(t)}
        if 'flm' in f:
            lm = f['flm']
            o, X, Y, Z, iod = head_frame(lm, W, H)
            def hf(idx):
                d = cam(lm[idx], W, H) - o
                return np.array([d @ X, d @ Y, d @ Z]) / iod
            r['iod_px'] = round(iod, 1)
            r['mouth_h'] = round(float(np.linalg.norm(cam(lm[13], W, H) - cam(lm[14], W, H))) / iod, 4)
            r['mouth_w'] = round(float(np.linalg.norm(cam(lm[61], W, H) - cam(lm[291], W, H))) / iod, 4)
            r['cornerR_off'] = [round(float(x), 4) for x in (hf(61) - med['cR'])]
            r['cornerL_off'] = [round(float(x), 4) for x in (hf(291) - med['cL'])]
            r['jaw_drop'] = round(float(-(hf(152) - med['chin'])[1]), 4)  # Y is up; drop = -dy
        h = pick_hand(f)
        r['hand_ok'] = h is not None
        if h is not None:
            lm = h['lm']
            P = [cam(p, W, H) for p in lm]
            fdir = P[9] - P[0]
            kax = P[5] - P[17]
            n = np.cross(fdir, kax)          # physical space: palm-side normal (right hand)
            nn = np.linalg.norm(n)
            if nn > 1e-9:
                n = n / nn
                r['palm_n'] = [round(float(x), 4) for x in n]   # physical coords
                r['palm_cam_deg'] = round(float(np.degrees(np.arccos(np.clip(n[2], -1, 1)))), 1)
            r['wrist_img'] = [round(float(lm[0][0]), 4), round(float(lm[0][1]), 4)]
            r['tip_img'] = [round(float(lm[8][0]), 4), round(float(lm[8][1]), 4)]
        if tongue[i] is not None:
            r['tongue_ext'] = round(float(tongue[i]), 4)
        rows.append(r)

    json.dump({'fps': fps, 'count': N, 'frames': rows},
              open(os.path.join(out_dir, 'source_measurements.json'), 'w'))

    # per-beat summary table
    lines = ['# Source measurements — per-beat summary (IOD units)',
             '',
             '| beat | frames | mouth_h med | mouth_h max | mouth_w med | mouth_w max | '
             'cornerR off max | jaw_drop max | palm_cam_deg med | tongue_ext max |',
             '|---|---|---|---|---|---|---|---|---|---|']
    for a, b, name in BEATS:
        sel = [r for r in rows if r['beat'] == name and 'mouth_h' in r]
        if not sel:
            continue
        def col(k, fn):
            v = [r[k] for r in sel if k in r]
            return fn(v) if v else float('nan')
        cR = [float(np.linalg.norm(r['cornerR_off'])) for r in sel if 'cornerR_off' in r]
        lines.append(
            f"| {name} | {len(sel)} | {col('mouth_h', np.median):.3f} | {col('mouth_h', np.max):.3f} | "
            f"{col('mouth_w', np.median):.3f} | {col('mouth_w', np.max):.3f} | "
            f"{(max(cR) if cR else float('nan')):.3f} | {col('jaw_drop', np.max):.3f} | "
            f"{col('palm_cam_deg', np.median):.1f} | {col('tongue_ext', np.max):.3f} |")
    open(os.path.join(out_dir, 'source_measurements.md'), 'w').write('\n'.join(lines) + '\n')
    print('\n'.join(lines))
    print('wrote', out_dir)


def measure_tongue(frames_dir, fr, W, H):
    """Tongue extension below the lower lip via HSV segmentation of the source
    frames. Returns per-frame extension in IOD, or all-None if the segmentation
    fails its sanity check (quiet frames 0-2s must read ~0)."""
    import cv2
    out = [None] * len(fr)
    files = sorted(os.listdir(frames_dir))
    files = [x for x in files if x.startswith('src_') and x.endswith('.png')]
    if len(files) < len(fr):
        print(f'tongue: only {len(files)} src frames for {len(fr)} tracked — skipping')
        return out
    vals = []
    for i, f in enumerate(fr):
        if 'flm' not in f:
            vals.append(0.0)
            continue
        img = cv2.imread(os.path.join(frames_dir, files[i]))
        if img is None:
            vals.append(0.0)
            continue
        lm = f['flm']
        iod = np.linalg.norm(cam(lm[468], W, H) - cam(lm[473], W, H))
        cL = np.array([lm[61][0] * W, lm[61][1] * H])
        cR = np.array([lm[291][0] * W, lm[291][1] * H])
        low = np.array([lm[14][0] * W, lm[14][1] * H])
        chin = np.array([lm[152][0] * W, lm[152][1] * H])
        x0 = int(max(0, min(cL[0], cR[0]) - 0.10 * iod))
        x1 = int(min(W, max(cL[0], cR[0]) + 0.10 * iod))
        y0 = int(low[1] + 0.02 * iod)
        y1 = int(min(H, chin[1] + 0.05 * iod))
        if y1 <= y0 or x1 <= x0:
            vals.append(0.0)
            continue
        roi = img[y0:y1, x0:x1]
        hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
        m1 = cv2.inRange(hsv, np.array([0, 90, 60]), np.array([10, 255, 225]))
        m2 = cv2.inRange(hsv, np.array([162, 90, 60]), np.array([179, 255, 225]))
        mask = cv2.morphologyEx(m1 | m2, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        # tongue = the connected component attached to the TOP of the ROI
        # (it hangs out of the mouth); stray skin/lip pixels elsewhere don't count
        ncomp, labels, stats, _ = cv2.connectedComponentsWithStats(mask, 8)
        ext = 0.0
        for c in range(1, ncomp):
            x, y, w, h, area = stats[c]
            if y <= 2 and area >= 40:
                ext = max(ext, float(h) / iod)
        vals.append(ext)
    quiet = np.mean([v for i, v in enumerate(vals) if i < 60]) if len(vals) >= 60 else 9e9
    hold = np.max(vals[int(7 * 30):int(12 * 30)]) if len(vals) > 360 else 0.0
    print(f'tongue seg check: quiet(0-2s) mean={quiet:.3f} IOD, hold(7-12s) max={hold:.3f} IOD')
    if quiet > 0.05 or hold < 0.10:
        print('tongue seg FAILED sanity — returning None (solve must name tongue as unmeasured)')
        return out
    return vals


if __name__ == '__main__':
    main()
