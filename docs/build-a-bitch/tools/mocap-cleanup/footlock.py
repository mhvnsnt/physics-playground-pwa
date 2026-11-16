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


def contact_lock(pos_xyz, plant, min_run=4, ramp=3, anchor_xyz=None):
    """Pin a contact point during planted runs (feet AND hands).

    During a planted run a real contact point does not translate. The
    tracker keeps reporting small wander (foot skate / hand swim). For
    every planted run of >= min_run frames we take the run's median
    position as the contact anchor and blend toward it with a smoothstep
    weight that ramps in/out over `ramp` frames at the run edges and is
    1.0 mid-run, so heel-strike / toe-off (or touch / lift-off) are never
    snapped. Swing / free phases are untouched.

    anchor_xyz (W5): the positions the anchor median is taken from. By
    default it is pos_xyz itself. Pass the PRE-FILTER positions here when
    locking filtered data: the planted foot's true position is measured
    by the raw data (raw LAFAN1 walk skate 0.045 m/s), and the filter's
    lag smears swing motion into the plant — locking the filtered signal
    to a filtered anchor drags the foot across centimetres in the ramp
    frames and the cleaned skate comes out WORSE than raw (measured:
    filter + filtered-anchor lock = 0.233 m/s on the LAFAN1 walk, vs
    0.045 raw). A raw anchor keeps the ramp honest (millimetre-scale)
    and the lock does what it is for. This is the fix for the
    filter-then-lock interaction, measured on the LAFAN1 walk clip.

    This is the general form of the foot lock: the same machinery pins a
    planted HAND — the hook beat IS a hand plant (fingertip on cheek),
    and the plant is what kills arm jitter at contact, because the wrist
    stops swimming and the elbow is solved from a fixed endpoint instead
    of a noisy one.
    """
    a = np.asarray(pos_xyz, dtype=float).copy()
    anchor_src = np.asarray(anchor_xyz, dtype=float) if anchor_xyz is not None else a
    for s, e in plant_runs(list(plant), min_len=min_run):
        anchor = np.median(anchor_src[s:e], axis=0)
        n = e - s
        w = np.ones(n)
        r = min(ramp, n // 2)
        if r > 0:
            w[:r] = _smoothstep(r)
            w[-r:] = _smoothstep(r)[::-1]
        a[s:e] = a[s:e] * (1 - w[:, None]) + anchor[None, :] * w[:, None]
    return a


def foot_lock(ankle_xyz, plant, min_run=4, ramp=3, anchor_xyz=None):
    """Foot lock — contact_lock on an ankle. Kept as the public name so
    existing callers (cleanup_pipeline.py) do not change."""
    return contact_lock(ankle_xyz, plant, min_run=min_run, ramp=ramp,
                        anchor_xyz=anchor_xyz)


def hand_plant(wrist_xyz, plant, min_run=4, ramp=3, anchor_xyz=None):
    """Hand plant — contact_lock on a wrist.

    plant flags for hands come from the clip: explicit plantHandL/R
    flags in the body-solve doc when the capture marked contact, else
    derived by cleanup_pipeline.py (wrist speed below threshold AND
    wrist within reach of a contact target — cheek, floor, prop — for
    the whole run). A free-floating hand has nothing to plant against:
    hand_plant with all-False flags is a no-op, and the arm falls back
    to the filter alone. Never invent a plant.
    """
    return contact_lock(wrist_xyz, plant, min_run=min_run, ramp=ramp,
                        anchor_xyz=anchor_xyz)


def two_bone_ik(shoulder, wrist_target, len_upper, len_fore, pole_dir):
    """Analytic two-bone IK: elbow position for a fixed shoulder->wrist.

    shoulder, wrist_target, pole_dir: (3,) arrays. len_upper / len_fore:
    segment lengths in the same units. Returns the elbow (3,) position.
    The elbow lies on the circle where the two segment spheres meet,
    on the side of pole_dir (elbow points away from the body by default:
    pass the outward + down pole for arms). If the target is out of reach
    the chain stretches straight toward it (elbow on the shoulder->wrist
    line); if it is closer than |L1 - L2| the chain folds fully.
    Pure geometry — no iteration, no solver dependency.
    """
    S = np.asarray(shoulder, dtype=float)
    W = np.asarray(wrist_target, dtype=float)
    P = np.asarray(pole_dir, dtype=float)
    P = P / (np.linalg.norm(P) or 1.0)
    d = W - S
    dist = float(np.linalg.norm(d))
    dist = max(dist, 1e-9)
    axis = d / dist
    # Clamp reach so the triangle always exists.
    reach = min(dist, len_upper + len_fore - 1e-9)
    reach = max(reach, abs(len_upper - len_fore) + 1e-9)
    # Distance from shoulder to the elbow circle along the axis.
    a = (len_upper ** 2 - len_fore ** 2 + reach ** 2) / (2.0 * reach)
    h2 = max(len_upper ** 2 - a ** 2, 0.0)
    h = float(np.sqrt(h2))
    centre = S + axis * a
    # Pole direction projected perpendicular to the axis.
    perp = P - np.dot(P, axis) * axis
    if np.linalg.norm(perp) < 1e-6:
        perp = np.array([0.0, 0.0, 1.0]) - axis * axis[2]
        if np.linalg.norm(perp) < 1e-6:
            perp = np.array([1.0, 0.0, 0.0]) - axis * axis[0]
    perp = perp / np.linalg.norm(perp)
    return centre + perp * h


def solve_arm_chain(shoulder, elbow, wrist, wrist_target, pole_dir):
    """Re-solve an arm chain to a planted wrist.

    shoulder / elbow / wrist: current (3,) joint positions (from the
    filtered arm directions + segment lengths). wrist_target: the
    planted wrist position (hand_plant anchor). pole_dir: elbow pole.
    Returns (elbow_new, wrist_new): the wrist is pinned to the target,
    the elbow is re-solved by two-bone IK from the segment lengths
    measured on the current chain, so the elbow stops swimming while
    the hand stays planted. If the wrist is already at the target the
    chain is returned unchanged.
    """
    S = np.asarray(shoulder, dtype=float)
    E = np.asarray(elbow, dtype=float)
    W = np.asarray(wrist, dtype=float)
    T = np.asarray(wrist_target, dtype=float)
    if np.linalg.norm(T - W) < 1e-9:
        return E, W
    l1 = float(np.linalg.norm(E - S)) or 1e-6
    l2 = float(np.linalg.norm(W - E)) or 1e-6
    elbow_new = two_bone_ik(S, T, l1, l2, pole_dir)
    return elbow_new, T
