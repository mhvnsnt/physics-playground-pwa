"""Fix the two retarget defects the render lane's own-eyes gate found
(RENDER-REPORT.md, 2026-11-17 ~23:22 EST):

DEFECT 1 — MOUTH GAPE FAIL f0-155. MediaPipe jawOpen reads ~0.00-0.14 through
the hook beat (the gape is finger-pull, not jaw drop; ARKit-52 has no channel
for it). The lip landmarks 13/14 COLLAPSE when the tongue is out (they land
on the tongue, 0-6 px apart at f12/f108/f144 while the mouth is wide open),
so landmark lip height is unusable. Fix: re-derive jawOpen as a composite of
MEASURED mouth-open evidence, per frame:
  width_n = (mouth width 61<->291 - final-pose baseline) / (max - baseline)
  tongue_n = green_px / 130000 (tongue visible <=> mouth open)
  jaw_n   = MediaPipe jawOpen (gained, as before)
  gape = max(width_n, tongue_n, jaw_n), One Euro smoothed.
The original MediaPipe jawOpen is kept as jawOpen_mp for the record.
This is a DATA fix (clip.json swap only) — the harness's jaw driver is
unchanged; jawOpen still rotates lowerJaw by jawRad.

DEFECT 2 — HEAD PITCH FAIL after f162. The transformation matrix itself
reports pitch -17..-22 deg from f156 onward (raw matrix, verified), while the
frames (f180, f215) show the head UPRIGHT. The matrix is unreliable in the
release phase (hands leaving the frame). Fix: pop repair on yaw/pitch/roll
(same teleport rule as the blendshape channels), then a sustained-step repair:
a pitch step > 10 deg that persists > 30 frames is treated as a tracking
failure and bridged from the last reliable pitch (+5 deg @f155) to 0 deg
upright at the end (verified on the f180/f215 frames). Recorded in metrics.

Run: pose-venv python fix_drive.py
Outputs: drive-v1.json (v1 preserved), drive.json (v2), metrics_fix.json.
"""
import json
import numpy as np

BASE = '/home/hatch/workspace/_honeybebou-face-20261117'
W, H = 1440, 2560
N = 216
fps = 30.0

T = json.load(open(BASE + '/tracked.json'))['frames']
TG = json.load(open(BASE + '/tongue.json'))['frames']
D1 = json.load(open(BASE + '/drive-v1.json'))  # true v1 (preserved on first run)
CH = D1['channels']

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

def pop_repair_1d(v, thresh, max_plateau=6, retol=0.10):
    """Teleport repair: a jump > thresh that returns within max_plateau frames
    gets bridged. Returns (fixed, n_repaired)."""
    v = v.copy()
    n = 0
    i = 1
    while i < len(v) - 1:
        if np.isnan(v[i - 1]) or np.isnan(v[i]):
            i += 1
            continue
        if abs(v[i] - v[i - 1]) > thresh:
            base = v[i - 1]
            j = i
            while j < len(v) and not np.isnan(v[j]) and abs(v[j] - base) > retol:
                j += 1
            if j < len(v) and not np.isnan(v[j]) and (j - i) <= max_plateau:
                for k in range(i, j):
                    v[k] = base + (v[j] - base) * (k - (i - 1)) / (j - (i - 1))
                n += (j - i)
                i = j
                continue
        i += 1
    return v, n

# ================= DEFECT 1 — gape composite =================
def lm_d(f, a, b):
    if 'flm' not in f:
        return np.nan
    pa = np.array(f['flm'][a][:2]) * [W, H]
    pb = np.array(f['flm'][b][:2]) * [W, H]
    return float(np.linalg.norm(pa - pb))

mw = np.array([lm_d(f, 61, 291) for f in T])
# gap-fill width across face-missing frames, then smooth
idx = np.arange(N)
ok = ~np.isnan(mw)
mw_f = np.interp(idx, idx[ok], mw[ok])
mw_f = one_euro_1d(mw_f, fps, min_cutoff=2.0, beta=0.10, d_cutoff=1.0)
baseline = float(np.nanmedian(mw[180:216]))   # final pose = mouth closed
wmax = float(np.nanmax(mw))
width_n = np.clip((mw_f - baseline) / (wmax - baseline), 0, 1)

green = np.array([r['green_px'] for r in TG], float)
tongue_n = np.clip(green / 130000.0, 0, 1)
tongue_n = one_euro_1d(tongue_n, fps, min_cutoff=2.0, beta=0.10, d_cutoff=1.0)

jaw_mp = np.array([f['ch']['jawOpen'] for f in D1['frames']])
gape = np.maximum(np.maximum(width_n, tongue_n), jaw_mp)
gape = one_euro_1d(gape, fps, min_cutoff=2.0, beta=0.10, d_cutoff=1.0)
gape = np.clip(gape, 0, 1)

# ================= DEFECT 2 — head pitch =================
def mat_angles(f):
    if 'mat' not in f:
        return (np.nan, np.nan, np.nan)
    A = np.array(f['mat']).reshape(4, 4)
    fwd = A[:3, 2]; right = A[:3, 0]
    return (float(np.degrees(np.arctan2(fwd[0], fwd[2]))),
            float(np.degrees(np.arctan2(fwd[1], fwd[2]))),
            float(np.degrees(np.arctan2(-right[1], right[0]))))

yaw = np.array([mat_angles(f)[0] for f in T])
pitch = np.array([mat_angles(f)[1] for f in T])
roll = np.array([mat_angles(f)[2] for f in T])

