#!/usr/bin/env python3
"""Temporal filter stage — three interchangeable smoothers, one interface.

- One Euro filter (Casiez, Roussel & Vogel 2012): adaptive low-pass whose
  cutoff rises with signal speed, so it kills standing jitter without
  lagging fast real motion. The game/VR industry standard for tracked
  input; our default for live signals.
- Savitzky-Golay (scipy): polynomial least-squares smoothing; zero-phase
  (filtfilt-style forward-backward via savgol on the whole window) so it
  never shifts timing. Good offline default.
- Smoothing spline (scipy UnivariateSpline per channel): a global fit —
  the whole trajectory is one smooth curve, the strongest anti-jitter
  statement of the three; the smoothing factor is set from the measured
  noise floor so it is data-driven, not hand-tuned.

All take (T, D) float arrays and return (T, D).
"""
import numpy as np
from scipy.signal import savgol_filter
from scipy.interpolate import UnivariateSpline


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


def one_euro(x, fps, min_cutoff=1.5, beta=0.08, d_cutoff=1.0):
    x = np.asarray(x, dtype=float)
    chans = [_OneEuroChannel(fps, min_cutoff, beta, d_cutoff) for _ in range(x.shape[1])]
    return np.array([[chans[d](v) for d, v in enumerate(frame)] for frame in x])


def _smoothstep(n):
    """smoothstep weights, 0 -> 1 over n steps."""
    t = np.linspace(0.0, 1.0, n + 2)[1:-1]
    return t * t * (3 - 2 * t)


def filter_plant_aware(x, fps, plant, method="savgol", profile="limb", ramp=3):
    """Contact-aware filter for a position signal with plant flags.

    Fuses filtering and foot-locking into one stage, because separating
    them is what caused the LAFAN1 skate blowup (measured 2026-11-16):
    One Euro filtered across a plant boundary lags heel-strike by 5-6
    cm and keeps the ankle moving at 0.35-0.54 m/s for the first ~5
    planted frames (filter-only skate 0.045 -> 0.165 m/s), and SavGol's
    symmetric window averages swing into the plant edges (waddle skate
    0.0 -> 0.155 m/s). A post-hoc lock cannot fix either — its ramps
    drag the ankle across the same offset and skate comes out worse
    than raw (0.23 m/s). The fix is to never let the filter see a
    plant boundary at all:

    - maximal non-plant runs ("swings") are filtered INDEPENDENTLY —
      the filter restarts at each swing, so no swing velocity leaks
      into a plant and no plant is averaged into a swing;
    - planted frames are set to the run's anchor = the MEDIAN of the
      raw positions in that run. A planted foot does not translate;
      the wander inside a plant is tracker noise, and the median is
      measured, not invented. Skate inside a pinned plant is 0 by
      construction, which is the foot lock's entire premise — applied
      at the filter stage, where there is no smear left to ramp away.

    method: "savgol" (default, zero-phase) or "one_euro" (per-segment
    restart; x_prev initialises to the first value, so no startup
    transient). Swing runs shorter than the SavGol window fall back
    to One Euro. No plant flags at all (all False) -> plain filter of
    the whole signal; all planted -> all anchors.

    A landing/takeoff ramp (default 3 frames) blends the swing frames
    immediately before a plant run toward the anchor and the swing
    frames immediately after it away from the anchor (smoothstep
    weights). Without the ramp the switch from the last filtered swing
    value to the anchor is a 1-frame step — the step reads as a huge
    jerk spike (measured: LAFAN1 ankle jerk 96 -> 212 with no ramp).
    The ramp lives on the SWING side, where the motion is real and
    smooth (the foot decelerates into the plant); the plant itself
    stays exactly the anchor, so skate stays 0.

    Returns (filtered, anchors) where anchors is a list of
    [start, end, [x, y, z]] per plant run.
    """
    x = np.asarray(x, dtype=float)
    plant = [bool(p) for p in plant]
    out = x.copy()
    anchors = []
    n = len(x)
    i = 0
    while i < n:
        if plant[i]:
            s = i
            while i < n and plant[i]:
                i += 1
            e = i
            anchor = np.median(x[s:e], axis=0)
            out[s:e] = anchor[None, :]
            anchors.append([int(s), int(e), [float(v) for v in anchor]])
        else:
            s = i
            while i < n and not plant[i]:
                i += 1
            e = i
            seg = x[s:e]
            if method == "one_euro":
                out[s:e] = one_euro_profile(seg, fps, profile)
            else:
                w = max(3 + 2, int(round(0.23 * fps)) | 1)
                if len(seg) > w:
                    out[s:e] = savgol(seg, fps)
                else:
                    out[s:e] = one_euro_profile(seg, fps, profile)
    # Landing / takeoff ramps on the swing side of every plant run:
    # blend the ramp swing frames before the run toward the anchor and
    # the ramp swing frames after it away from the anchor, so the
    # switch is a smooth 3-frame arrival, not a 1-frame step.
    for s, e, anchor in anchors:
        a = np.asarray(anchor, dtype=float)
        r = min(ramp, s, n - e)
        if r > 0:
            w_in = _smoothstep(r)[:, None]        # 0 -> 1 into the plant
            out[s - r:s] = out[s - r:s] * (1 - w_in) + a[None, :] * w_in
            w_out = _smoothstep(r)[::-1][:, None]  # 1 -> 0 out of it
            out[e:e + r] = out[e:e + r] * (1 - w_out) + a[None, :] * w_out
    return out, anchors


