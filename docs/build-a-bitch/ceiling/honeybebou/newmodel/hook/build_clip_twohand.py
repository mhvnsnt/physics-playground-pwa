#!/usr/bin/env python3
"""Build clip-twohand.json (Lane 4, Honeybebou new-model program, 2026-11-17).

Two-hand hook harness clip for the Adri proof model (owner FINAL SPLIT
2026-11-17 ~19:24/19:25 EST: mechanics are PROVEN ON ADRI; the new G8F
model carries the same stack + aesthetics).

Inputs (landed, do not re-derive):
  V2CLIP  = ~/workspace/_honeybebou-face-20261117/render/hook-www/clip.json
            (v2, PR #254: drive.json v2 channels + W6 hook_hands arm/corr
            time-warped; SINGLE right arm only)
  DRIVE   = ~/workspace/_honeybebou-face-20261117/drive.json (v2)
  MEAS2   = ~/workspace/_honeybebou-face-20261117/render/measures-face-v2.json
            (v2 achieved geometry: idxTip + cR/cL + eyeL/eyeR/lipLow per frame)

What changes vs the v2 clip (each step measured, stated plainly):
  1. jawOpen := jawOpen_mp (true MediaPipe jaw) at gain 1.0, THEN
     calibrated: JAW_GAIN = 0.35 (iteration 4, 2026-11-17). The v2
     composite jawOpen (mean 0.66, 1.0 @f0) is a GAPE proxy, not jaw:
     jawOpen_mp mean 0.033, max 0.6019 @f156, f180-215 mean 0.0056.
     The gape now comes from the STRETCH channels (mouthStretch L 0.888 /
     R 0.853, full gain) pulled by the fingers, not from the jaw.
     WHY THE GAIN: Adri's jaw at 0.602 opens a 55 mm gap (profile9)
     while the source's jaw peak gives ~37 mm (gap/W 0.37) — the same
     MediaPipe number maps to a different absolute gap on different
     faces, because on the source the mouth is ALREADY stretched open
     by the fingers, so the jaw dropping adds almost no gap. The
     calibration target is the ACHIEVED shape (gap/W ~0.37-0.40 at
     f156), not the raw number. The chin still drops visibly at the
     release beat (jaw 0.21); the trade-off (smaller chin drop than the
     source's) is named in HOOK-REPORT.md.
  9. STRETCH STABILIZATION (iteration 3, 2026-11-17): the measured
     mouthStretch curves collapse mid-beat (L 0.756 @f72 -> 0.160 @f108
     -> 0.489 @f142 -> 0.047 @f155) while the fingers are hooked IN the
     corners pulling outward — physically the mouth cannot narrow then.
     It is tracking noise: the fingers occlude the corners. The STUDY's
     landmark width (mouthW/faceH 0.55 @f72, 0.54 @f142) is FLAT through
     the beat, and profile5 showed our mouth narrowing 105.3 -> 82.3 mm
     (-22%) while the source stays wide. Fix: each side is held at its
     CAUSAL RUNNING MAX through the hook beat (f0-155) — the mouth
     reaches the beat's widest stretch and stays there while the fingers
     are hooked — then blends back to the measured curve over f156-165
     as the fingers leave. The SAME stabilization applies to the
     mouthSmile channels (same occlusion noise: 0.956 @f72 -> 0.030
     @f108 -> 0.544 @f142; smile also pulls the corners out — profile6
     still dipped 103.9 -> 89.9 mm at f142 on the smile alone). The
     wrist plant correction is re-derived AFTER this (profile7 ->
     apply_residual_correction.py) because the corners move with the
     stretch/smile.
  10. LIP-COUPLING FADE WITH THE JAW (iteration 3, rescaled iteration
     4): the lip coupling (step 7) double-counts parting on top of the
     jaw peak — at f155-156 the jaw is already open (jawOpen_mp
     0.586-0.602) AND the coupling adds 0.85*gape of lip parting, giving
     gap/W 0.76 (profile5) vs the source's 0.37. The lips part because
     EITHER the jaw drops OR the fingers pull; when the jaw is doing the
     work the coupling fades: factor = 1 - JAW_GAIN * jawOpen_mp /
     jawPeak (scaled by JAW_GAIN, because the fade must track the jaw's
     ACTUAL gap contribution — with the jaw calibrated to 0.35, the
     fingers are still doing most of the parting at f156, so the
     coupling only fades 35% there).
  2. HOOK-PLANT CORRECTION (closed-loop, from v2 achieved geometry):
     v2's right fingertip sat a median 34.6 mm from the R corner
     (head-axes offset, f0-155: Xa -11.0 / Ya -17.4 / Za +22.1 mm —
     fingertip above, behind, and midline-side of the corner, pressing
     on the cheek beside it, as the v2 report found). Per-frame offset
     d = cR - idxTip is projected onto the per-frame geometric head axes
     (Xa = eyeL-eyeR, Ya = up from lip, Za = Xa x Ya), W5-cleaned
     (medfilt 7 + movavg 5), and added to the wrist (IOD = 67.15 mm)
     so the fingertip lands ON the corner. Ramps out f150-160 with the
     release. Target residual: fingertip-corner ~0 mm in the new run's
     measures (verified, not assumed).
  3. LEFT ARM = mirror of the corrected right arm across the head
     midline: wrist[0] -> -wrist[0] (head-frame lateral), palm COPIED
     straight (the harness mirrors the hand ROTATION by conjugation
     across the head sagittal plane — a reflected palm basis has det -1
     and cannot be a quaternion; the 180-deg-about-cam-Y palm mirror
     in script v1 was proved wrong by the f0 smoke, L tip 74.8 mm off),
     curls copied. Palms are out of frame in the source and hands were
     tracked only 9/216f, so the left hand is a MIRROR of the measured
     right-hand hook — stated plainly, not re-tracked.
     Left corr = mirror of right corr (world-x negated) for
     lipCorner / nasolabialMouthCorner / cheekLower / cheekUpper /
     nasolabialLower (the last has no L entry in v2 — added).
  4. RELEASE: BOTH wrists drop -5.0 IOD + finger fold to a relaxed
     fist — SHIFTED to f156-166 (iteration 3): the v2 clip's release
     starts at f150, but the source's fingers stay in the corners until
     f156 (profile3: tips 20-41 mm off at f151-155, leaving 5 frames
     early). The baked f150-160 release is undone and re-applied at
     f156-166; curls frozen at the f149 hook curls through f155.
  5. FINAL SMILE f180-215: mouthClose ramps 0 -> 0.65 over f165-175
     (lips together, no teeth), mouthSmile L/R floored at 0.30 from
     f170 (measured smile collapses to ~0.005 @f202 — tracking noise,
     not a real frown). jawOpen stays ~0.006 (measured mp). Stretch
     kept as measured (~0.01-0.13). (Iteration 4: close 1.0 + smile
     0.45 PURSED the lips into a small "o" at f202 — own-eyes; 0.65 /
     0.30 retunes toward a line-smile.) (Iteration 5: the pucker
     survived the retune — the driver is mouthPucker 0.477 measured in
     drive.json at f202, NOT mouthClose/smile. The pucker is ~0.009
     through the hook beat and rises only after the release (mean 0.340
     f180-215, max 0.658 @f198) while the smile collapses to 0.004 —
     the tracker reads the CLOSED-LIP SMILE as a pucker (lips pressed
     together + smile lost). The STUDY is explicit the source's final
     pose is a closed-lip smile, so mouthPucker and mouthFunnel are
     zeroed f180-215 and the line-smile comes from mouthClose + the
     smile floor. f156-179 keeps the measured pucker — the release
     transition reads fine at f170.) (Iteration 6: the close ramp was
     f180-190 — the side-by-side showed Adri's mouth still open with
     teeth at f162-179 while the source is already closed-smiling (a
     ~15-frame lag in the release-to-smile transition). The source's
     mouth closes AS the hands leave, so the ramp moves to f165-175
     and the smile floor to f170.)
  6. Tongue: UNCHANGED from v2 (kinematic v3 drivers; Lane 3 owns
     tongue biology). Adri's tongue stays PINK — no color/material
     edit anywhere in this lane.
  7. LIP PARTING FROM THE FINGER PULL (iteration-2 fix): the jaw stays
     at jawOpen_mp, but the lips part because the fingers stretch the
     mouth open — mouthLowerDown = max(measured, 0.85*gape),
     mouthUpperUp = max(measured, 0.70*gape), where gape is the measured
     composite gape (drive.json jawOpen). Jaw-low alone gave lipGap/W
     0.19 (too flat); v2's jaw-drop oval was 0.59-0.81; source is 0.33.
  8. Iteration-2 plant correction is a SEPARATE step
     (apply_residual_correction.py): after a profile run with this
     clip, the per-side fingertip->corner residuals are measured and
     added to the wrists. This script is iteration 1 only.

Output: clip-twohand.json — 216 frames, each {i, t, ch, head, hand_ok,
hand_interp, arm, armL, corr}. The harness (index-twohand.html) poses
armL with the mirrored pole/curls and pokes the LEFT cheek lattice
(fsmp_cheek_L_r0_c2) with the mirrored direction.
"""
import json, math
import numpy as np

