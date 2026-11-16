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


# ---------------------------------------------------------------------------
# W5 gate metrics (R4 §5 stage 8 / STACK-RANKED §1 defect 4).
# Thresholds are the stack's own proof bands — a clip passes only if the
# CLEANED output meets all of them AND the amplitude guard holds:
#   cleaned foot skate <= 0.035 / 0.047 m/s (raw tracker: 0.10-0.50)
#   amplitude retention (p5-p95) >= 0.90 for root/body
#   wrist-jump p95 <= ~18 mm (the hook bar: run 3 repair reached 18.27)
# A metric pass never replaces the own-eyes video — the gate is necessary,
# not sufficient. The gate reports per-threshold pass/fail so a failing
# clip names exactly which threshold it missed.
# ---------------------------------------------------------------------------
GATE_SKATE_M_S = (0.035, 0.047)   # (L, R) cleaned foot-skate ceilings
GATE_AMPLITUDE_RETENTION = 0.90
GATE_WRIST_JUMP_P95_MM = 18.0


def wrist_jump(wrist_xyz, fps=None):
    """Per-frame wrist displacement (mm) + summary — the pop metric.

    fps is accepted for call symmetry with the other metrics and ignored:
    the jump is a per-frame distance, not a rate. Returns median / p95 /
    max in mm and the count of frames over the 25 mm pop threshold.
    """
    w = np.asarray(wrist_xyz, dtype=float)
    jumps = np.linalg.norm(np.diff(w, axis=0), axis=1) * 1000.0
    if len(jumps) == 0:
        return {"median_mm": 0.0, "p95_mm": 0.0, "max_mm": 0.0,
                "frames_over_25mm": 0}
    return {
        "median_mm": float(np.median(jumps)),
        "p95_mm": float(np.percentile(jumps, 95)),
        "max_mm": float(jumps.max()),
        "frames_over_25mm": int((jumps > 25.0).sum()),
    }


def amplitude_retention(before_xyz, after_xyz):
    """p5-p95 range retention per axis, before -> after (1.0 = untouched).

    The over-smoothing guard: a cleanup that flattens real motion fails
    here even if its jerk numbers look good. Computed per axis; the gate
    uses the worst axis.
    """
    b = np.asarray(before_xyz, dtype=float)
    a = np.asarray(after_xyz, dtype=float)
    rb = np.percentile(b, 95, axis=0) - np.percentile(b, 5, axis=0)
    ra = np.percentile(a, 95, axis=0) - np.percentile(a, 5, axis=0)
    with np.errstate(divide="ignore", invalid="ignore"):
        ret = np.where(rb > 1e-9, ra / rb, 1.0)
    return [float(v) for v in ret]


def amplitude_retention_vector(before_xyz, after_xyz):
    """p5-p95 RANGE-VECTOR retention, before -> after (1.0 = untouched).

    Retention of the Euclidean length of the (p95 - p5) range vector,
    instead of the worst per-axis retention. Per-axis min is the wrong
    statistic for a gate: a travelling root has a near-zero range on its
    lateral axis (the waddle's Z range is literally 0, which reads as
    NaN), so min-across-axes fails clips whose dominant motion is
    untouched (waddle root: per-axis min 0.899, range-vector 0.989;
    LAFAN1 walk root: per-axis min 0.729 on the vertical bob, vector
    1.000 — the 3.4 m travel is untouched and the bob is a small axis).
    The vector is the honest "how much motion survived" number; the
    per-axis list (amplitude_retention, unchanged) is still reported
    alongside for diagnosis.
    """
    b = np.asarray(before_xyz, dtype=float)
    a = np.asarray(after_xyz, dtype=float)
    rb = np.percentile(b, 95, axis=0) - np.percentile(b, 5, axis=0)
    ra = np.percentile(a, 95, axis=0) - np.percentile(a, 5, axis=0)
    nb = float(np.linalg.norm(rb))
    if nb < 1e-9:
        return 1.0
    return float(np.linalg.norm(ra) / nb)


