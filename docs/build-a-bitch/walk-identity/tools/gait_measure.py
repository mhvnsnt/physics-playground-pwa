#!/usr/bin/env python3
"""Gait measurement for LAFAN1 BVH walk takes (Stream C, owner-fixes 2026-11-17).

v3 (2026-11-17 successor rewrite): the v1/v2 pickers measured windows against
the WHOLE-CLIP forward axis. LAFAN1 takes are walk-turn-walk-back captures, so
the whole-clip axis is meaningless mid-take: it produced pelvis sway of 1-3 m,
stride >1 m, yaw 291 deg, and roll 400 deg on windows that were actually turns
or idle. v3 fixes, all verified against a probe run:
  * window-LOCAL forward axis (net hips displacement of that window only);
  * pelvis yaw/roll from JOINT POSITIONS (hip line LeftUpLeg-RightUpLeg),
    never from rotation matrices (those tumble when the subject turns);
  * heading gate on yaw PTP (a turn-and-return passes an end-start gate);
  * head-height gate RELATIVE to the file median (takes contain bends/falls
    where head height drops to 0.13 m; absolute gates would punish short actors);
  * 180f window preferred, 120f fallback when no straight 180f run exists;
  * strike sanity: median step time must be 0.3-1.0 s (kills cadence-450 noise).

Usage: gait_measure.py <bvh...> [--win 180] [--out gait.json]
"""
import json, math, sys
import numpy as np

def parse_bvh(path):
    with open(path) as f:
        lines = f.read().splitlines()
    joints = []  # (name, parent_idx, offset, channels)
    stack = []  # joint indices currently open
    ctx = []  # ('joint', idx) | ('end', None) — mirrors brace nesting
    i = 0
    n_frames = 0
    frame_time = 0.0
    motion = []
    while i < len(lines):
        t = lines[i].strip()
        if t.startswith(('ROOT', 'JOINT')):
            name = t.split()[1]
            parent = stack[-1] if stack else -1
            joints.append([name, parent, np.zeros(3), []])
            stack.append(len(joints) - 1)
            ctx.append(('joint', len(joints) - 1))
        elif t.startswith('End Site'):
            ctx.append(('end', None))
        elif t == '{':
            pass
        elif t == '}':
            kind, val = ctx.pop()
            if kind == 'joint':
                stack.pop()
        elif t.startswith('OFFSET'):
            if stack:
                joints[stack[-1]][2] = np.array([float(x) for x in t.split()[1:4]])
        elif t.startswith('CHANNELS'):
            parts = t.split()[2:]
            if stack:
                joints[stack[-1]][3] = parts
        elif t.startswith('Frames:'):
            n_frames = int(t.split()[1])
        elif t.startswith('Frame Time:'):
            frame_time = float(t.split()[2])
        elif t and t[0] in '-0123456789' and frame_time > 0:
            motion.append([float(x) for x in t.split()])
        i += 1
    return joints, np.array(motion), n_frames, frame_time

def euler_to_mat(rx, ry, rz, order):
    """radians, order like 'ZXY' -> apply X then Y then Z (BVH intrinsic order)."""
    def Rx(a):
        return np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    def Ry(a):
        return np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
    def Rz(a):
        return np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
    m = {'X': Rx(rx), 'Y': Ry(ry), 'Z': Rz(rz)}
    R = np.eye(3)
    for ax in order:  # BVH: rotations applied in listed order (intrinsic)
        R = R @ m[ax]
    return R