PARENT = '/home/hatch/workspace/_honeybebou-face-20261117'
V2CLIP = f'{PARENT}/render/hook-www/clip.json'
DRIVE = f'{PARENT}/drive.json'
MEAS2 = f'{PARENT}/render/measures-face-v2.json'
OUT = '/home/hatch/workspace/_honeybebou-newmodel-20261117/hook/clip-twohand.json'

v2 = json.load(open(V2CLIP))
drive = json.load(open(DRIVE))
m2 = json.load(open(MEAS2))
assert len(v2['frames']) == 216 and len(drive['frames']) == 216

IOD_MM = 67.15  # median |eyeL-eyeR| from v2 measures (67.14..67.16 mm)
JAW_GAIN = 0.35  # iteration 4: Adri's jaw at 0.602 opens a 55 mm gap vs
# the source's ~37 mm — the calibration target is the achieved shape
# (gap/W ~0.37-0.40 at f156), not the raw MediaPipe number. See
# docstring step 1. At f0-142 the jaw is ~0, so the gain changes
# nothing there; only the f150-160 peak is affected.

def medfilt(x, w=7):
    x = np.asarray(x, float); h = w // 2; out = np.zeros_like(x)
    for i in range(len(x)):
        out[i] = np.median(x[max(0, i - h):min(len(x), i + h + 1)])
    return out