def savgol(x, fps, window_s=0.23, poly=3):
    x = np.asarray(x, dtype=float)
    w = max(poly + 2, int(round(window_s * fps)) | 1)  # odd window
    if len(x) <= w:
        return x.copy()
    return savgol_filter(x, w, poly, axis=0)


def spline_fit(x, fps, noise_std):
    """Global smoothing-spline fit; s set from the measured noise floor."""
    x = np.asarray(x, dtype=float)
    t = np.arange(len(x)) / fps
    s = len(x) * (noise_std ** 2)
    out = np.empty_like(x)
    for d in range(x.shape[1]):
        spl = UnivariateSpline(t, x[:, d], s=s, k=3)
        out[:, d] = spl(t)
    return out


def estimate_noise_std(x):
    """Noise floor from the median absolute second difference (robust)."""
    d2 = np.diff(np.asarray(x, dtype=float), n=2, axis=0)
    return float(np.median(np.abs(d2)) / 0.954 / np.sqrt(6.0))


# ---------------------------------------------------------------------------
# Per-joint One Euro tuning (W5 / R4 §5 stage 2).
#
# One set of (min_cutoff, beta) does NOT fit every joint. The waddle proof
# measured the cost of a single global setting: ankle-lift height retention
# only 0.26 (L) / 0.56 (R) — brief shuffle lifts sit exactly where
# gap-bridging + filtering bite, and a global filter eats them. The fix is
# per-joint profiles, chosen by what the joint does:
#   slow   — head / spine / pelvis: heavy smoothing, they never move fast.
#   limb   — arms / legs / root: the shipped default (1.5 / 0.08).
#   wrist  — wrists move fast and far; a higher cutoff + beta keeps the
#            filter open during real swings instead of lagging them.
#   finger — fingers move SMALL. Over-filtering eats small-amplitude
#            finger motion the same way the global filter ate ankle lifts
#            (the 0.26 retention tripwire). Gentlest effective smoothing:
#            high min_cutoff so the filter barely bites at low speed, high
#            beta so it opens fully the moment the finger actually moves.
#   ankle_height — the Y channel of an ankle ONLY: gentler than the
#            horizontal channels so brief lift peaks survive. Used by
#            filter_with_lift_guard below.
# Tune by the Casiez two-stage rule (beta = 0, lower min_cutoff until
# still-jitter is acceptable; then raise beta until fast-motion lag is
# acceptable) — per profile, per clip family, measured, never guessed.
# ---------------------------------------------------------------------------
JOINT_PROFILES = {
    "slow": {"min_cutoff": 1.0, "beta": 0.05, "d_cutoff": 1.0},
    "limb": {"min_cutoff": 1.5, "beta": 0.08, "d_cutoff": 1.0},
    "wrist": {"min_cutoff": 2.0, "beta": 0.12, "d_cutoff": 1.0},
    "finger": {"min_cutoff": 2.5, "beta": 0.15, "d_cutoff": 1.0},
    "ankle_height": {"min_cutoff": 2.5, "beta": 0.10, "d_cutoff": 1.0},
}