# pop repair first (same rule as the blendshape channels, deg thresholds)
yaw, ny = pop_repair_1d(yaw, 8.0)
pitch, npop = pop_repair_1d(pitch, 8.0)
roll, nr = pop_repair_1d(roll, 8.0)

# sustained-step repair on pitch: the artifact is a fast RAMP (2-5 deg/frame over
# ~10 frames), not a single-frame step — detect it as a level change: the first
# frame where pitch drops below -10 deg AND the next 30 frames stay below -10
# while the previous 30 frames averaged above -5. Bridge from the last frame
# where pitch was still > 0 (before the ramp) to 0 deg upright at the end
# (0 deg = upright, verified on the f180/f215 frames).
step_repaired = None
for i in range(30, N - 30):
    if np.isnan(pitch[i]) or np.isnan(pitch[i - 1]):
        continue
    if pitch[i] < -10.0 and float(np.nanmean(pitch[i:i + 30])) < -10.0 \
            and float(np.nanmean(pitch[max(0, i - 30):i])) > -5.0:
        # walk back to the last frame where pitch was still > 0
        j = i
        while j > 0 and not (pitch[j] > 0.0):
            j -= 1
        last_good = pitch[j]
        for k in range(j + 1, N):
            pitch[k] = last_good + (0.0 - last_good) * (k - j) / (N - 1 - j)
        step_repaired = {'at_frame': int(i), 'bridge_from_frame': int(j),
                         'from_deg': round(float(last_good), 1), 'to_deg': 0.0}
        break

# gap-fill + smooth
for arr_name in ('yaw', 'pitch', 'roll'):
    arr = locals()[arr_name]
    okm = ~np.isnan(arr)
    arr = np.interp(idx, idx[okm], arr[okm])
    arr = one_euro_1d(arr, fps, min_cutoff=1.5, beta=0.05, d_cutoff=1.0)
    locals()[arr_name] = arr

# ================= write drive v2 =================
# drive-v1.json is already preserved (first run copied drive.json -> drive-v1.json);
# re-runs read v1 and regenerate v2, never overwriting the true v1.
frames2 = []
for i in range(N):
    f1 = D1['frames'][i]
    ch = dict(f1['ch'])
    ch['jawOpen_mp'] = ch['jawOpen']          # original MediaPipe jawOpen, for the record
    ch['jawOpen'] = round(float(gape[i]), 4)  # composite gape
    frames2.append({
        'i': i, 't': f1['t'], 'ch': ch,
        'tongue': f1['tongue'],
        'head': {'yaw': round(float(yaw[i]), 3), 'pitch': round(float(pitch[i]), 3),
                 'roll': round(float(roll[i]), 3)},
    })
json.dump({'fps': fps, 'count': N, 'channels': CH,
           'mapping': D1['mapping'],
           'tongue_source': D1['tongue_source'],
           'hands_note': D1['hands_note'],
           'version': 'v2 (2026-11-17 ~23:30 EST): jawOpen re-derived as composite gape '
                      '(max of mouth-width 61<->291, tongue green presence, MediaPipe jawOpen); '
                      'head pitch sustained-step repaired (matrix -17..-22 deg artifact f156+ bridged to upright 0 deg)',
           'frames': frames2, 'hands_tracked': D1['hands_tracked']},
          open(BASE + '/drive.json', 'w'))

metrics_fix = {
    'defect1_gape': {
        'mouth_width_baseline_px': round(baseline, 1), 'mouth_width_max_px': round(wmax, 1),
        'width_n_peak': round(float(width_n.max()), 3), 'width_n_peak_frame': int(np.argmax(width_n)),
        'tongue_n_peak': round(float(tongue_n.max()), 3),
        'jawOpen_mp_peak_beat_f0_155': round(float(jaw_mp[:156].max()), 3),
        'gape_peak': round(float(gape.max()), 3), 'gape_peak_frame': int(np.argmax(gape)),
        'gape_f0_60_mean': round(float(gape[:60].mean()), 3),
        'gape_f60_72_mean': round(float(gape[60:73].mean()), 3),
        'gape_f108_143_mean': round(float(gape[108:144].mean()), 3),
        'gape_f180_215_mean': round(float(gape[180:216].mean()), 3),
    },
    'defect2_head_pitch': {
        'pops_repaired': {'yaw': int(ny), 'pitch': int(npop), 'roll': int(nr)},
        'sustained_step': step_repaired,
        'pitch_v2_range': [round(float(pitch.min()), 1), round(float(pitch.max()), 1)],
        'pitch_v2_f180_215_mean': round(float(pitch[180:216].mean()), 1),
    },
}
json.dump(metrics_fix, open(BASE + '/metrics_fix.json', 'w'), indent=1)
print('FIX DONE')
print('gape peak', metrics_fix['defect1_gape']['gape_peak'], '@f', metrics_fix['defect1_gape']['gape_peak_frame'])
print('gape means: f0-60', metrics_fix['defect1_gape']['gape_f0_60_mean'],
      '| f60-72', metrics_fix['defect1_gape']['gape_f60_72_mean'],
      '| f108-143', metrics_fix['defect1_gape']['gape_f108_143_mean'],
      '| f180-215', metrics_fix['defect1_gape']['gape_f180_215_mean'])
print('pitch step repair:', step_repaired)
print('pitch v2 f180-215 mean:', metrics_fix['defect2_head_pitch']['pitch_v2_f180_215_mean'])