def movavg(x, w=5):
    x = np.asarray(x, float); h = w // 2
    xp = np.pad(x, (h, h), mode='edge')
    return np.convolve(xp, np.ones(w) / w, mode='valid')

# --- hook-plant correction from v2 achieved geometry (mm, head axes) ---
offs = []
for i in range(216):
    f = m2[str(i)]
    eyeL = np.array(f['eyeL']); eyeR = np.array(f['eyeR'])
    lip = np.array(f['lipLow'])
    Xa = eyeL - eyeR; Xa /= np.linalg.norm(Xa)
    up = (eyeL + eyeR) / 2 - lip
    Ya = up - Xa * np.dot(up, Xa); Ya /= np.linalg.norm(Ya)
    Za = np.cross(Xa, Ya)
    d = (np.array(f['cR']) - np.array(f['idxTip'])) * 1000.0
    offs.append([np.dot(d, Xa), np.dot(d, Ya), np.dot(d, Za)])
offs = np.array(offs)
sm = np.column_stack([movavg(medfilt(offs[:, k], 7), 5) for k in range(3)])
print('plant correction: |d| median f0-155 %.1f mm; f0 %s f72 %s f142 %s' % (
    np.median(np.linalg.norm(sm[:156], axis=1)),
    np.round(sm[0], 1), np.round(sm[72], 1), np.round(sm[142], 1)))

