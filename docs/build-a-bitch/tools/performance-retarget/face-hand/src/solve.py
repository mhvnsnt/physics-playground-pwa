#!/usr/bin/env python3
"""solve.py — the measured solve. Converts tracked performance data into
harness frame data with NO hand-authored poses:

FACE
  - jawOpen / mouthStretch are solved by INVERTING the rig's measured channel
    response curves (calibrate.py sweeps) against the source measurement table
    (measure.py): the applied channel values make Adri's mouth opening / corner
    displacement match the source's, in IOD units, frame by frame.
  - all other channels pass through from the tracked blendshapes at 1.0.
  - tongueOut is DERIVED, not tracked (MediaPipe reads 0.000 for the whole
    clip and colour segmentation of the tongue failed its sanity check):
    tongue = clip((mouth_h - h_in) / (h_full - h_in)) with h_in / h_full taken
    from the measurement table (95th pct of the tongue-in window / median of
    the hold window). Named as derived wherever reported.

HAND (full skeleton solve, every tracked frame)
  - pose in camera space by PnP: the hand's 21 metric WORLD landmarks are the
    object model, the 21 image landmarks the observations (f = frame width px,
    MediaPipe's own metric convention).
  - palm frame from the PnP-posed landmarks: x = knuckle axis (pinky->index),
    y = finger dir (wrist->middle MCP), z = palm-out = cross(y, x)
    (geometric identity for a right hand). The harness applies
    Q_hand = B * A_local^-1 with A_local from Adri's own skeleton.
  - wrist position in head space: image-plane offset from the nose in IOD,
    depth from PnP vs the face's apparent-size depth (nominal outer reference
    IOD 0.095 m — a stated constant; the hand never leaves the face's depth
    neighbourhood, and contact is verified in the delta table).
  - finger curls = true 3D joint flexion angles from the world landmarks.
  - untracked frames: linear/slerp interpolation of the measured series
    (flagged per frame as hand_interp). No templates anywhere.

PASS 2 (--achieved): adjusts jaw by the measured height residual / local
response slope, and emits the corrective deformation layer: per-frame corner
residuals (target - achieved, head frame, IOD) converted to world-space bone
translations split across lipCorner / nasolabial / cheekUpper / cheekLower.

Usage:
  python3 solve.py <tracked_v2.json> <source_measurements.json> <responses.json> <out.json>
  python3 solve.py ... --achieved <achieved1.json> --out2 <out2.json>
"""
import json, os, sys
import numpy as np
import cv2
from scipy.signal import savgol_filter
from scipy.spatial.transform import Rotation as Rot, Slerp

IOD_NOM_M = 0.095  # nominal source IOD (iris-centre distance), metres — stated constant
FINGERS = {'thumb': [1, 2, 3, 4], 'index': [5, 6, 7, 8], 'middle': [9, 10, 11, 12],
           'ring': [13, 14, 15, 16], 'pinky': [17, 18, 19, 20]}


def smooth(x, win=5, poly=2):
    x = np.asarray(x, float)
    if len(x) < win or np.isnan(x).any():
        return x
    return savgol_filter(x, win, poly)


def clamp(x, a, b):
    return float(np.clip(x, a, b))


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


def joint_flex(p0, p1, p2):
    v1 = np.array(p0) - np.array(p1)
    v2 = np.array(p2) - np.array(p1)
    n1, n2 = np.linalg.norm(v1), np.linalg.norm(v2)
    if n1 < 1e-9 or n2 < 1e-9:
        return 0.0
    c = np.clip(np.dot(v1, v2) / (n1 * n2), -1, 1)
    return float(np.pi - np.arccos(c))


def resp_curve(rows, iod, key_fn):
    """rows: calib sweep rows [{'ch':{...}, 'm': measure}] -> (values, key_fn(measure))"""
    vs, ys = [], []
    for r in rows:
        v = list(r['ch'].values())[0]
        vs.append(v)
        ys.append(key_fn(r['m'], iod))
    return np.array(vs), np.array(ys)


