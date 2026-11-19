#!/usr/bin/env python3
"""Gait-cycle measurements from landmarks.json. All image coords normalized 0..1 (y down)."""
import json, math
import numpy as np

D = json.load(open("/home/hatch/workspace/_glute-study-20261108/landmarks.json"))
fps = D["fps"]; W, H = D["width"], D["height"]
frames = [f for f in D["frames"] if "landmarks" in f]
N = len(frames)
print(f"frames with pose: {N} fps={fps:.2f}")

def series(idx, coord="y", world=False):
    out = np.full(len(D["frames"]), np.nan)
    for i, f in enumerate(D["frames"]):
        key = "world" if world else "landmarks"
        if key in f:
            out[i] = f[key][idx][coord]
    return out

def smooth(a, w=5):
    if w <= 1: return a.copy()
    k = np.ones(w) / w
    b = a.copy()
    # nan-aware simple smoothing via interpolation first
    nans = np.isnan(b)
    if nans.any():
        b[nans] = np.interp(np.flatnonzero(nans), np.flatnonzero(~nans), b[~nans])
    return np.convolve(b, k, mode="same")

# indices: 11/12 shoulders, 23/24 hips, 25/26 knees, 27/28 ankles, 31/32 foot index
lhx, lhy = series(23, "x"), series(23, "y")
rhx, rhy = series(24, "x"), series(24, "y")
lsx, lsy = series(11, "x"), series(11, "y")
rsx, rsy = series(12, "x"), series(12, "y")
lax, lay = series(27, "x"), series(27, "y")
rax, ray = series(28, "x"), series(28, "y")
lfy = series(31, "y"); rfy = series(32, "y")

hipx = (lhx + rhx) / 2; hipy = (lhy + rhy) / 2
shx = (lsx + rsx) / 2; shy = (lsy + rsy) / 2
ankx = (lax + rax) / 2
torso = np.hypot(hipx - shx, (hipy - shy) * (W / H))  # aspect-corrected torso length (x in width units)
torso_med = np.nanmedian(np.hypot((hipx - shx) * W, (hipy - shy) * H))  # px
print(f"torso length median: {torso_med:.0f} px")

# stance width (ankle separation, px, aspect corrected)
stance_px = np.hypot((lax - rax) * W, (lay - ray) * H)
hip_sep_px = np.hypot((lhx - rhx) * W, (lhy - rhy) * H)

# --- gait activity: ankle vertical motion energy (rolling std of foot-index y)
foot_motion = np.nanstd(np.vstack([smooth(lfy, 3), smooth(rfy, 3)]), axis=0)
act = smooth(np.abs(np.gradient(smooth(lfy, 3))) + np.abs(np.gradient(smooth(rfy, 3))), 9)
thr = np.nanpercentile(act, 55)
active = act > thr
# find longest active runs
runs = []
i = 0
idxs = np.arange(len(act))
while i < len(act):
    if active[i]:
        j = i
        while j < len(act) and active[j]: j += 1
        if j - i >= 15: runs.append((i, j - 1))
        i = j
    else: i += 1
print("active gait runs (frames):", runs, " t:", [(round(a/fps,2), round(b/fps,2)) for a,b in runs])

# --- footfall events: local maxima of ankle y (foot lowest in image = contact) within active runs
from scipy.signal import find_peaks
def footfalls(ank_y, runs):
    ev = []
    y = smooth(ank_y, 3)
    for a, b in runs:
        seg = y[a:b+1]
        pk, _ = find_peaks(seg, distance=8, prominence=0.004)
        ev += [a + int(p) for p in pk]
    return sorted(ev)
try:
    lf = footfalls(lfy, runs); rf = footfalls(rfy, runs)
except Exception as e:
    lf, rf = [], []
    print("scipy missing, fallback", e)
allf = sorted(lf + rf)
print(f"footfalls L:{len(lf)} R:{len(rf)} total:{len(allf)}")
if len(allf) > 2:
    steps = np.diff(allf) / fps
    steps = steps[(steps > 0.2) & (steps < 1.2)]
    print(f"step interval: mean {steps.mean():.3f}s median {np.median(steps):.3f}s -> cadence {60/steps.mean():.0f} steps/min, step freq {1/steps.mean():.2f} Hz, stride freq {1/(2*steps.mean()):.2f} Hz")

# --- vertical bounce: hip midpoint y (smoothed), in px and torso units
hipy_px = hipy * H
hipy_s = smooth(hipy_px, 5)
if runs:
    a0, b0 = runs[0][0], runs[-1][1]
    seg = hipy_s[a0:b0+1]
    p2p = np.nanpercentile(seg, 95) - np.nanpercentile(seg, 5)
    print(f"hip vertical bounce (active window, p5-p95): {p2p:.1f} px = {p2p/torso_med:.3f} torso lengths")
    pk, _ = find_peaks(-seg, distance=8, prominence=2)
    tr, _ = find_peaks(seg, distance=8, prominence=2)
    print(f"bounce peaks (hip highest): {len(pk)}, troughs: {len(tr)} over {(b0-a0)/fps:.2f}s -> bounce freq {(len(pk))/((b0-a0)/fps):.2f} Hz")
    # phase lag: hip-highest peak vs nearest preceding footfall
    lags = []
    for p in pk:
        f_abs = a0 + p
        prev = [x for x in allf if x <= f_abs]
        if prev:
            lags.append((f_abs - prev[-1]) / fps)
    if lags:
        print(f"hip-bounce peak lag after footfall: mean {np.mean(lags)*1000:.0f} ms (n={len(lags)}), values ms: {[round(x*1000) for x in lags]}")