def smoothstep(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)

def mirror_palm(palm):
    # L palm = STRAIGHT COPY of the R palm (iteration-2 fix, 2026-11-17).
    # The first version rotated each palm axis 180 deg about cam-Y; the
    # f0 smoke proved that wrong (L fingertip 74.8 mm from the corner,
    # pointing at the camera). A reflected palm basis has det -1 and
    # cannot be a quaternion — the harness now mirrors the hand ROTATION
    # by conjugation across the head sagittal plane (R' = M.R.M), which
    # takes the UNMIRRORED palm orientation as its input.
    return {ax: list(v) for ax, v in palm.items()}

CORR_PAIRS = [('lipCorner', 'lipCornerL'), ('nasolabialMouthCorner', 'nasolabialMouthCornerL'),
              ('cheekLower', 'cheekLowerL'), ('cheekUpper', 'cheekUpperL'),
              ('nasolabialLower', 'nasolabialLowerL')]
CORR_R = {'lipCorner': 'lipCornerR', 'nasolabialMouthCorner': 'nasolabialMouthCornerR',
          'cheekLower': 'cheekLowerR', 'cheekUpper': 'cheekUpperR',
          'nasolabialLower': 'nasolabialLowerR'}

frames = []
# --- stretch + smile stabilization (iteration 3): causal running max, beat only
_strL = np.array([v2['frames'][i]['ch']['mouthStretchLeft'] for i in range(216)])
_strR = np.array([v2['frames'][i]['ch']['mouthStretchRight'] for i in range(216)])
_smiL = np.array([v2['frames'][i]['ch']['mouthSmileLeft'] for i in range(216)])
_smiR = np.array([v2['frames'][i]['ch']['mouthSmileRight'] for i in range(216)])
_heldL = np.maximum.accumulate(_strL[:156])
_heldR = np.maximum.accumulate(_strR[:156])
_heldSL = np.maximum.accumulate(_smiL[:156])
_heldSR = np.maximum.accumulate(_smiR[:156])
_jawPeak = max(float(f['ch']['jawOpen_mp']) for f in drive['frames'])
print('stretch stabilization: measured f72 L %.3f R %.3f, f108 L %.3f R %.3f, f142 L %.3f R %.3f, f155 L %.3f R %.3f' % (
    _strL[72], _strR[72], _strL[108], _strR[108], _strL[142], _strR[142], _strL[155], _strR[155]))
print('stretch held: f72 L %.3f R %.3f, f108 L %.3f R %.3f, f142 L %.3f R %.3f, f155 L %.3f R %.3f' % (
    _heldL[72], _heldR[72], _heldL[108], _heldR[108], _heldL[142], _heldR[142], _heldL[155], _heldR[155]))
print('smile held: f72 L %.3f R %.3f, f108 L %.3f R %.3f, f142 L %.3f R %.3f; jawPeak %.3f' % (
    _heldSL[72], _heldSR[72], _heldSL[108], _heldSR[108], _heldSL[142], _heldSR[142], _jawPeak))