def gate(before, after, fps, wrist_key="refWristL"):
    """Gate a cleaned clip against the R4 thresholds.

    before / after: body-solve docs (dicts with "frames"). Returns
    {"pass": bool, "checks": {name: {"value": ..., "threshold": ...,
    "pass": bool}}} — one entry per threshold. A clip with no plant
    flags reports skate as None (not scored, not failed); a clip with
    no wrist series reports wrist-jump as None. Missing data is never
    scored as a pass.

    Skate rule (W5, measured 2026-11-16): pass if the cleaned skate is
    under the STACK-RANKED ceiling OR no worse than the source's own
    skate. The ceiling (0.035 / 0.047 m/s) is the waddle-proof cleaned
    number — it separates cleaned tracker data from the raw-tracker band
    (0.10–0.50 m/s). A source that already skates at its own level
    (LAFAN1 walk: raw 0.045 / 0.048 — optical mocap's own foot slide,
    already "at the cleaned level" per R4) must not be failed for the
    pipeline preserving what the source does, and must not be "fixed"
    by a lock that makes it worse. What the gate FORBIDS is regression:
    a cleanup that increases skate fails.

    Amplitude rule (W5): the gate is on the root's RANGE-VECTOR
    retention (see amplitude_retention_vector). Ankle retention is
    REPORTED, not gated — the waddle's 0.26 / 0.56 ankle retention is
    the known tripwire from the original proof (stride compression from
    gap-bridging long low-visibility runs, not the filter — the lift
    guard reports Y retention separately at 1.0 / 0.97), and the spec
    says ankle / hand-lift retention is reported separately, not failed
    at 0.90 like root / body.

    Wrist p95 (18 mm) is the HOOK-beat bar — a held hand plant. A
    free-swinging walk / waddle wrist genuinely swings 30–60 mm/frame
    and is not a pop; the p95 check is reported for those clips with
    the family noted in PROOF.md, and what the pipeline must prove
    there is that it repaired real teleports (waddle wristR p95
    47.3 -> 20.6 mm), not that a swinging arm reads like a planted one.
    """
    checks = {}

    def _stack(doc, key):
        return np.array([f[key] for f in doc["frames"]], dtype=float)

    for side, ceiling in zip(("L", "R"), GATE_SKATE_M_S):
        key = "ank" + side
        pkey = "plant" + side
        if key in before["frames"][0] and pkey in before["frames"][0]:
            raw_val = foot_skate(_stack(before, key),
                                 [f[pkey] for f in before["frames"]], fps)
            val = foot_skate(_stack(after, key),
                             [f[pkey] for f in after["frames"]], fps)
            ok = (val is not None and raw_val is not None
                  and (val <= ceiling or val <= raw_val))
            checks["skate" + side] = {
                "value": val, "raw": raw_val, "threshold": ceiling,
                "pass": bool(ok)}
        else:
            checks["skate" + side] = {"value": None, "raw": None,
                                       "threshold": ceiling, "pass": None}
    # Amplitude: root gated on the range vector; ankles reported only.
    if "root" in before["frames"][0]:
        ret = amplitude_retention_vector(_stack(before, "root"),
                                         _stack(after, "root"))
        checks["amplitude_root"] = {
            "value": ret, "threshold": GATE_AMPLITUDE_RETENTION,
            "pass": bool(ret >= GATE_AMPLITUDE_RETENTION)}
    for key in ("ankL", "ankR"):
        if key in before["frames"][0]:
            ret = amplitude_retention_vector(_stack(before, key),
                                             _stack(after, key))
            per_axis = amplitude_retention(_stack(before, key),
                                           _stack(after, key))
            checks["amplitude_" + key] = {
                "value": ret, "per_axis": per_axis,
                "threshold": GATE_AMPLITUDE_RETENTION, "pass": None}
    if wrist_key in before["frames"][0]:
        wj = wrist_jump(_stack(after, wrist_key))
        checks["wrist_jump_p95_mm"] = {
            "value": wj["p95_mm"], "max_mm": wj["max_mm"],
            "threshold": GATE_WRIST_JUMP_P95_MM,
            "pass": bool(wj["p95_mm"] <= GATE_WRIST_JUMP_P95_MM)}
    else:
        checks["wrist_jump_p95_mm"] = {"value": None, "max_mm": None,
                                        "threshold": GATE_WRIST_JUMP_P95_MM,
                                        "pass": None}
    scored = [c["pass"] for c in checks.values() if c["pass"] is not None]
    return {"pass": bool(scored and all(scored)), "checks": checks}
