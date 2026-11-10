#!/usr/bin/env python3
"""Contact-aware foot lock — the post-hoc version of WHAM's contact-aware
trajectory refinement, applied to already-tracked clips.

During a planted run a real foot does not translate. The tracker, though,
keeps reporting small horizontal wander (foot skate) and height bobble.
For every planted run of >= min_run frames we:

1. take the run's median ankle position as the contact anchor,
2. blend the ankle toward the anchor with a smoothstep weight that ramps
   in/out over `ramp` frames at the run edges and is 1.0 mid-run, so
   heel-strike and toe-off are never snapped,
3. leave the swing phase untouched.

The lock is measured by jitter_metrics.foot_skate before/after — if the
number does not fall, the lock is wrong, not the metric.
"""
import numpy as np
from jitter_metrics import plant_runs


def _smoothstep(n):
    t = np.linspace(0.0, 1.0, n + 2)[1:-1] if n > 0 else np.array([])
    return t * t * (3 - 2 * t)


def foot_lock(ankle_xyz, plant, min_run=4, ramp=3):
    a = np.asarray(ankle_xyz, dtype=float).copy()
    for s, e in plant_runs(list(plant), min_len=min_run):
        anchor = np.median(a[s:e], axis=0)
        n = e - s
        w = np.ones(n)
        r = min(ramp, n // 2)
        if r > 0:
            w[:r] = _smoothstep(r)
            w[-r:] = _smoothstep(r)[::-1]
        a[s:e] = a[s:e] * (1 - w[:, None]) + anchor[None, :] * w[:, None]
    return a