for f in drive['frames']:
    i = f['i']
    vf = v2['frames'][i]
    ch = dict(vf['ch'])
    # 9. STRETCH + SMILE STABILIZATION (see docstring step 9): hold the
    # causal running max through the hook beat; blend back to measured
    # over the release f156-165; measured after that.
    if i < 156:
        ch['mouthStretchLeft'] = float(_heldL[i])
        ch['mouthStretchRight'] = float(_heldR[i])
        ch['mouthSmileLeft'] = float(_heldSL[i])
        ch['mouthSmileRight'] = float(_heldSR[i])
    elif i < 166:
        s = smoothstep((i - 156) / 10.0)
        ch['mouthStretchLeft'] = float(_heldL[155] * (1 - s) + _strL[i] * s)
        ch['mouthStretchRight'] = float(_heldR[155] * (1 - s) + _strR[i] * s)
        ch['mouthSmileLeft'] = float(_heldSL[155] * (1 - s) + _smiL[i] * s)
        ch['mouthSmileRight'] = float(_heldSR[155] * (1 - s) + _smiR[i] * s)
    # 1. true jaw (gain 1.0, peak 0.602 @f156 preserved)
    ch['jawOpen'] = float(f['ch']['jawOpen_mp']) * JAW_GAIN
    # 1b. LIP PARTING FROM THE FINGER PULL (iteration-2 fix, 2026-11-17):
    # MediaPipe lip/jaw channels read ~0 at f0 because the FINGERS open
    # the mouth, not the jaw — the blendshapes cannot represent
    # finger-driven opening (this is why the parent built the composite
    # gape in v2). The lips part because the fingers stretch the mouth
    # open, NOT because the jaw drops (jaw stays at jawOpen_mp). Couple
    # the lip channels to the measured composite gape (drive.json's
    # jawOpen field): lowerDown max(measured, 0.85*gape), upperUp
    # max(measured, 0.70*gape). Expected f0 lipGap ~32 mm, gap/W ~0.30
    # (source 0.33; v2's jaw-drop oval was 0.59-0.81; jaw-low alone
    # was 0.19 — too flat). The coupling decays with the gape, so the
    # release and final smile are unaffected (gape ~0.007 by f180).
    gape = float(f['ch']['jawOpen'])
    # 10. COUPLING FADES AS THE JAW OPENS (iteration 3, docstring
    # step 10): the lips part because EITHER the jaw drops OR the
    # fingers pull — when the jaw is doing the work (f155-156 peak)
    # the coupling fades so it cannot double-count on top of the jaw.
    fade = max(0.0, 1.0 - JAW_GAIN * float(f['ch']['jawOpen_mp']) / _jawPeak)
    for k in ('mouthLowerDownLeft', 'mouthLowerDownRight'):
        ch[k] = max(ch.get(k, 0.0), 0.85 * gape * fade)
    for k in ('mouthUpperUpLeft', 'mouthUpperUpRight'):
        ch[k] = max(ch.get(k, 0.0), 0.70 * gape * fade)
    # 5. final closed-lip smile (iteration 4: close 0.65 / smile 0.30 —
    # close 1.0 + smile 0.45 pursed the lips into a small "o" at f202)
    # (iteration 5: zero mouthPucker + mouthFunnel f180-215 — the
    # measured pucker (0.477 @f202) is the tracker misreading the
    # closed-lip smile; see docstring step 5)
    # (iteration 6: close ramp f165-175 + smile floor from f170 — the
    # source's mouth closes AS the hands leave, not at f180)
    if i >= 165:
        s = smoothstep((i - 165) / 10.0)
        ch['mouthClose'] = float(0.65 * s)
        if i >= 180:
            ch['mouthPucker'] = 0.0
            ch['mouthFunnel'] = 0.0
        if i >= 170:
            ch['mouthSmileLeft'] = max(ch['mouthSmileLeft'], 0.30)
            ch['mouthSmileRight'] = max(ch['mouthSmileRight'], 0.30)
    # 3. left corr = mirror of right corr (world-x negated)
    corr = dict(vf['corr'])
    for base, lkey in CORR_PAIRS:
        if CORR_R[base] not in vf['corr']:
            continue  # nasolabialLowerR absent on 1/216 v2 frames — skip, keep v2 L
        r = vf['corr'][CORR_R[base]]
        corr[lkey] = [-r[0], r[1], r[2]]
    # 2+4. right arm: plant correction, then v2 release drop; left = mirror
    arm = {'wrist': list(vf['arm']['wrist']),
           'palm': {k: list(v) for k, v in vf['arm']['palm'].items()},
           'curls': {k: list(v) for k, v in vf['arm']['curls'].items()}}
    if i < 166:
        ramp = 1.0 if i < 156 else 1.0 - smoothstep((i - 156) / 10.0)
        # FREEZE (iteration 3): the correction for i>=150 uses the f149
        # value, NOT sm[i]. sm[150+] is measured while the hand is
        # already releasing, so it is dominated by the intentional
        # release drop (f155 residual ~145 mm in y) — applying it would
        # chase the release and shove the wrist up (the first iteration-3
        # build put the f155 wrist at y +0.70, forehead height, instead
        # of ~-1.1). f149 is the last clean hook frame.
        c = sm[min(i, 149)] * ramp / IOD_MM
        arm['wrist'] = [arm['wrist'][k] + float(c[k]) for k in range(3)]
    # RELEASE SHIFT (iteration 3, 2026-11-17): the v2 clip's release
    # (wrist drop + finger fold) starts at f150, but the source's fingers
    # stay in the corners until f156 — the profile3 check showed the
    # fingertips 20-41 mm off the corners at f151-155 (leaving 5 frames
    # early). Undo the baked f150-160 release and re-apply it at
    # f156-166: wrist[1] += 5.0*s3_old - 5.0*s3_new; curls frozen at the
    # f149 hook curls through f155, then the v2 fold trajectory shifted
    # by 6 frames (v2 curls at i-6 for f156-166).
    if 150 <= i <= 166:
        s3_old = smoothstep((i - 150) / 10.0)
        s3_new = smoothstep((i - 156) / 10.0)
        arm['wrist'][1] += 5.0 * s3_old - 5.0 * s3_new
        if i < 156:
            arm['curls'] = {k: list(v) for k, v in v2['frames'][149]['arm']['curls'].items()}
        else:
            arm['curls'] = {k: list(v) for k, v in v2['frames'][i - 6]['arm']['curls'].items()}
    # NOTE: the v2 clip ALREADY carries the release drop (-5.0 IOD f150-160)
    # + finger fold baked in by build_clip.py — do NOT re-apply here
    # (first version of this script did, and f215 wrist y came out -12.11
    # vs v2's -7.11). Mirroring below carries the baked release to armL.
    armL = {'wrist': [-arm['wrist'][0], arm['wrist'][1], arm['wrist'][2]],
            'palm': mirror_palm(arm['palm']),
            'curls': {k: list(v) for k, v in arm['curls'].items()}}
    frames.append({'i': i, 't': f['t'], 'ch': ch, 'head': vf['head'],
                   'hand_ok': vf['hand_ok'], 'hand_interp': vf['hand_interp'],
                   'arm': arm, 'armL': armL, 'corr': corr})

