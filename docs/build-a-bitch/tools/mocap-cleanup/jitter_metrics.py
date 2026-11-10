#!/usr/bin/env python3
"""Jitter metrics for tracked motion — the ruler for the cleanup stack.

Every cleanup claim in this pipeline is a number from this module, computed
identically before and after. Metrics (per signal, over the whole clip):

- jerk_rms: RMS of the 3rd time derivative (units/s^3 for positions,
  deg/s^3 for direction signals via their angle series). Jerk is what the
  eye reads as "jumpy": position can look close while jerk explodes.
- accel_rms: RMS of the 2nd derivative — secondary smoothness readout.
- hf_ratio: fraction of spectral energy above the HF cutoff (default 6 Hz
  at ~30 fps capture). Real gait/body motion lives below ~5 Hz; tracker
  noise lives above it.
- foot_skate: for a foot with contact (plant) flags, RMS horizontal speed
  during planted runs. A planted foot that moves is sliding — the classic
  mocap tell (WHAM reports the same quantity as foot sliding).

Works on (T, D) arrays. Direction/orientation signals are scored through
their per-frame angle-to-clip-mean series so units stay comparable.
"""
import numpy as np


def _deriv_rms(x, fps, order):
    d = np.diff(x, n=order, axis=0) * (fps ** order)
    return float(np.sqrt(np.mean(d ** 2)))


def signal_metrics(x, fps, hf_cutoff=6.0):
    x = np.asarray(x, dtype=float)
    out = {
        "jerk_rms": _deriv_rms(x, fps, 3),
        "accel_rms": _deriv_rms(x, fps, 2),
    }
    # HF energy ratio on the demeaned signal, summed over dims.
    xd = x - x.mean(axis=0, keepdims=True)
    spec = np.abs(np.fft.rfft(xd, axis=0)) ** 2
    freqs = np.fft.rfftfreq(len(x), d=1.0 / fps)
    total = spec[1:].sum()
    out["hf_ratio"] = float(spec[freqs > hf_cutoff].sum() / total) if total > 0 else 0.0
    return out


def direction_metrics(v, fps, hf_cutoff=6.0):
    """Jitter of a unit-vector signal, via its angle-to-mean series (deg)."""
    v = np.asarray(v, dtype=float)
    v = v / np.linalg.norm(v, axis=1, keepdims=True)
    mean = v.mean(axis=0)
    mean = mean / np.linalg.norm(mean)
    cos = np.clip(v @ mean, -1.0, 1.0)
    ang = np.degrees(np.arccos(cos))
    return signal_metrics(ang[:, None], fps, hf_cutoff)


def basis_metrics(F, fps, hf_cutoff=6.0):
    """Jitter of a body basis frame, scored on its forward vector's
    unwrapped yaw + pitch series (deg).

    Why not angle-to-mean: a turning clip sweeps its facing through
    ~180 degrees, so the mean direction is meaningless and the metric
    ends up scoring the turn itself. Yaw/pitch jerk scores the shaking
    ON TOP of the turn — which is the owner's actual complaint
    ("head jumping around" while the performer turns on purpose).
    """
    F = np.asarray(F, dtype=float)
    F = F / np.linalg.norm(F, axis=1, keepdims=True)
    yaw = np.unwrap(np.arctan2(F[:, 2], F[:, 0]))
    pitch = np.arcsin(np.clip(F[:, 1], -1.0, 1.0))
    series = np.degrees(np.stack([yaw, pitch], axis=1))
    return signal_metrics(series, fps, hf_cutoff)


def foot_skate(ankle_xyz, plant, fps):
    """RMS horizontal (x,z) speed of the ankle during planted frames."""
    a = np.asarray(ankle_xyz, dtype=float)
    vel = np.linalg.norm(np.diff(a[:, [0, 2]], axis=0), axis=1) * fps
    mask = np.asarray(plant, dtype=bool)[:-1] & np.asarray(plant, dtype=bool)[1:]
    if mask.sum() < 2:
        return None
    return float(np.sqrt(np.mean(vel[mask] ** 2)))


def plant_runs(plant, min_len=1):
    """Contiguous True runs as (start, end_exclusive)."""
    runs, s = [], None
    for i, p in enumerate(plant):
        if p and s is None:
            s = i
        elif not p and s is not None:
            if i - s >= min_len:
                runs.append((s, i))
            s = None
    if s is not None and len(plant) - s >= min_len:
        runs.append((s, len(plant)))
    return runs
