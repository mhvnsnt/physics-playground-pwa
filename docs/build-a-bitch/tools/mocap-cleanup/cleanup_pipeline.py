#!/usr/bin/env python3
"""Mocap cleanup pipeline — the shipped chain, in stage order:

  1. GAP REPAIR   gapfill.hermite_bridge on position signals, gated by the
                  tracker's own per-joint visibility (holes are not data).
  2. FILTER       One Euro adaptive low-pass on every signal. Directions
                  are filtered as vectors then re-normalised; body basis
                  frames (L/U/F) are re-orthogonalised (L = U x F).
  3. FOOT LOCK    footlock.foot_lock on each ankle over its plant flags.

Input/output: the body-solve JSON schema used by our retarget stage
(frames[] with root/ankL/ankR/kneeL/kneeR positions, ua*/fa*/hd* arm
direction vectors, pelvis/chest/head {L,U,F} bases, plantL/plantR flags,
vis per-joint visibility). The cleaned file keeps the schema bit-for-bit
apart from the cleaned signals, so it drops straight back into the
retarget stage it came from.

Metrics are computed by jitter_metrics on the raw and cleaned signals and
written beside the output — a cleanup run without before/after numbers
did not happen.
"""
import json
import sys

import numpy as np
from scipy.spatial.transform import Rotation

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import filters
import footlock
import gapfill
import jitter_metrics as jm

POS_KEYS = ["root", "ankL", "ankR", "kneeL", "kneeR"]
DIR_KEYS = ["uaL", "faL", "hdL", "uaR", "faR", "hdR"]
BASIS_KEYS = ["pelvis", "chest", "head"]
VIS_FOR_POS = {"ankL": "ankL", "ankR": "ankR", "kneeL": "kneeL", "kneeR": "kneeR"}


def _stack(frames, key):
    return np.array([f[key] for f in frames], dtype=float)


def _unstack(frames, key, arr):
    for f, row in zip(frames, arr):
        f[key] = [float(v) for v in row]


def _norm_rows(v):
    return v / np.linalg.norm(v, axis=1, keepdims=True)


def measure(frames, fps):
    m = {}
    for k in POS_KEYS:
        m[k] = jm.signal_metrics(_stack(frames, k), fps)
    for k in DIR_KEYS:
        m[k] = jm.direction_metrics(_stack(frames, k), fps)
    for k in BASIS_KEYS:
        basis = np.array([f[k]["F"] for f in frames], dtype=float)
        m[k + ".F"] = jm.basis_metrics(basis, fps)
    for side in ("L", "R"):
        m["skate" + side] = jm.foot_skate(
            _stack(frames, "ank" + side), [f["plant" + side] for f in frames], fps)
    return m


def clean(doc, vis_threshold=0.35, one_euro_kw=None):
    fps = float(doc["fps"])
    frames = [dict(f) for f in doc["frames"]]
    report = {"gapfill": {}}
    # 1. gap repair on gated position signals
    for key, vkey in VIS_FOR_POS.items():
        vis = np.array([f.get("vis", {}).get(vkey, 1.0) for f in frames])
        untrusted = vis < vis_threshold
        if untrusted.any():
            filled, rep = gapfill.hermite_bridge(_stack(frames, key), untrusted)
            _unstack(frames, key, filled)
            report["gapfill"][key] = rep
    # 2. One Euro everywhere
    kw = one_euro_kw or {}
    for k in POS_KEYS:
        _unstack(frames, k, filters.one_euro(_stack(frames, k), fps, **kw))
    for k in DIR_KEYS:
        _unstack(frames, k, _norm_rows(filters.one_euro(_stack(frames, k), fps, **kw)))
    for k in BASIS_KEYS:
        # Orientation is filtered as QUATERNIONS, never as independent
        # basis vectors: component filtering + re-orthogonalisation
        # fights itself and can ADD jerk (measured: it did). Sign
        # continuity is enforced before filtering so the filter never
        # sees the q / -q flip.
        M = np.stack([np.array([f[k][c] for f in frames], dtype=float)
                      for c in ("L", "U", "F")], axis=-1)
        q = Rotation.from_matrix(M).as_quat()
        for i in range(1, len(q)):
            if np.dot(q[i], q[i - 1]) < 0:
                q[i] = -q[i]
        q = _norm_rows(filters.one_euro(q, fps, **kw))
        M2 = Rotation.from_quat(q).as_matrix()
        for f, m in zip(frames, M2):
            f[k] = {"L": [float(v) for v in m[:, 0]], "U": [float(v) for v in m[:, 1]],
                    "F": [float(v) for v in m[:, 2]]}
    # 3. foot lock
    for side in ("L", "R"):
        key = "ank" + side
        locked = footlock.foot_lock(_stack(frames, key),
                                    [f["plant" + side] for f in frames])
        _unstack(frames, key, locked)
    out = dict(doc)
    out["frames"] = frames
    return out, report


def amplitude_check(before, after):
    """Guard against over-smoothing: real motion amplitude must survive."""
    chk = {}
    for k in ("root", "ankL", "ankR"):
        b = _stack(before["frames"], k)
        a = _stack(after["frames"], k)
        chk[k] = {
            "range_before": [float(v) for v in b.max(0) - b.min(0)],
            "range_after": [float(v) for v in a.max(0) - a.min(0)],
            "p5p95_before": [float(v) for v in
                             np.percentile(b, 95, axis=0) - np.percentile(b, 5, axis=0)],
            "p5p95_after": [float(v) for v in
                            np.percentile(a, 95, axis=0) - np.percentile(a, 5, axis=0)],
        }
    return chk


if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    doc = json.load(open(src))
    before = measure(doc["frames"], float(doc["fps"]))
    cleaned, report = clean(doc)
    after = measure(cleaned["frames"], float(doc["fps"]))
    json.dump(cleaned, open(dst, "w"))
    json.dump({"before": before, "after": after, "report": report,
               "amplitude": amplitude_check(doc, cleaned)},
              open(dst + ".metrics.json", "w"), indent=1)
    print("cleaned ->", dst)