def fk(joints, frame):
    """Return dict name -> (world_pos, world_R). BVH: root pos + euler per joint.
    LAFAN1 BVH units are CENTIMETRES (hips ~92, shin offset ~43.5) — scaled to
    metres here so all gait metrics read in SI units.
    Positions/rotations are tracked in index-keyed lists (parents always precede
    children in BVH file order) and returned name-keyed."""
    pos_l = [None] * len(joints)
    rot_l = [None] * len(joints)
    idx = 0
    for ji, (name, parent, offset, chans) in enumerate(joints):
        vals = {}
        for c in chans:
            vals[c] = frame[idx]; idx += 1
        if parent == -1:
            p = np.array([vals.get('Xposition', 0), vals.get('Yposition', 0), vals.get('Zposition', 0)]) * 0.01
            order = ''.join(c[0] for c in chans if 'rotation' in c)
            R = euler_to_mat(math.radians(vals.get('Xrotation', 0)),
                             math.radians(vals.get('Yrotation', 0)),
                             math.radians(vals.get('Zrotation', 0)), order)
        else:
            order = ''.join(c[0] for c in chans if 'rotation' in c)
            Rl = euler_to_mat(math.radians(vals.get('Xrotation', 0)),
                              math.radians(vals.get('Yrotation', 0)),
                              math.radians(vals.get('Zrotation', 0)), order)
            pp, pr = pos_l[parent], rot_l[parent]
            p = pp + pr @ (offset * 0.01)
            R = pr @ Rl
        pos_l[ji] = p; rot_l[ji] = R
    return {joints[i][0]: pos_l[i] for i in range(len(joints))}, \
           {joints[i][0]: rot_l[i] for i in range(len(joints))}

JOINT_ALIASES = {
    'hips': ['Hips'], 'spine': ['Spine'], 'chest': ['Chest'], 'neck': ['Neck'], 'head': ['Head'],
    'shL': ['LeftShoulder'], 'upL': ['LeftArm'], 'foL': ['LeftForeArm'], 'haL': ['LeftHand'],
    'shR': ['RightShoulder'], 'upR': ['RightArm'], 'foR': ['RightForeArm'], 'haR': ['RightHand'],
    'thL': ['LeftUpLeg'], 'shnL': ['LeftLeg'], 'ftL': ['LeftFoot'], 'toeL': ['LeftToe'],
    'thR': ['RightUpLeg'], 'shnR': ['RightLeg'], 'ftR': ['RightFoot'], 'toeR': ['RightToe'],
}

def find(name_list, joints):
    names = [j[0] for j in joints]
    for n in name_list:
        if n in names:
            return n
    return None

def joint_angle(R_parent, R_child):
    """Flexion-ish: angle between parent and child world rotations (deg)."""
    d = R_parent.T @ R_child
    c = np.clip((np.trace(d) - 1) / 2, -1, 1)
    return math.degrees(math.acos(c))

