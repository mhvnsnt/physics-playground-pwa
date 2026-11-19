#!/usr/bin/env python3
"""V2: segment-aware, body-frame measurements."""
import json
import numpy as np
from scipy.signal import find_peaks, welch

D = json.load(open("/home/hatch/workspace/_glute-study-20261108/landmarks.json"))
fps = D["fps"]; W, H = D["width"], D["height"]
F = D["frames"]; N = len(F)

def S(idx, c, world=False):
    out = np.full(N, np.nan)
    k = "world" if world else "landmarks"
    for i, f in enumerate(F):
        if k in f: out[i] = f[k][idx][c]
    return out

def sm(a, w=5):
    b = a.copy(); n = np.isnan(b)
    if n.any(): b[n] = np.interp(np.flatnonzero(n), np.flatnonzero(~n), b[~n])
    return np.convolve(b, np.ones(w)/w, "same")

lhx, lhy, rhx, rhy = S(23,"x"), S(23,"y"), S(24,"x"), S(24,"y")
lsx, lsy, rsx, rsy = S(11,"x"), S(11,"y"), S(12,"x"), S(12,"y")
lax, lay, rax, ray = S(27,"x"), S(27,"y"), S(28,"x"), S(28,"y")
hipx, hipy = (lhx+rhx)/2, (lhy+rhy)/2
shx = (lsx+rsx)/2
ankx = (lax+rax)/2
hip_sep = np.hypot((lhx-rhx)*W, (lhy-rhy)*H)
torso_px = np.hypot((hipx-shx)*W, (hipy-(lsy+rsy)/2)*H)
torso_med = np.nanmedian(torso_px)
stance = np.hypot((lax-rax)*W, (lay-ray)*H)

# pelvis tilt (roll) bounded, signed by landmark identity — valid any view as projected tilt;
# physically = frontal roll only when hip_sep is large (frontal/back view)
tilt = np.degrees(np.arcsin(np.clip(((rhy-lhy)*H)/np.maximum(hip_sep,1), -1, 1)))
tilt_s = sm(tilt, 5)
hipy_px_s = sm(hipy*H, 5)
diff_y = sm((lhy-rhy)*H, 5)   # L-R hip vertical difference, px

