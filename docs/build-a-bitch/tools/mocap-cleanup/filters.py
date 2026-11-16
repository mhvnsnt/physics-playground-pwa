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
