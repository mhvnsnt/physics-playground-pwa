#!/usr/bin/env python3
"""W11-style retarget measurement (Stream C): gait FFT + per-frame world-delta
(AMP check) + foot drive speed, source GLB vs retargeted GLB.
Uses retarget_noamp.py's own load/sample/Rig (same math as the retarget).
Usage: measure_retarget.py <src.glb> <src-clip> <tgt.glb> <tgt-clip> [--fps 30]
"""
import sys, json, math
import numpy as np
sys.path.insert(0, 'repo-files/docs/build-a-bitch/tools/mocap-cleanup')
import retarget_noamp as rn

def main():
    src, sclip, tgt, tclip = sys.argv[1:5]
    fps = float(sys.argv[sys.argv.index('--fps') + 1]) if '--fps' in sys.argv else 30.0
    sj, sb = rn.load(src)
    tj, tb = rn.load(tgt)
    S, Tg = rn.Rig(sj), rn.Rig(tj)
    sjoints = sj['skins'][0]['joints']
    tjoints = sorted({j for s in tj['skins'] for j in s['joints']})
    sm, tm = rn.build_map(S, sjoints), rn.build_map(Tg, tjoints)
    keys = [k for k in rn.ORDER if k in sm and k in tm]
    print(f"mapped {len(keys)}/{len(rn.ORDER)}: {keys}")
    sa = next(x for x in sj['animations'] if x.get('name') == sclip)
    ta = next(x for x in tj['animations'] if x.get('name') == tclip)
    _, srot = rn.sample(sj, sb, sa, set(sm.values()), fps)
    T, trot = rn.sample(tj, tb, ta, set(tm.values()), fps)
    print(f"frames src={len(T)} (times {T[0]:.2f}-{T[-1]:.2f}s)")
    # world-delta per bone per frame (deg): target world vs source world,
    # after removing the constant rest-pose offset (median over frames)
    max_delta, per_bone = 0.0, {}
    for k in keys:
        si, ti = sm[k], tm[k]
        deltas = []
        for f in range(len(T)):
            sover = {n: srot[n][f] for n in srot}
            tover = {n: trot[n][f] for n in trot}
            Ws = S.world(si, sover)[1]
            Wt = Tg.world(ti, tover)[1]
            d = rn.qmul(rn.qinv(Ws), Wt)
            ang = 2 * math.degrees(math.acos(min(1.0, abs(d[3]))))
            deltas.append(ang)
        deltas = np.array(deltas)
        med = float(np.median(deltas))
        resid = float(np.max(np.abs(deltas - med)))
        per_bone[k] = (round(med, 3), round(resid, 3))
        max_delta = max(max_delta, resid)
    print("per-bone world-delta (median const offset, max residual deg):")
    for k, (m, r) in per_bone.items():
        print(f"  {k}: offset {m} residual {r}")
    print(f"MAX RESIDUAL (AMP check, want ~0): {max_delta:.3f} deg")
    # gait FFT from foot world heights (adapter-style: sample foot world pos)
    def foot_series(Rig, rot, joints_map, fps):
        # foot world Y per frame via Rig.world on foot joints (positions)
        out = {}
        for role, key in (('L', 'foot.L'), ('R', 'foot.R')):
            ni = joints_map[key]
            ys = []
            for f in range(len(T)):
                over = {n: rot[n][f] for n in rot}
                ys.append(Rig.world(ni, over)[0][1])
            out[role] = np.array(ys)
        return out
    # foot joint indices: ORDER keys are 'foot.L' / 'foot.R'
    sf = foot_series(S, srot, sm, fps)
    tf = foot_series(Tg, trot, tm, fps)
    def gait_fft(aL, aR):
        diff = (aL - aL.min()) - (aR - aR.min())
        spec = np.abs(np.fft.rfft(diff - diff.mean()))
        freqs = np.fft.rfftfreq(len(diff), 1 / fps)
        band = (freqs >= 0.4) & (freqs <= 2.5)
        k = int(np.argmax(np.where(band, spec, 0)))
        return float(freqs[k])
    print(f"gait FFT src={gait_fft(sf['L'], sf['R']):.2f} Hz "
          f"tgt={gait_fft(tf['L'], tf['R']):.2f} Hz")
    for tag, f in (('src', sf), ('tgt', tf)):
        print(f"{tag} foot height: L {f['L'].min():.3f}-{f['L'].max():.3f} "
              f"R {f['R'].min():.3f}-{f['R'].max():.3f} (m, world Y)")
    # BONE-DIRECTION check (what the eye sees): child-minus-joint world
    # direction per bone, source vs target, angle between them per frame.
    # Full orientations can differ by a constant bone-axis flip (e.g. thigh
    # 175 deg) while directions match — directions are the verdict.
    print("bone-direction angle src vs tgt (deg, median / max over frames):")
    CHILD = {'hips': 'spine1', 'spine1': 'spine2', 'spine2': 'chest',
             'chest': 'neck', 'neck': 'head',
             'shoulder.L': 'upperarm.L', 'upperarm.L': 'forearm.L',
             'forearm.L': 'hand.L', 'shoulder.R': 'upperarm.R',
             'upperarm.R': 'forearm.R', 'forearm.R': 'hand.R',
             'thigh.L': 'shin.L', 'shin.L': 'foot.L',
             'thigh.R': 'shin.R', 'shin.R': 'foot.R'}
    worst = 0.0
    for k in keys:
        ck = CHILD.get(k)
        if not ck or ck not in sm or ck not in tm:
            continue
        si, ti = sm[k], tm[k]
        sci, tci = sm[ck], tm[ck]
        angs = []
        for f in range(len(T)):
            sover = {n: srot[n][f] for n in srot}
            tover = {n: trot[n][f] for n in trot}
            ds = S.world(sci, sover)[0] - S.world(si, sover)[0]
            dt = Tg.world(tci, tover)[0] - Tg.world(ti, tover)[0]
            ds = ds / (np.linalg.norm(ds) + 1e-9)
            dt = dt / (np.linalg.norm(dt) + 1e-9)
            angs.append(math.degrees(math.acos(min(1.0, abs(float(np.dot(ds, dt)))))))
        print(f"  {k}: median {np.median(angs):.2f} max {np.max(angs):.2f}")
        worst = max(worst, float(np.median(angs)))
    print(f"WORST median bone-direction angle: {worst:.2f} deg (want <5)")

if __name__ == '__main__':
    main()