def measure(path, win_pref=180):
    joints, motion, n_frames, ft = parse_bvh(path)
    fps = 1.0 / ft if ft else 30.0
    names = {k: find(v, joints) for k, v in JOINT_ALIASES.items()}
    need = [n for n in names.values() if n]
    P = {n: [] for n in need}
    R = {n: [] for n in need}
    for f in range(n_frames):
        pos, rot = fk(joints, motion[f])
        for n in need:
            P[n].append(pos[n]); R[n].append(rot[n])
    for n in need:
        P[n] = np.array(P[n]); R[n] = np.array(R[n])
    hips = P[names['hips']]
    head_y = P[names['head']][:, 1]
    head_med = float(np.median(head_y))
    # position-based pelvis yaw/roll from the hip line (robust to turns)
    hip_line = P[names['thL']] - P[names['thR']]
    hip_len = np.linalg.norm(hip_line, axis=1)
    facing = np.stack([-hip_line[:, 2], hip_line[:, 0]], axis=1)
    yaw_all = np.unwrap(np.arctan2(facing[:, 0], facing[:, 1]))
    roll_all = np.degrees(np.arcsin(np.clip(hip_line[:, 1] / hip_len, -1, 1)))

    def window_stats(s, win):
        """Local-axis stats for candidate window [s, s+win). None if degenerate."""
        e = s + win
        seg = hips[s:e]
        d = seg[-1, [0, 2]] - seg[0, [0, 2]]
        net = float(np.linalg.norm(d))
        dur = win / fps
        speed = net / dur
        path_len = float(np.sum(np.linalg.norm(np.diff(seg[:, [0, 2]], axis=0), axis=1)))
        straight = net / path_len if path_len > 1e-6 else 0.0
        yaw_ptp = float(np.ptp(yaw_all[s:e])) * 180 / math.pi
        roll_ptp = float(np.ptp(roll_all[s:e]))
        h_med = float(np.median(head_y[s:e]))
        h_min = float(np.min(head_y[s:e]))
        return dict(s=s, e=e, win=win, net=net, speed=speed, straight=straight,
                    yaw_ptp=yaw_ptp, roll_ptp=roll_ptp, h_med=h_med, h_min=h_min)

    def passes(ws):
        return (0.5 <= ws['speed'] <= 1.6 and ws['straight'] >= 0.9
                and ws['yaw_ptp'] < 20 and ws['roll_ptp'] < 20
                and 0.85 * head_med <= ws['h_med'] <= 1.15 * head_med
                and ws['h_min'] > 0.7 * head_med)

    def score(ws):
        # prefer a natural walk speed (~1.15 m/s), straight, steady heading
        return (abs(ws['speed'] - 1.15) * 2.0 + (1 - ws['straight']) * 5.0
                + ws['yaw_ptp'] / 20.0 + ws['roll_ptp'] / 20.0)

    best = None
    for win in (win_pref, 120, 90):
        cands = [window_stats(s, win) for s in range(0, max(1, n_frames - win), 30)]
        passing = [c for c in cands if passes(c)]
        if passing:
            best = min(passing, key=score)
            break
    if best is None:
        # nothing passed: take the fastest straight-ish 180f window, flagged invalid
        cands = [window_stats(s, win_pref) for s in range(0, max(1, n_frames - win_pref), 30)]
        best = max(cands, key=lambda c: c['speed'] * c['straight'])
        best['fallback'] = True
    else:
        best['fallback'] = False
    s, e, win = best['s'], best['e'], best['win']
    W = slice(s, e)
    # ---- window-local axes: forward = window net displacement ----
    d = hips[e - 1, [0, 2]] - hips[s, [0, 2]]
    fwd = d / np.linalg.norm(d) if np.linalg.norm(d) > 1e-6 else np.array([0.0, 0.0, 1.0])
    fwd3 = np.array([fwd[0], 0, fwd[1]])
    lat3 = np.array([-fwd3[2], 0, fwd3[0]])
    along = hips @ fwd3
    lateral = hips @ lat3
    # ---- gait metrics on window ----
    ftL, ftR = P[names['ftL']][W], P[names['ftR']][W]
    gL = ftL[:, 1] - ftL[:, 1].min()
    gR = ftR[:, 1] - ftR[:, 1].min()
    diff = gL - gR
    spec = np.abs(np.fft.rfft(diff - diff.mean()))
    freqs = np.fft.rfftfreq(len(diff), 1 / fps)
    band = (freqs >= 0.4) & (freqs <= 2.5)
    k = int(np.argmax(np.where(band, spec, 0)))
    gait_hz = float(freqs[k])
    def strikes(g, along_foot):
        v = np.gradient(along_foot) * fps
        idx = []
        for i in range(2, len(g) - 2):
            if g[i] <= g[i - 1] and g[i] <= g[i + 1] and g[i] < 0.02 and v[i] < 0.3:
                if not idx or i - idx[-1] > 8:
                    idx.append(i)
        return idx
    aL = ftL @ fwd3; aR = ftR @ fwd3
    sL, sR = strikes(gL, aL), strikes(gR, aR)
    all_strikes = sorted([(i, 'L') for i in sL] + [(i, 'R') for i in sR])
    cadence = stride = 0.0
    step_time_ok = False
    if len(all_strikes) >= 3:
        periods = np.diff([i for i, _ in all_strikes])
        step_time = float(np.median(periods)) / fps
        if 0.3 <= step_time <= 1.0:
            step_time_ok = True
            cadence = 60.0 / step_time
            n2 = int(round(2 * step_time * fps))
            vals = [along[s + i + n2] - along[s + i]
                    for i, _ in all_strikes[:-2] if s + i + n2 < e]
            stride = float(np.median(vals)) if vals else 0.0
    widths = []
    for i, side in all_strikes:
        widths.append(abs(float(ftL[i] @ lat3) - float(ftR[i] @ lat3)))
    step_width = float(np.median(widths)) if widths else 0.0
    sway = float(np.ptp(lateral[W]))
    roll_amp = float(np.ptp(roll_all[W]))
    yaw_amp = float(np.ptp(yaw_all[W])) * 180 / math.pi
    bob = float(np.ptp(hips[W, 1]))
    def rng(a, b):
        vals = [joint_angle(R[names[a]][W][i], R[names[b]][W][i]) for i in range(win)]
        return float(np.percentile(vals, 95) - np.percentile(vals, 5)), float(np.median(vals))
    hipL_rng, _ = rng('hips', 'thL'); hipR_rng, _ = rng('hips', 'thR')
    kneeL_rng, _ = rng('thL', 'shnL'); kneeR_rng, _ = rng('thR', 'shnR')
    shL_rng, _ = rng('shL', 'upL'); shR_rng, _ = rng('shR', 'upR')
    elL_rng, _ = rng('upL', 'foL'); elR_rng, _ = rng('upR', 'foR')
    clearance = float(max(gL.max(), gR.max()))
    def jerk_rms(Ps):
        v = np.gradient(Ps, 1 / fps, axis=0)
        a = np.gradient(v, 1 / fps, axis=0)
        j = np.gradient(a, 1 / fps, axis=0)
        return float(np.sqrt(np.mean(np.sum(j ** 2, axis=1))))
    jerk_pelvis = jerk_rms(hips[W])
    jerk_head = jerk_rms(P[names['head']][W]) if names['head'] else 0.0
    speed = float(np.mean(np.diff(along[W]) * fps))
    n_strikes = len(all_strikes)
    knee_rng = (kneeL_rng + kneeR_rng) / 2
    walk_valid = bool(
        not best['fallback'] and step_time_ok and n_strikes >= 6
        and 70 <= cadence <= 170 and 0.5 <= abs(stride) <= 1.6
        and 0.7 <= abs(speed) <= 1.5 and bob < 0.12
        and 40 <= knee_rng <= 75 and 0.05 <= clearance <= 0.25
        and yaw_amp < 20 and roll_amp < 20)
    return {
        'file': path.split('/')[-1], 'frames': n_frames, 'fps': round(fps, 2),
        'window': [int(s), int(e)], 'window_frames': int(win),
        'window_score': round(float(score(best)) if not best['fallback'] else -1.0, 4),
        'window_fallback': bool(best['fallback']),
        'n_strikes': n_strikes, 'walk_valid': walk_valid,
        'speed_mps': round(speed, 3), 'cadence_steps_min': round(cadence, 1),
        'stride_m': round(stride, 3), 'step_width_m': round(step_width, 3),
        'pelvis_sway_m': round(sway, 3), 'pelvis_roll_deg': round(roll_amp, 1),
        'pelvis_yaw_deg': round(yaw_amp, 1), 'vertical_bob_m': round(bob, 3),
        'hip_flex_range_deg': round((hipL_rng + hipR_rng) / 2, 1),
        'knee_flex_range_deg': round(knee_rng, 1),
        'arm_swing_deg': round((shL_rng + shR_rng) / 2, 1),
        'elbow_flex_range_deg': round((elL_rng + elR_rng) / 2, 1),
        'foot_clearance_m': round(clearance, 3),
        'pelvis_jerk_m_s3': round(jerk_pelvis, 1), 'head_jerk_m_s3': round(jerk_head, 1),
        'gait_fft_hz': round(gait_hz, 2),
    }

if __name__ == '__main__':
    out = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
    files = [a for a in sys.argv[1:] if a.endswith('.bvh')]
    win = int(sys.argv[sys.argv.index('--win') + 1]) if '--win' in sys.argv else 180
    results = []
    for f in files:
        try:
            r = measure(f, win)
            results.append(r)
            print(json.dumps(r))
        except Exception as ex:
            print(f'ERROR {f}: {ex}', file=sys.stderr)
    if out:
        json.dump(results, open(out, 'w'), indent=1)
        print(f'wrote {out} ({len(results)} clips)')