def invert_resp(vs, ys, target, vmax=2.5):
    """Invert a (near-)monotone response with linear slope extrapolation."""
    order = np.argsort(vs)
    vs, ys = vs[order], ys[order]
    if target <= ys[0]:
        if ys[1] > ys[0]:
            return max(0.0, vs[0] + (target - ys[0]) * (vs[1] - vs[0]) / (ys[1] - ys[0]))
        return 0.0
    if target >= ys[-1]:
        slope = (ys[-1] - ys[-2]) / max(vs[-1] - vs[-2], 1e-6)
        if slope < 1e-4:
            return float(vs[-1])
        return float(min(vmax, vs[-1] + (target - ys[-1]) / slope))
    return float(np.interp(target, ys, vs))


def slope_at(vs, ys, v):
    order = np.argsort(vs)
    vs, ys = vs[order], ys[order]
    d = np.gradient(ys, vs)
    return float(np.interp(v, vs, d))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    tracked_p, meas_p, resp_p, out_p = args[:4]
    achieved_p = None
    if '--achieved' in sys.argv:
        achieved_p = sys.argv[sys.argv.index('--achieved') + 1]

    T = json.load(open(tracked_p))
    M = {f['i']: f for f in json.load(open(meas_p))['frames']}
    R = json.load(open(resp_p))
    fps, W, H = T['fps'], T['width'], T['height']
    fr = T['frames']
    N = len(fr)
    iod_a = R['adri_iod_m']

    def lip_h(m):
        return float(np.linalg.norm(np.array(m['lipUp']) - np.array(m['lipLow']))) / iod_a

    def mouth_w(m):
        return float(np.linalg.norm(np.array(m['cL']) - np.array(m['cR']))) / iod_a

    neut = R['neutral']
    h0 = lip_h(neut)
    w0 = mouth_w(neut)
    cL0 = np.array(neut['cL'])
    cR0 = np.array(neut['cR'])

    jawprobe_p = os.path.join(os.path.dirname(resp_p), 'jaw_response.json')
    if os.path.exists(jawprobe_p):
        JP = json.load(open(jawprobe_p))
        jawrad = JP['jaw_rad']
        jaw_vs = np.array([r['theta'] / jawrad for r in JP['rows']])
        jaw_h = np.array([r['lip_h_iod'] for r in JP['rows']])
        print(f'jaw curve from jawprobe: jawRad={jawrad} rad, h at v=1: '
              f'{float(np.interp(1.0, jaw_vs, jaw_h)):.3f} IOD')
    else:
        jaw_vs, jaw_h = resp_curve(R['jawOpen'], iod_a, lambda m, i: lip_h(m))
        jawrad = 0.38
    st_vs, st_w = resp_curve(R['stretchPair'], iod_a, lambda m, i: mouth_w(m))
    smi_vs, smi_w = resp_curve(R['smilePair'], iod_a, lambda m, i: mouth_w(m))
    str_vs, str_cR = resp_curve(R['stretchR'], iod_a,
                                lambda m, i: float((np.array(m['cR']) - cR0)[0]) / i)
    ld_vs, ld_h = resp_curve(R['lowerDownPair'], iod_a, lambda m, i: lip_h(m))
    print(f'responses: jaw h {jaw_h[0]:.3f}->{jaw_h[-1]:.3f} IOD over v 0..1; '
          f'stretchPair w {st_w[0]:.3f}->{st_w[-1]:.3f}; stretchR cR.x {str_cR[0]:.3f}->{str_cR[-1]:.3f}; '
          f'lowerDown h {ld_h[0]:.3f}->{ld_h[-1]:.3f}; h0={h0:.3f} w0={w0:.3f}')

    # ---------- raw series ----------
    CH = list(json.load(open(RESP_MAP))['mapping'].keys()) if False else None
    bs_names = set()
    for f in fr:
        bs_names |= set(f.get('bs', {}).keys())
    bs = {name: np.array([f.get('bs', {}).get(name, 0.0) for f in fr]) for name in bs_names}

    mh = np.array([M[i].get('mouth_h', 0.0) for i in range(N)])
    # tongue (derived; named)
    tin = fr[:int(6.0 * fps)]
    h_in = float(np.percentile([M[f['i']].get('mouth_h', 0.0) for f in tin], 95))
    hold = [M[i].get('mouth_h', 0.0) for i in range(int(8 * fps), int(11 * fps))]
    h_full = float(np.median(hold))
    tongue = np.clip((mh - h_in) / max(h_full - h_in, 1e-6), 0, 1)
    tongue = smooth(tongue, 9, 2)
    print(f'tongue(derived): h_in={h_in:.3f} h_full={h_full:.3f} peak={tongue.max():.2f}')

    # ---------- face channels ----------
    v_jaw = np.zeros(N)
    v_str = np.zeros(N)   # pair value (symmetric part)
    v_strR = np.zeros(N)
    v_strL = np.zeros(N)
    for i in range(N):
        ld = (bs['mouthLowerDownLeft'][i] + bs['mouthLowerDownRight'][i]) / 2 if 'mouthLowerDownLeft' in bs else 0.0
        ld_contrib = float(np.interp(ld, ld_vs, ld_h)) - h0 if ld > 0.01 else 0.0
        target_h = h0 + mh[i] - ld_contrib
        v_jaw[i] = invert_resp(jaw_vs, jaw_h, target_h, vmax=1.6)
        # width: JOINT inversion - the raw smile pair (passed through at 1.0)
        # already widens the mouth by its measured response; the stretch pair
        # only supplies the residual. (Pass-1 bug: inverting the stretch pair
        # against the full target stacked both and overshot width by +0.22 IOD.)
        mw_src_neutral = float(np.median([M[j].get('mouth_w', 0.92) for j in range(N)
                                          if M[j].get('beat') == 'cup' and 'mouth_w' in M[j]]))
        target_w = w0 + (M[i].get('mouth_w', mw_src_neutral) - mw_src_neutral)
        smi_pair = (bs['mouthSmileLeft'][i] + bs['mouthSmileRight'][i]) / 2 if 'mouthSmileLeft' in bs else 0.0
        d_smi = float(np.interp(smi_pair, smi_vs, smi_w)) - w0 if smi_pair > 0.01 else 0.0
        v_str[i] = invert_resp(st_vs, st_w, target_w - d_smi, vmax=2.5)
        v_strR[i] = v_str[i]  # symmetric in pass 1; pass-2 corrective carries the asymmetry
    v_jaw_s = smooth(np.clip(v_jaw, 0, 1.6))
    g_jaw = float(np.sum(bs['jawOpen'] * v_jaw_s) / max(np.sum(bs['jawOpen'] ** 2), 1e-9))
    print(f'jaw: solved v range {v_jaw_s.min():.2f}..{v_jaw_s.max():.2f}; equivalent scalar gain vs blendshape = {g_jaw:.2f}')

    # ---------- head (v1 extraction; rig signs are harness cfg constants) ----------
    yaw = np.zeros(N); pitch = np.zeros(N); roll = np.zeros(N)
    for i, f in enumerate(fr):
        A = np.array(f['mat']).reshape(4, 4)
        fwd = A[:3, 2]; right = A[:3, 0]
        yaw[i] = np.degrees(np.arctan2(fwd[0], fwd[2]))
        pitch[i] = np.degrees(np.arctan2(fwd[1], fwd[2]))
        roll[i] = np.degrees(np.arctan2(-right[1], right[0]))
    yaw, pitch, roll = smooth(yaw), smooth(pitch), smooth(roll)

    # ---------- hand solve ----------
    # All geometry is computed in PHYSICAL viewer space (x right, y UP,
    # z toward viewer - right-handed), because cross products taken in the
    # y-down image listing are mirrored: pass 1 stored palm frames whose
    # handedness flipped through the harness camera map (det -1), which
    # corrupted the hand quaternion (norm 0.71) and the palm orientation.
    # The head frame is GEOMETRIC (landmarks, no face-matrix convention):
    # origin = nose, X = toward her left (iris 468->473), Y = up
    # (chin -> eye line), Z = X x Y (out of the face). The wrist is stored
    # as an offset from the nose in that frame, in IOD units; the harness
    # rebuilds the same frame on the rig (eye/lip geometry) and places it.
    # Palm orientation comes from the metric WORLD landmarks (a PnP fit
    # against the image landmarks was tried and rejected on evidence:
    # MediaPipe's two heads are not pinhole-consistent below ~11-22 px).
    # The wlm->physical sign convention is chosen once, by agreement with
    # the independent image-landmark palm normals in the measurement table.
    # Wrist x/y from the image landmarks; wrist depth from apparent size
    # (2D similarity scale of wlm.xy -> image xy, f = frame width), face
    # depth from apparent IOD with the stated 0.063 m iris constant; the
    # nose sits 0.038 m in front of the eye plane (measured on this clip:
    # 97.5 px at IOD 163 px = 0.60 IOD).
    IPD_NOM_M = 0.063
    PROTR_M = 0.038
    wrist_h = np.full((N, 3), np.nan)       # IOD units, geometric head frame
    palm_R = [None] * N                      # columns = palm axes, LISTING coords
    curls = {fn: np.full((N, 3), np.nan) for fn in FINGERS}
    hand_ok = np.zeros(N, bool)
    palm_dis = np.full(N, np.nan)            # wlm vs image palm-normal disagreement (deg)

    def phys(p, Wd, Hd):
        return np.array([p[0] * Wd, -p[1] * Hd, -p[2] * Wd], float)

    def head_frame_geo(flm):
        eR = phys(flm[468], W, H)
        eL = phys(flm[473], W, H)
        eye_mid = (eR + eL) / 2
        iod_px = float(np.linalg.norm(eL - eR))
        X = (eL - eR) / iod_px
        up_raw = eye_mid - phys(flm[152], W, H)
        Y = up_raw - X * np.dot(up_raw, X)
        Y = Y / np.linalg.norm(Y)
        Z = np.cross(X, Y)
        return phys(flm[1], W, H), X, Y, Z, iod_px

    def palm_frame_phys(P):
        fd = P[9] - P[0]
        kx = P[5] - P[17]
        z = np.cross(fd, kx)
        nz = np.linalg.norm(z)
        if nz < 1e-12:
            return None
        z = z / nz
        x = kx - z * np.dot(kx, z)
        x = x / (np.linalg.norm(x) + 1e-12)
        y = np.cross(z, x)
        return np.stack([x, y, z], axis=1)

    # Stored palm contract: the physical frame itself (axes in camera-aligned
    # coords, x right / y up / z toward viewer) - a proper rotation, det +1,
    # so the Slerp round-trip below is exact. The harness maps these axes
    # through the render camera basis with no sign flips.

    # choose the wlm->physical sign convention once, from palm-normal agreement
    conv_votes = {}
    for sy in (1, -1):
        for sz in (1, -1):
            angs = []
            for i, f in enumerate(fr):
                h = pick_hand(f)
                pn = M[i].get('palm_n')
                if h is None or not h.get('wlm') or not pn:
                    continue
                P = np.array(h['wlm'], float) * np.array([1, sy, sz])
                Pf = palm_frame_phys(P)
                if Pf is None:
                    continue
                c = np.clip(np.dot(Pf[:, 2], np.array(pn)), -1, 1)
                angs.append(np.degrees(np.arccos(c)))
            if angs:
                conv_votes[(sy, sz)] = float(np.median(angs))
    conv = min(conv_votes, key=conv_votes.get)
    print('wlm->physical sign convention (sy,sz) =', conv,
          'median palm disagreement by candidate:',
          {k: round(v, 1) for k, v in conv_votes.items()})

    z_wrist_series = np.full(N, np.nan)
    for i, f in enumerate(fr):
        h = pick_hand(f)
        if h is None or not h.get('wlm'):
            continue
        hand_ok[i] = True
        wlm = np.array(h['wlm'], float)
        P = wlm * np.array([1, conv[0], conv[1]])
        Pf = palm_frame_phys(P)
        if Pf is not None:
            palm_R[i] = Pf
        pn = M[i].get('palm_n')
        if pn and Pf is not None:
            c = np.clip(np.dot(Pf[:, 2], np.array(pn)), -1, 1)
            palm_dis[i] = float(np.degrees(np.arccos(c)))
        for fn, idxs in FINGERS.items():
            chain = [0] + idxs
            curls[fn][i] = [joint_flex(wlm[chain[j]], wlm[chain[j + 1]], wlm[chain[j + 2]])
                            for j in range(3)]
        lm = np.array(h['lm'], float)
        O, X, Y, Z, iod_px = head_frame_geo(f['flm'])
        U2 = wlm[:, :2] - wlm[:, :2].mean(0)
        Q2 = np.stack([lm[:, 0] * W, lm[:, 1] * H], axis=1)
        Q2c = Q2 - Q2.mean(0)
        Hm = U2.T @ Q2c
        Uu, S, Vt = np.linalg.svd(Hm)
        d = np.sign(np.linalg.det(Vt.T @ Uu.T))
        s2d = float(np.dot(S, [1, d]) / max(np.sum(U2 ** 2), 1e-12))
        z_face = W * IPD_NOM_M / iod_px
        z_wrist = W / s2d if s2d > 0 else np.nan
        z_wrist_series[i] = z_wrist
        depth_off_iod = ((z_face - PROTR_M) - z_wrist) / IPD_NOM_M
        W3 = np.array([lm[0][0] * W, -lm[0][1] * H, O[2] + depth_off_iod * iod_px])
        rel = W3 - O
        wrist_h[i] = np.array([rel @ X, rel @ Y, rel @ Z]) / iod_px
    okm = hand_ok & ~np.isnan(wrist_h[:, 2])
    if okm.sum() > 9:
        zcol = wrist_h[okm, 2]
        wrist_h[okm, 2] = savgol_filter(zcol, 9, 2) if len(zcol) > 9 else zcol
    print(f'hand: tracked {int(hand_ok.sum())}/{N}; palm disagreement (wlm vs image) '
          f'median {np.nanmedian(palm_dis):.1f} deg; wrist depth median '
          f'{np.nanmedian(z_wrist_series):.2f} m')

    # gap interpolation (measured series only; flagged)
    idx_ok = np.where(hand_ok)[0]
    palm_q = [None] * N
    for i in range(N):
        if palm_R[i] is not None:
            palm_q[i] = Rot.from_matrix(palm_R[i])
    slerp = None
    if len(idx_ok) >= 2:
        slerp = Slerp(idx_ok, Rot.concatenate([palm_q[i] for i in idx_ok]))
    for c in range(3):
        col = wrist_h[:, c]
        col[~hand_ok] = np.interp(np.arange(N)[~hand_ok], idx_ok, col[hand_ok])
        wrist_h[:, c] = smooth(col)
    for fn in FINGERS:
        for j in range(3):
            col = curls[fn][:, j]
            col[~hand_ok] = np.interp(np.arange(N)[~hand_ok], idx_ok, col[hand_ok])
            curls[fn][:, j] = smooth(np.clip(col, 0, 2.2))
    palm_axes = []
    for i in range(N):
        q = palm_q[i] if palm_q[i] is not None else slerp([i])[0]
        m = q.as_matrix()
        palm_axes.append({'x': [round(float(v), 4) for v in m[:, 0]],
                          'y': [round(float(v), 4) for v in m[:, 1]],
                          'z': [round(float(v), 4) for v in m[:, 2]]})

    # ---------- assemble frames ----------
    frames_out = []
    for i in range(N):
        ch = {}
        for name in bs_names:
            if name in ('jawOpen', 'tongueOut'):
                continue
            v = clamp(bs[name][i], 0, 1)
            if v > 0.001:
                ch[name] = round(v, 4)
        ch['jawOpen'] = round(clamp(v_jaw_s[i], 0, 1.6), 4)
        pair = v_str[i]
        ch['mouthStretchLeft'] = round(clamp(max(pair, 0.0), 0, 2.5), 4)
        ch['mouthStretchRight'] = round(clamp(max(v_strR[i], pair * 0.85), 0, 2.5), 4)
        if tongue[i] > 0.001:
            ch['tongueOut'] = round(float(tongue[i]), 4)
        frames_out.append({
            'i': i, 't': round(i / fps, 3), 'ch': ch,
            'head': [round(float(pitch[i]), 2), round(float(yaw[i]), 2), round(float(roll[i]), 2)],
            'hand_ok': bool(hand_ok[i]), 'hand_interp': bool(not hand_ok[i]),
            'arm': {'wrist': [round(float(x), 4) for x in wrist_h[i]],
                    'palm': palm_axes[i],
                    'curls': {fn: [round(float(x), 3) for x in curls[fn][i]] for fn in FINGERS}},
        })

    report = {'jaw_gain_equiv': round(g_jaw, 3), 'h0_iod': round(h0, 4), 'w0_iod': round(w0, 4),
              'tongue_h_in': round(h_in, 4), 'tongue_h_full': round(h_full, 4),
              'hand_ok': int(hand_ok.sum()), 'palm_disagree_deg': round(float(np.nanmedian(palm_dis)), 1)}
    cfg_out = {'jawRad': jawrad}
    _framing_p = os.path.join(os.path.dirname(os.path.abspath(resp_p)), 'framing.json')
    if os.path.exists(_framing_p):
        cfg_out.update(json.load(open(_framing_p)))
        print('framing applied to cfg:', cfg_out)
    out = {'fps': fps, 'count': N, 'frames': frames_out, 'solve_report': report,
           'cfg': cfg_out}

    # ---------- pass 2 ----------
    if achieved_p:
        A = {int(k): v for k, v in json.load(open(achieved_p)).items()}
        # rig head frame, geometric (same construction as the source side):
        # axes from the neutral measure's eye/lip geometry.
        _nm = R['neutral']
        _eL, _eR = np.array(_nm['eyeL']), np.array(_nm['eyeR'])
        _em = (_eL + _eR) / 2
        _Xn = (_eL - _eR) / np.linalg.norm(_eL - _eR)
        _up = _em - np.array(_nm['lipLow'])
        _Yn = _up - _Xn * np.dot(_up, _Xn)
        _Yn = _Yn / np.linalg.norm(_Yn)
        _Zn = np.cross(_Xn, _Yn)
        RAX = np.stack([_Xn, _Yn, _Zn], axis=1)          # rest axes (columns)
        Rq0 = Rot.from_quat(_nm['headQ']).as_matrix()
        jaw_slope = np.array([slope_at(jaw_vs, jaw_h, v) for v in v_jaw_s])

        def rel_off(a, key):
            Rq = Rot.from_quat(a['headQ']).as_matrix()
            axes = (Rq @ Rq0.T) @ RAX
            em = (np.array(a['eyeL']) + np.array(a['eyeR'])) / 2
            return axes.T @ (np.array(a[key]) - em) / iod_a, axes

        neut_idx = sorted(A)[:15]
        neut_off = {k: np.median([rel_off(A[j], k)[0] for j in neut_idx], axis=0)
                    for k in ('cL', 'cR')}
        n_adj = 0
        for i in range(N):
            if i not in A:
                continue
            a = A[i]
            ach_h = lip_h(a)
            target_h = h0 + mh[i]
            dv = (target_h - ach_h) / max(jaw_slope[i], 0.15)
            if abs(dv) > 0.005:
                frames_out[i]['ch']['jawOpen'] = round(clamp(v_jaw_s[i] + 0.85 * dv, 0, 1.6), 4)
                n_adj += 1
            # corner residuals in the geometric head frame (IOD), converted
            # to world through the frame's current axes.
            for side, key, cname in (('R', 'cR', 'cornerR_off'), ('L', 'cL', 'cornerL_off')):
                tgt = np.array(M[i].get(cname, [0, 0, 0]), float)
                rel, axes = rel_off(a, key)
                ach_c = rel - neut_off[key]
                resid = (tgt - ach_c) * iod_a
                if np.linalg.norm(resid) > 0.0008:  # ignore sub-mm residuals
                    world = axes @ resid
                    corr = frames_out[i].setdefault('corr', {})
                    split = {f'lipCorner{side}': 0.55, f'nasolabialMouthCorner{side}': 0.25,
                             f'cheekUpper{side}': 0.10, f'cheekLower{side}': 0.10}
                    for bn, frac in split.items():
                        corr[bn] = [round(float(x), 5) for x in world * frac]
        report['pass2_jaw_adjusted'] = n_adj
        out['solve_report'] = report
        print('pass2: jaw adjusted on', n_adj, 'frames; corrective emitted')

    json.dump(out, open(out_p, 'w'))
    print('wrote', out_p, json.dumps(report))

if __name__ == '__main__':
    main()