# --- lateral sway: hip midpoint x relative to ankle midpoint x (removes body translation), px + stance/torso units
sway_hip_px = smooth((hipx - ankx) * W, 5)
sway_sh_px = smooth((shx - ankx) * W, 5)
if runs:
    a0, b0 = runs[0][0], runs[-1][1]
    hs = sway_hip_px[a0:b0+1]; ss = sway_sh_px[a0:b0+1]
    stance_med = np.nanmedian(stance_px[a0:b0+1])
    print(f"stance width median (active): {stance_med:.0f} px")
    print(f"hip lateral sway p5-p95: {np.nanpercentile(hs,95)-np.nanpercentile(hs,5):.1f} px = {(np.nanpercentile(hs,95)-np.nanpercentile(hs,5))/torso_med:.3f} torso, = {(np.nanpercentile(hs,95)-np.nanpercentile(hs,5))/stance_med:.2f} stance widths")
    print(f"shoulder lateral sway p5-p95: {np.nanpercentile(ss,95)-np.nanpercentile(ss,5):.1f} px = {(np.nanpercentile(ss,95)-np.nanpercentile(ss,5))/torso_med:.3f} torso")
    print(f"hip/shoulder sway ratio: {(np.nanpercentile(hs,95)-np.nanpercentile(hs,5))/max(1e-6,(np.nanpercentile(ss,95)-np.nanpercentile(ss,5))):.2f}")

# --- pelvis roll (image): only where projected hip separation is large (frontal/back-ish)
roll_img = np.degrees(np.arctan2((rhy - lhy) * H, (rhx - lhx) * W))
valid = hip_sep_px > 0.45 * np.nanpercentile(hip_sep_px, 90)
if valid.sum() > 10:
    r = roll_img[valid]
    print(f"pelvis roll image-plane (valid {valid.sum()} frames): p5 {np.nanpercentile(r,5):.1f} deg, p95 {np.nanpercentile(r,95):.1f} deg, range p5-p95 {np.nanpercentile(r,95)-np.nanpercentile(r,5):.1f} deg, min {np.nanmin(r):.1f} max {np.nanmax(r):.1f}")

# --- pelvis roll (world landmarks, meters): roll from inter-hip vector vertical component
wlx, wly, wlz = series(23, "x", True), series(23, "y", True), series(23, "z", True)
wrx, wry, wrz = series(24, "x", True), series(24, "y", True), series(24, "z", True)
dx, dy, dz = wrx - wlx, wry - wly, wrz - wlz
hipw = np.sqrt(dx**2 + dy**2 + dz**2)
roll_w = np.degrees(np.arcsin(np.clip(dy / hipw, -1, 1)))
yaw_w = np.degrees(np.arctan2(dz, dx))
if runs:
    a0, b0 = runs[0][0], runs[-1][1]
    r = smooth(roll_w, 5)[a0:b0+1]
    print(f"pelvis roll world (active): p5 {np.nanpercentile(r,5):.1f}, p95 {np.nanpercentile(r,95):.1f}, p5-p95 range {np.nanpercentile(r,95)-np.nanpercentile(r,5):.1f} deg, min {np.nanmin(r):.1f} max {np.nanmax(r):.1f}")
    print(f"inter-hip world width median: {np.nanmedian(hipw):.3f} m")
    yw = np.unwrap(np.radians(smooth(yaw_w, 5)))
    print(f"pelvis yaw total travel (active): {np.degrees(yw.max()-yw.min()):.0f} deg")

# --- L/R hip vertical phase offset: cross-correlation of lhy vs rhy (valid frontal frames preferred, else all active)
if runs:
    a0, b0 = runs[0][0], runs[-1][1]
    a = smooth(lhy, 5)[a0:b0+1]; b = smooth(rhy, 5)[a0:b0+1]
    a = a - np.nanmean(a); b = b - np.nanmean(b)
    corr = np.correlate(a, b, mode="full")
    lags_arr = np.arange(-len(a) + 1, len(a))
    # restrict to plausible lags +-1s
    m = np.abs(lags_arr) <= int(fps)
    k = np.argmax(corr[m]); lag = lags_arr[m][k]
    print(f"L/R hip-y cross-corr best lag: {lag} frames = {lag/fps*1000:.0f} ms (positive = R lags L)")
    # amplitude of each hip's vertical oscillation
    print(f"L hip vert p5-p95: {(np.nanpercentile(a,95)-np.nanpercentile(a,5))*H:.1f} px; R hip: {(np.nanpercentile(b,95)-np.nanpercentile(b,5))*H:.1f} px; hip-mid: {(np.nanpercentile(smooth(hipy,5)[a0:b0+1],95)-np.nanpercentile(smooth(hipy,5)[a0:b0+1],5))*H:.1f} px")

np.savez("/home/hatch/workspace/_glute-study-20261108/series.npz",
         hipx=hipx, hipy=hipy, shx=shx, shy=shy, lax=lax, lay=lay, rax=rax, ray=ray,
         lhy=lhy, rhy=rhy, lfy=lfy, rfy=rfy, roll_w=roll_w, yaw_w=yaw_w,
         sway_hip_px=sway_hip_px, sway_sh_px=sway_sh_px, hipy_px=hipy_px,
         footfalls_l=np.array(lf), footfalls_r=np.array(rf), runs=np.array(runs))
print("saved series.npz")
