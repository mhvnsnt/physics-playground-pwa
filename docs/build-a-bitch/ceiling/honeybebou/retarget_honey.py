"""Honeybebou retarget + W5 cleanup — adapted from _adri-performance-20261108/track/retarget.py.
W5 mandatory order: (0) POP REPAIR first, (1) GAP FILL, (2) FILTER (One Euro),
(3) gains/retarget (no AMP — mapping.json gains only, primaries only).
One Euro implementation copied from W5 filters.py (Casiez et al. 2012);
SavGol smoothing via a small numpy polyfit implementation (no scipy in pose-venv).
Tongue: MediaPipe tongueOut reads 0.000 all clip — envelope comes from
measure_tongue.py (green segmentation): ext + lateral wiggle.
Hands: only 9/216 frames tracked (palms out of frame during the hook) — the
finger-hook drive reuses the landed W6 hook_hands clip; stated plainly in the
report, not re-tracked.
Run: pose-venv python retarget_honey.py
Outputs: drive.json (per-frame drive channels), metrics.json (before/after).
"""
import json
import numpy as np

BASE = '/home/hatch/workspace/_honeybebou-face-20261117'
MAP = json.load(open('/home/hatch/workspace/_adri-video-20261108/mapping.json'))
D = json.load(open(BASE + '/tracked.json'))
TG = json.load(open(BASE + '/tongue.json'))
CH = list(MAP['mapping'].keys())
fr = D['frames']
fps = float(D['fps'])
N = len(fr)
T = np.arange(N) / fps

# ---------------- One Euro (from W5 filters.py) ----------------
def _alpha(cutoff, fps):
    tau = 1.0 / (2.0 * np.pi * cutoff)
    return 1.0 / (1.0 + tau * fps)

class _OneEuroChannel:
    def __init__(self, fps, min_cutoff, beta, d_cutoff):
        self.fps, self.min_cutoff, self.beta, self.d_cutoff = fps, min_cutoff, beta, d_cutoff
        self.x_prev = None
        self.dx_prev = 0.0
    def __call__(self, x):
        if self.x_prev is None:
            self.x_prev = x
            return x
        dx = (x - self.x_prev) * self.fps
        a_d = _alpha(self.d_cutoff, self.fps)
        dx_hat = a_d * dx + (1 - a_d) * self.dx_prev
        cutoff = self.min_cutoff + self.beta * abs(dx_hat)
        a = _alpha(cutoff, self.fps)
        x_hat = a * x + (1 - a) * self.x_prev
        self.x_prev, self.dx_prev = x_hat, dx_hat
        return x_hat

def one_euro_1d(x, fps, min_cutoff=2.0, beta=0.10, d_cutoff=1.0):
    ch = _OneEuroChannel(fps, min_cutoff, beta, d_cutoff)
    return np.array([ch(float(v)) for v in x])

def savgol_1d(x, win=7, poly=3):
    """Zero-phase Savitzky-Golay via numpy polyfit (no scipy)."""
    x = np.asarray(x, float)
    if len(x) < win:
        return x.copy()
    half = win // 2
    t = np.arange(-half, half + 1, dtype=float)
    A = np.vander(t, poly + 1, increasing=True)
    coef = np.linalg.pinv(A)[0]  # smoothing coefficients (row 0 = value)
    xp = np.pad(x, half, mode='edge')
    return np.convolve(xp, coef[::-1], mode='valid')

# ---------------- raw channel matrix (NaN where face missing) ----------------
raw = {}
for ch in CH:
    raw[ch] = np.array([f.get('bs', {}).get(ch, np.nan) for f in fr], float)