# Body-solve signal -> profile. Directions (ua/fa/hd) are arm signals:
# upper-arm / forearm use "limb", hand direction uses "wrist".
SIGNAL_PROFILES = {
    "root": "limb", "ankL": "limb", "ankR": "limb",
    "kneeL": "limb", "kneeR": "limb",
    "uaL": "limb", "uaR": "limb", "faL": "limb", "faR": "limb",
    "hdL": "wrist", "hdR": "wrist",
    "pelvis": "slow", "chest": "slow", "head": "slow",
}


def one_euro_profile(x, fps, profile="limb"):
    """One Euro with a named per-joint profile (see JOINT_PROFILES)."""
    if profile not in JOINT_PROFILES:
        raise ValueError(f"unknown One Euro profile {profile!r}; "
                         f"known: {sorted(JOINT_PROFILES)}")
    return one_euro(x, fps, **JOINT_PROFILES[profile])


def one_euro_per_channel(x, fps, profiles):
    """One Euro with a per-column profile list (len == x.shape[1]).

    Used for ankle positions: horizontal channels use "limb", the height
    (Y) channel uses "ankle_height" so lift peaks survive filtering.
    """
    x = np.asarray(x, dtype=float)
    if len(profiles) != x.shape[1]:
        raise ValueError("profiles must name one profile per channel")
    out = np.empty_like(x)
    for d, prof in enumerate(profiles):
        out[:, d] = one_euro_profile(x[:, [d]], fps, prof)[:, 0]
    return out


def lift_retention(before_xyz, after_xyz):
    """p5-p95 height (Y) retention of an ankle signal, before -> after.

    The waddle proof's known tripwire: 0.26 (L) / 0.56 (R) with a global
    filter. Anything under 0.50 means the filter is eating real lifts
    and the gentler ankle_height pass must run instead.
    """
    b = np.asarray(before_xyz, dtype=float)[:, 1]
    a = np.asarray(after_xyz, dtype=float)[:, 1]
    rb = np.percentile(b, 95) - np.percentile(b, 5)
    ra = np.percentile(a, 95) - np.percentile(a, 5)
    return float(ra / rb) if rb > 1e-9 else 1.0


def filter_with_lift_guard(ankle_xyz, fps, min_retention=0.50):
    """Filter an ankle position signal, guarding lift height.

    First pass: limb profile on X/Z, ankle_height profile on Y. If the
    Y retention still falls under min_retention, the Y channel is
    re-run with an even gentler pass (min_cutoff 4.0) and the guard
    reports it — the retention number is never hidden, and a clip whose
    lifts cannot be kept at >= 0.50 retention is flagged in the report
    for the gate to see, not silently shipped.
    """
    a = np.asarray(ankle_xyz, dtype=float)
    out = one_euro_per_channel(a, fps, ["limb", "ankle_height", "limb"])
    ret = lift_retention(a, out)
    report = {"retention_y": ret, "guard_triggered": False}
    if ret < min_retention:
        out[:, 1] = one_euro(a[:, [1]], fps, min_cutoff=4.0,
                             beta=0.15, d_cutoff=1.0)[:, 0]
        ret2 = lift_retention(a, out)
        report.update({"retention_y": ret2, "guard_triggered": True,
                       "retention_before_guard": ret})
    return out, report