clip = {'fps': 30, 'count': 216, 'frames': frames, 'cfg': v2['cfg'],
        'notes': ('two-hand hook (Lane 4, 2026-11-17): jawOpen=jawOpen_mp x 0.35 '
                  '(calibrated so the achieved f156 gap/W ~0.40 matches the source 0.37); '
                  'right fingertip plant-corrected onto R corner from v2 measures; '
                  'left arm/corr = mirror of corrected right; both wrists drop f156-166; '
                  'stretch+smile held at causal running max through the hook beat (tracking-noise fix); '
                  'lip coupling fades as the jaw opens (no double-count at the f156 jaw peak); '
                  'final smile f180-215 mouthClose ramp + smile floor 0.45; '
                  'tongue kinematic as v2 (Lane 3 owns biology); Adri tongue stays pink.')}
json.dump(clip, open(OUT, 'w'))
print('wrote', OUT, len(frames), 'frames')
for i in (0, 72, 142, 155, 156, 180, 202, 215):
    fr = frames[i]
    print('f%3d jawOpen %.3f strL %.3f strR %.3f close %.2f wristR %s wristL %s corrL %s' % (
        i, fr['ch']['jawOpen'], fr['ch']['mouthStretchLeft'], fr['ch']['mouthStretchRight'],
        fr['ch']['mouthClose'],
        [round(v, 2) for v in fr['arm']['wrist']],
        [round(v, 2) for v in fr['armL']['wrist']],
        [round(v * 1000, 1) for v in fr['corr']['lipCornerL']]))
