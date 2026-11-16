"""v9 offline verification (2): 3D forearm direction with OneEuro-smoothed z.
Checks:
1. Forearm 3D length constancy vs z scale (z*W vs z*H) — picks the scale.
2. 3D direction change/frame after OneEuro on z (snap window must be smooth).
3. Reconstructed wrist 2D (elbow + L_model * d, projected) vs tracked wrist.
Uses v333_pose_smooth.csv. W=540, H=960 (source frame size).
OneEuro copied from the pipeline's tracklib_v2 (same class, same defaults).
"""
import csv, math
import numpy as np

W, H = 540.0, 960.0
CSV = '/home/hatch/workspace/pond-boots-work/w1-smoothing/v333_pose_smooth.csv'
rows = list(csv.DictReader(open(CSV)))

class OneEuro:
    def __init__(self, min_cutoff=1.0, beta=0.0, d_cutoff=1.0):
        self.min_cutoff, self.beta, self.d_cutoff = min_cutoff, beta, d_cutoff
        self.x_prev, self.dx_prev, self.t_prev = None, 0.0, None
    def _alpha(self, cutoff, dt):
        tau = 1.0 / (2.0 * math.pi * cutoff)
        return 1.0 / (1.0 + tau / dt)
    def __call__(self, x, t):
        if self.t_prev is None:
            self.t_prev, self.x_prev = t, x
            return x
        dt = max(1e-6, t - self.t_prev)
        dx = (x - self.x_prev) / dt
        a_d = self._alpha(self.d_cutoff, dt)
        dx_hat = a_d * dx + (1 - a_d) * self.dx_prev
        cutoff = self.min_cutoff + self.beta * abs(dx_hat)
        a = self._alpha(cutoff, dt)
        x_hat = a * x + (1 - a) * self.x_prev
        self.x_prev, self.dx_prev, self.t_prev = x_hat, dx_hat, t
        return x_hat

def pt(r, name):
    return np.array([float(r[f'{name}_x']), float(r[f'{name}_y']), float(r[f'{name}_z'])])

# --- 1. z scale: 3D forearm length constancy ---
for side in ('l', 'r'):
    for zscale, zlabel in ((W, 'z*W(540)'), (H, 'z*H(960)')):
        lens = []
        for r in rows:
            w, e = pt(r, f'{side}_wrist'), pt(r, f'{side}_elbow')
            d = np.array([(w[0]-e[0])*W, (w[1]-e[1])*H, (w[2]-e[2])*zscale])
            lens.append(np.linalg.norm(d))
        lens = np.array(lens)
        print(f"{side} forearm 3D len {zlabel}: median {np.median(lens):.1f}px cv {lens.std()/lens.mean():.3f} "
              f"range {lens.min():.1f}..{lens.max():.1f}")

# --- 2/3. OneEuro on z, then 3D direction + wrist reconstruction ---
# OneEuro settings: z is the noisy channel; use a low min_cutoff (heavy) like
# the pipeline's wrist setting (0.4) and a modest beta.
for side in ('l', 'r'):
    # smooth z per joint
    f_wz = OneEuro(min_cutoff=0.4, beta=0.02)
    f_ez = OneEuro(min_cutoff=0.4, beta=0.02)
    dirs, wrec_err, dchg = [], [], []
    prev_d = None
    for i, r in enumerate(rows):
        t = i / 30.0
        wz = f_wz(float(r[f'{side}_wrist_z']), t)
        ez = f_ez(float(r[f'{side}_elbow_z']), t)
        w, e = pt(r, f'{side}_wrist'), pt(r, f'{side}_elbow')
        # world vector: X = dx_px, Y = -dz_px (toward camera), Z = -dy_px
        dvec = np.array([(w[0]-e[0])*W, -(wz-ez)*W, -(w[1]-e[1])*H])
        n = np.linalg.norm(dvec)
        d = dvec / n if n > 1e-9 else np.array([0.0, 0.0, 1.0])
        dirs.append(d)
        if prev_d is not None:
            c = np.clip(np.dot(d, prev_d), -1, 1)
            dchg.append(math.degrees(math.acos(c)))
        prev_d = d
    dchg = np.array(dchg)
    # median 3D length (from part 1, z*W) as L_model
    lens = []
    for r in rows:
        w, e = pt(r, f'{side}_wrist'), pt(r, f'{side}_elbow')
        dvec = np.array([(w[0]-e[0])*W, (w[1]-e[1])*H, (w[2]-e[2])*W])
        lens.append(np.linalg.norm(dvec))
    L = float(np.median(lens))
    # wrist reconstruction error (2D, normalized units): elbow + L*d projected
    errs = []
    for i, r in enumerate(rows):
        e = pt(r, f'{side}_elbow')
        w = pt(r, f'{side}_wrist')
        rec = np.array([e[0] + L*dirs[i][0]/W, e[1] + L*(-dirs[i][2])/H])
        errs.append(np.linalg.norm(rec - np.array([w[0], w[1]])))
    errs = np.array(errs)
    print(f"\n{side} forearm 3D-dir (z OneEuro 0.4/0.02): dchg max {dchg.max():.1f} p95 {np.percentile(dchg,95):.1f} med {np.median(dchg):.2f}")
    top = np.argsort(dchg)[-5:][::-1]
    print(f"   worst frames: {[(int(i+2), round(float(dchg[i]),1)) for i in top]}")
    win = dchg[16:21]  # f17->f22 steps
    print(f"   snap window dchg f17-22: {[round(float(v),1) for v in win]}")
    print(f"   wrist recon err (norm units): median {np.median(errs):.4f} p95 {np.percentile(errs,95):.4f} max {errs.max():.4f}  (0.01 = ~5px in 540w)")
    print(f"   wrist recon err f18-21: {[round(float(errs[i]),4) for i in range(17,21)]}")