def seg_stats(a, b, name):
    sl = slice(a, b+1)
    hs = hip_sep[sl]
    print(f"\n== {name}: frames {a}-{b} ({a/fps:.2f}-{(b+1)/fps:.2f}s) hip_sep med {np.nanmedian(hs):.0f}px")
    # dominant rhythm in hip vertical difference + bounce
    for label, sig in [("hipY bounce", hipy_px_s), ("L-R hip diff", diff_y), ("pelvis tilt", tilt_s)]:
        x = sig[sl] - np.nanmean(sig[sl])
        fxx, pxx = welch(x, fs=fps, nperseg=min(64, len(x)))
        m = (fxx >= 0.5) & (fxx <= 4.5)
        if m.any():
            pk = fxx[m][np.argmax(pxx[m])]
            print(f"  {label}: dominant freq {pk:.2f} Hz")
    # bounce amplitude
    seg = hipy_px_s[sl]
    print(f"  hipY p5-p95 bounce: {np.nanpercentile(seg,95)-np.nanpercentile(seg,5):.1f}px = {(np.nanpercentile(seg,95)-np.nanpercentile(seg,5))/torso_med:.3f} torso")
    # sway
    swayh = sm((hipx-ankx)*W, 5)[sl]; sways = sm((shx-ankx)*W, 5)[sl]
    st = np.nanmedian(stance[sl])
    print(f"  stance med {st:.0f}px | hip sway p5-p95 {np.nanpercentile(swayh,95)-np.nanpercentile(swayh,5):.1f}px = {(np.nanpercentile(swayh,95)-np.nanpercentile(swayh,5))/torso_med:.3f} torso = {(np.nanpercentile(swayh,95)-np.nanpercentile(swayh,5))/st:.2f} stance")
    print(f"  shoulder sway p5-p95 {np.nanpercentile(sways,95)-np.nanpercentile(sways,5):.1f}px = {(np.nanpercentile(sways,95)-np.nanpercentile(sways,5))/torso_med:.3f} torso | hip/shoulder ratio {(np.nanpercentile(swayh,95)-np.nanpercentile(swayh,5))/max(1e-6,(np.nanpercentile(sways,95)-np.nanpercentile(sways,5))):.2f}")
    t = tilt_s[sl]
    print(f"  pelvis tilt p5 {np.nanpercentile(t,5):.1f} p95 {np.nanpercentile(t,95):.1f} range {np.nanpercentile(t,95)-np.nanpercentile(t,5):.1f} deg (extremes {np.nanmin(t):.1f}..{np.nanmax(t):.1f})")
    d = diff_y[sl]
    print(f"  L-R hip vert diff p5-p95: {np.nanpercentile(d,95)-np.nanpercentile(d,5):.1f}px (per-hip anti-phase amplitude ~{(np.nanpercentile(d,95)-np.nanpercentile(d,5))/2:.1f}px)")
    # weight-shift events = tilt extremes; bounce peak lag after tilt extreme
    pkmax, _ = find_peaks(t, distance=8, prominence=1.0)
    pkmin, _ = find_peaks(-t, distance=8, prominence=1.0)
    ev = sorted([a+p for p in pkmax] + [a+p for p in pkmin])
    print(f"  weight-shift events (tilt extremes): {len(ev)} -> step rate {len(ev)/((b-a)/fps):.2f}/s if each extreme=1 step")
    # bounce peaks: hip highest = minima of hipy_px
    bp, _ = find_peaks(-seg, distance=8, prominence=1.5)
    lags = []
    for p in bp:
        fa = a + p
        prev = [e for e in ev if e <= fa]
        if prev: lags.append((fa-prev[-1])/fps*1000)
    if lags: print(f"  hip-bounce peak lag after weight-shift: mean {np.mean(lags):.0f} ms, n={len(lags)}, ms={[round(x) for x in lags]}")
    # FFT phase L vs R hip at dominant freq of diff
    x = diff_y[sl] - np.nanmean(diff_y[sl])
    fxx, pxx = welch(x, fs=fps, nperseg=min(64, len(x)))
    m = (fxx >= 0.5) & (fxx <= 4.5); f0 = fxx[m][np.argmax(pxx[m])]
    n = np.arange(len(x)); ph = {}
    for nm, s_ in [("L", lhy[sl]), ("R", rhy[sl]), ("mid", hipy[sl])]:
        y = sm(s_*H, 3); y = y - np.nanmean(y)
        c = np.sum(y*np.exp(-2j*np.pi*f0*n/fps))
        ph[nm] = np.degrees(np.angle(c))
    print(f"  phase at {f0:.2f} Hz (deg): L {ph['L']:.0f}, R {ph['R']:.0f}, mid {ph['mid']:.0f} -> L-R separation {abs((ph['L']-ph['R']+180)%360-180):.0f} deg from anti-phase(180)")
    return {"f0": float(f0), "events": ev}

seg_stats(0, 187, "WHOLE CLIP")
front = seg_stats(36, 96, "FRONT-FACING WADDLE")
back = seg_stats(144, 187, "BACK 3/4 TURN")
prof = seg_stats(0, 35, "PROFILE (start)")

# whole-clip bounce/step counts via tilt extremes
t = tilt_s
pkmax, _ = find_peaks(t, distance=8, prominence=1.0)
pkmin, _ = find_peaks(-t, distance=8, prominence=1.0)
print(f"\nwhole-clip tilt extremes: {len(pkmax)+len(pkmin)} over {N/fps:.2f}s")

np.savez("/home/hatch/workspace/_glute-study-20261108/series2.npz",
         hipx=hipx, hipy=hipy, hipy_px_s=hipy_px_s, tilt_s=tilt_s, diff_y=diff_y,
         sway_hip=sm((hipx-ankx)*W,5), sway_sh=sm((shx-ankx)*W,5),
         lay=lay, ray=ray, hip_sep=hip_sep, torso_px=torso_px)
print("saved series2.npz; torso_med", round(float(torso_med),1))