# ---------------- (0) POP REPAIR — before any filter ----------------
# Teleport signature on a 0..1 channel: |dx| > 0.30 in one frame AND the value
# returns to within 0.10 of the pre-jump level within 6 frames. Repair with a
# linear bridge across the plateau. Genuine fast motion does not return.
pops = {}
for ch in CH:
    v = raw[ch].copy()
    n_repaired = 0
    i = 1
    while i < N - 1:
        if np.isnan(v[i - 1]) or np.isnan(v[i]):
            i += 1
            continue
        if abs(v[i] - v[i - 1]) > 0.30:
            base = v[i - 1]
            j = i
            while j < N and not np.isnan(v[j]) and abs(v[j] - base) > 0.10:
                j += 1
            if j < N and not np.isnan(v[j]) and (j - i) <= 6:
                # bridge i-1 .. j
                for k in range(i, j):
                    v[k] = base + (v[j] - base) * (k - (i - 1)) / (j - (i - 1))
                n_repaired += (j - i)
                i = j
                continue
        i += 1
    raw[ch] = v
    if n_repaired:
        pops[ch] = int(n_repaired)

# ---------------- (1) GAP FILL — interpolate missing-face frames ----------------
gaps = {}
for ch in CH:
    v = raw[ch].copy()
    idx = np.arange(N)
    ok = ~np.isnan(v)
    if ok.sum() == 0:
        raw[ch] = np.zeros(N)
        continue
    if (~ok).sum():
        gaps[ch] = int((~ok).sum())
    raw[ch] = np.interp(idx, idx[ok], v[ok])

# ---------------- (2) FILTER — One Euro per channel ----------------
GAIN = {'jawOpen': 1.30, 'mouthClose': 0.70, 'mouthPucker': 0.85, 'mouthFunnel': 0.85,
        'mouthStretchLeft': 1.05, 'mouthStretchRight': 1.05}
series = {}
jerk_before = {}
jerk_after = {}
for ch in CH:
    v = raw[ch].copy()
    jerk_before[ch] = float(np.sqrt(np.mean(np.diff(v, 3) ** 2))) if N > 4 else 0.0
    if ch.startswith('eyeBlink'):
        v = np.clip(v - 0.05, 0, None) * 1.30
    v = np.clip(v * GAIN.get(ch, 1.0), 0, 1)
    v = one_euro_1d(v, fps, min_cutoff=2.0, beta=0.10, d_cutoff=1.0)
    series[ch] = np.clip(v, 0, 1)
    jerk_after[ch] = float(np.sqrt(np.mean(np.diff(series[ch], 3) ** 2))) if N > 4 else 0.0

# ---------------- tongue envelope (green measurement) ----------------
tg = TG['frames']
green = np.array([r['green_px'] for r in tg], float)
ext_raw = np.array([r['ext_raw'] for r in tg], float)
cx = np.array([r['cx'] if r['cx'] is not None else np.nan for r in tg], float)
# presence: green > 500 px
presence = (green > 500).astype(float)
# extension: clip + One Euro; scale so the max observed ext maps to 1.0
ext = np.clip(ext_raw, 0, None)
mx = ext.max() if ext.max() > 0 else 1.0
ext = one_euro_1d(ext / mx, fps, min_cutoff=2.0, beta=0.10, d_cutoff=1.0)
ext = np.clip(ext, 0, 1)
# wiggle: lateral centroid, detrended (subtract slow trend), normalised
cx_f = cx.copy()
ok = ~np.isnan(cx_f)
cx_f = np.interp(np.arange(N), np.arange(N)[ok], cx_f[ok]) if ok.sum() > 1 else np.zeros(N)
trend = savgol_1d(cx_f, win=31, poly=2)
wig = cx_f - trend
wig_scale = np.percentile(np.abs(wig), 95) or 1.0
wiggle = np.clip(wig / wig_scale, -1, 1)
wiggle = one_euro_1d(wiggle, fps, min_cutoff=3.0, beta=0.15, d_cutoff=1.0)

# ---------------- head pose from transformation matrix ----------------
yaw = np.zeros(N); pitch = np.zeros(N); roll = np.zeros(N)
for i, f in enumerate(fr):
    if 'mat' not in f:
        continue
    A = np.array(f['mat']).reshape(4, 4)
    fwd = A[:3, 2]; right = A[:3, 0]
    yaw[i] = np.degrees(np.arctan2(fwd[0], fwd[2]))
    pitch[i] = np.degrees(np.arctan2(fwd[1], fwd[2]))
    roll[i] = np.degrees(np.arctan2(-right[1], right[0]))
# fill mat gaps by interpolation, then smooth
for arr in (yaw, pitch, roll):
    pass
