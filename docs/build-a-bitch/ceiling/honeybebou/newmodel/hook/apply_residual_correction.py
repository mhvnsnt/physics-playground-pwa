#!/usr/bin/env python3
"""Iteration-2 plant correction (Lane 4, 2026-11-17).

Closed-loop refinement of clip-twohand.json from a PROFILE run's achieved
geometry. Iteration 1's correction chased v2's jaw-dropped corner (the
corner moved +43 mm up when jawOpen went 1.0 -> 0.0), leaving R 27.2 mm
and L 74.8 mm off at f0 (f0 smoke). This step measures the residual
fingertip->corner offset PER SIDE in the CURRENT run's geometry and adds
it to the wrists, so iteration 2 converges (the corner position is
wrist-independent — it is driven by jaw/stretch/corr, not by the wrist).

Inputs:
  clip-twohand.json (iteration 1, in this workdir)
  measures file from a profile pass with the iteration-1 clip
  (default: capture/measures-profile.json)
Method (per side, per frame):
  d = corner - fingertip, projected onto the per-frame geometric head
  axes (Xa = eyeL-eyeR, Ya = up from lip, Za = Xa x Ya), W5-cleaned
  (medfilt 7 + movavg 5), added to the wrist in IOD units (IOD 67.15 mm),
  ramped out f150-160 with the release (1.0 before f150, smoothstep down
  to 0 at f160, 0 after).
Safety: keeps a one-time backup clip-twohand-iter1.json (never overwritten
on re-runs). Prints residual stats before/after; the AFTER figure is a
PREDICTION (linear transfer) — the next profile run verifies it for real.
"""
import json, sys
import numpy as np

HERE = '/home/hatch/workspace/_honeybebou-newmodel-20261117/hook'
CLIP = f'{HERE}/clip-twohand.json'
BACKUP = f'{HERE}/clip-twohand-iter1.json'
IOD_MM = 67.15

meas_path = sys.argv[1] if len(sys.argv) > 1 else f'{HERE}/capture/measures-profile.json'

def medfilt(x, w=7):
    x = np.asarray(x, float); h = w // 2; out = np.zeros_like(x)
    for i in range(len(x)):
        out[i] = np.median(x[max(0, i - h):min(len(x), i + h + 1)])
    return out

def movavg(x, w=5):
    x = np.asarray(x, float); h = w // 2
    xp = np.pad(x, (h, h), mode='edge')
    return np.convolve(xp, np.ones(w) / w, mode='valid')

def smoothstep(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)

import os
if not os.path.exists(BACKUP):
    import shutil
    shutil.copy(CLIP, BACKUP)
    print('backup written:', BACKUP)

clip = json.load(open(CLIP))
m = json.load(open(meas_path))
assert len(clip['frames']) == 216

def residuals(tip_key, corner_key, arm_key):
    offs = []
    for i in range(216):
        f = m[str(i)]
        eyeL = np.array(f['eyeL']); eyeR = np.array(f['eyeR'])
        lip = np.array(f['lipLow'])
        Xa = eyeL - eyeR; Xa /= np.linalg.norm(Xa)
        up = (eyeL + eyeR) / 2 - lip
        Ya = up - Xa * np.dot(up, Xa); Ya /= np.linalg.norm(Ya)
        Za = np.cross(Xa, Ya)
        d = (np.array(f[corner_key]) - np.array(f[tip_key])) * 1000.0
        offs.append([np.dot(d, Xa), np.dot(d, Ya), np.dot(d, Za)])
    offs = np.array(offs)
    sm = np.column_stack([movavg(medfilt(offs[:, k], 7), 5) for k in range(3)])
    # Edge frames use the RAW residual, not the smoothed one: the
    # medfilt/movavg edge padding under-corrects f0 (iteration 2 left f0
    # 19 mm off) and the beat-end frames. The measures are deterministic
    # sim outputs, not noisy sensors — the raw per-frame residual is the
    # truth there, and the wrist->tip transfer is 1:1.
    sm[:3] = offs[:3]
    # FREEZE (iteration 3, CONDITIONAL): residuals at f150-155 are
    # release-contaminated ONLY if the clip's wrist is already dropping
    # there (the v2 clip's release baked at f150 — the first iteration-3
    # build chased it and put the f155 wrist at forehead height). If
    # the clip's wrist is still at the face at f155 (release shifted to
    # f156, as in the current clip), the f150-155 residuals are REAL
    # corner motion — the jaw opening at f155 moves the corner, and the
    # fingertip must follow it (profile8: freezing left f155 63 mm off).
    # Data-driven: freeze only if the clip's wrist dropped > 1.0 IOD
    # between f149 and f155.
    drop = clip['frames'][155][arm_key]['wrist'][1] - clip['frames'][149][arm_key]['wrist'][1]
    if drop < -1.0:
        sm[150:156] = sm[149]
        print('%s: wrist drops %.2f IOD by f155 — freezing correction at f149' % (side, drop))
    else:
        print('%s: wrist holds (%.2f IOD by f155) — using raw f150-155 residuals' % (side, drop))
    return offs, sm

for side, tip_key, corner_key, arm_key in (
        ('R', 'idxTip', 'cR', 'arm'),
        ('L', 'idxTipL', 'cL', 'armL')):
    raw, sm = residuals(tip_key, corner_key, arm_key)
    print('%s residual |d| median f0-155: raw %.1f mm, smoothed %.1f mm; '
          'f0 %s f72 %s f142 %s' % (
              side, np.median(np.linalg.norm(raw[:156], axis=1)),
              np.median(np.linalg.norm(sm[:156], axis=1)),
              np.round(sm[0], 1), np.round(sm[72], 1), np.round(sm[142], 1)))
    for i in range(216):
        if i >= 166:
            continue
        ramp = 1.0 if i < 156 else 1.0 - smoothstep((i - 156) / 10.0)
        c = sm[i] * ramp / IOD_MM
        w = clip['frames'][i][arm_key]['wrist']
        clip['frames'][i][arm_key]['wrist'] = [w[k] + float(c[k]) for k in range(3)]

json.dump(clip, open(CLIP, 'w'))
print('wrote', CLIP, '(iteration-3 wrists)')
