#!/usr/bin/env python3
"""Visibility-gated gap repair — analytic inbetweening for tracker dropouts.

Trackers report per-joint visibility/confidence. Frames below the trust
threshold are not data, they are holes — and raw holes are exactly where
the wildest spikes live (the tracker guessing). This stage:

1. marks frames with visibility < threshold as untrusted,
2. bridges each untrusted run with a cubic Hermite spline through the
   trusted boundary frames, matching boundary velocities (C1 continuous —
   no velocity step at the seam),
3. leaves trusted frames bit-identical.

Short gaps only: runs longer than max_gap are reported, not filled —
a long hole is a job for the diffusion inbetweener / text-to-motion
fill stages (see README), because an analytic bridge over a long hole
would invent a straight-line motion the performer never made.
"""
import numpy as np


def hermite_bridge(x, untrusted, max_gap=12):
    """x: (T, D). untrusted: (T,) bool. Returns (filled, report dict)."""
    x = np.asarray(x, dtype=float).copy()
    T = len(x)
    filled_frames, long_gaps = 0, []
    i = 0
    while i < T:
        if not untrusted[i]:
            i += 1
            continue
        s = i
        while i < T and untrusted[i]:
            i += 1
        e = i  # run [s, e)
        n = e - s
        if s == 0 or e == T:
            # edge run: hold nearest trusted value
            src = e if s == 0 else s - 1
            if 0 <= src < T:
                x[s:e] = x[src]
                filled_frames += n
            continue
        if n > max_gap:
            long_gaps.append((s, e))
            continue
        p0, p1 = x[s - 1], x[e]
        # boundary velocities (per-frame), from trusted neighbours
        v0 = x[s - 1] - x[s - 2] if s >= 2 else p1 - p0
        v1 = x[e + 1] - x[e] if e + 1 < T else p1 - p0
        for k in range(n):
            t = (k + 1) / (n + 1)
            h00 = 2 * t ** 3 - 3 * t ** 2 + 1
            h10 = t ** 3 - 2 * t ** 2 + t
            h01 = -2 * t ** 3 + 3 * t ** 2
            h11 = t ** 3 - t ** 2
            m = n + 1  # interval length in frames
            x[s + k] = h00 * p0 + h10 * m * v0 + h01 * p1 + h11 * m * v1
        filled_frames += n
    return x, {"filled_frames": int(filled_frames), "long_gaps": long_gaps}