yaw = np.interp(np.arange(N), np.arange(N), yaw)
pitch = np.interp(np.arange(N), np.arange(N), pitch)
roll = np.interp(np.arange(N), np.arange(N), roll)
yaw = one_euro_1d(yaw, fps, min_cutoff=1.5, beta=0.05, d_cutoff=1.0)
pitch = one_euro_1d(pitch, fps, min_cutoff=1.5, beta=0.05, d_cutoff=1.0)
roll = one_euro_1d(roll, fps, min_cutoff=1.5, beta=0.05, d_cutoff=1.0)

# ---------------- hands (pass-through: only 9 frames tracked) ----------------
hand_frames = [i for i, f in enumerate(fr) if f['hands']]
hands_out = []
for i in hand_frames:
    hands_out.append({'i': i, 'hands': fr[i]['hands']})

# ---------------- output ----------------
drive_frames = []
for i in range(N):
    drive_frames.append({
        'i': i, 't': round(float(T[i]), 4),
        'ch': {ch: round(float(series[ch][i]), 4) for ch in CH},
        'tongue': {'ext': round(float(ext[i]), 4), 'wiggle': round(float(wiggle[i]), 4),
                   'green_px': int(green[i]), 'present': bool(presence[i])},
        'head': {'yaw': round(float(yaw[i]), 3), 'pitch': round(float(pitch[i]), 3), 'roll': round(float(roll[i]), 3)},
    })
json.dump({'fps': fps, 'count': N, 'channels': CH,
           'mapping': 'mapping.json (ARKit-52 -> Adri bones, 47 mapped / 4 candidate / 1 unmapped)',
           'tongue_source': 'green segmentation (measure_tongue.py); MediaPipe tongueOut reads 0.000 all clip',
           'hands_note': 'only 9/216 frames tracked; hook drive reuses landed W6 hook_hands clip',
           'frames': drive_frames, 'hands_tracked': hands_out},
          open(BASE + '/drive.json', 'w'))

# amplitude retention (p5-p95 range, cleaned vs raw-gapfilled)
def amp(v):
    return float(np.percentile(v, 95) - np.percentile(v, 5))
ret = {}
for ch in CH:
    a0, a1 = amp(raw[ch]), amp(series[ch])
    ret[ch] = round(a1 / a0, 3) if a0 > 1e-6 else 1.0
metrics = {
    'fps': fps, 'frames': N,
    'face_tracked': int(sum(1 for f in fr if 'bs' in f)),
    'pops_repaired': pops,
    'gaps_bridged_frames_per_channel': int(sum(1 for f in fr if 'bs' not in f)),
    'jerk_rms_before': {k: round(v, 4) for k, v in jerk_before.items()},
    'jerk_rms_after': {k: round(v, 4) for k, v in jerk_after.items()},
    'amplitude_retention': ret,
    'tongue': {'green_present_frames': int(presence.sum()),
               'ext_max_raw': round(float(mx), 3),
               'ext_peak_frame': int(np.argmax(ext)),
               'wiggle_p95': round(float(np.percentile(np.abs(wiggle), 95)), 3)},
    'head_deg': {'yaw_range': [round(float(yaw.min()), 1), round(float(yaw.max()), 1)],
                 'pitch_range': [round(float(pitch.min()), 1), round(float(pitch.max()), 1)],
                 'roll_range': [round(float(roll.min()), 1), round(float(roll.max()), 1)]},
    'hands_tracked_frames': hand_frames,
}
json.dump(metrics, open(BASE + '/metrics.json', 'w'), indent=1)
print('DRIVE DONE frames', N)
print('pops repaired:', pops if pops else 'none')
print('gaps bridged (face-missing frames):', metrics['gaps_bridged_frames_per_channel'])
print('tongue present frames:', metrics['tongue']['green_present_frames'], 'ext peak @f', metrics['tongue']['ext_peak_frame'])
print('jawOpen peak:', round(float(series['jawOpen'].max()), 3), '@f', int(np.argmax(series['jawOpen'])))
print('stretch L/R peak:', round(float(series['mouthStretchLeft'].max()), 3), '/', round(float(series['mouthStretchRight'].max()), 3))
print('hands tracked frames:', hand_frames)
