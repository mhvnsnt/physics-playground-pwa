#!/usr/bin/env python3
"""Mocap cleanup pipeline — the gated chain, in stage order (R4 §5, A6):

  0. POP REPAIR  pop_repair.repair_doc — detect wrist/teleport pops
                  (25 mm/frame + confidence) and bridge <=12-frame holes
                  with C1 Hermite splines + Gram-Schmidt re-orthonormalisation.
                  Runs FIRST. One Euro lets pops through by design; filtering
                  first smears a teleport into a fast swoop.
  1. GAP REPAIR  gapfill.hermite_bridge on position signals, gated by the
                  tracker's own per-joint visibility (holes are not data).
  2. FILTER       One Euro adaptive low-pass, PER-JOINT profiles
                  (filters.JOINT_PROFILES): slow joints heavy, wrists open,
                  fingers gentler — over-filtering eats small-amplitude
                  finger motion, the same failure as the ankle-lift retention
                  0.26 tripwire in the waddle proof. Directions are
                  filtered as vectors then re-normalised; body basis frames
                  are filtered as QUATERNIONS (never Euler components) with
                  sign continuity, then re-orthogonalised. ANKLES are the
                  exception: they run the CONTACT-AWARE filter
                  (filters.filter_plant_aware), which fuses filtering and
                  foot-locking — swings filtered independently, plants
                  pinned to the measured raw-median anchor. Separating
                  the two was measured to make skate worse than raw on
                  both test clips (One Euro lag 0.045 -> 0.165 m/s on the
                  LAFAN1 walk; SavGol window smear 0.0 -> 0.155 m/s on
                  the waddle; post-hoc lock 0.23 m/s). Ankle lift (Y)
                  retention is reported per ankle.
  3. PLANT + IK   footlock.hand_plant on each wrist over its plant flags
                  (explicit plantHandL/R when the capture marked contact,
                  else derived from sustained low wrist speed — reported,
                  never invented silently). The wrist is pinned here; the
                  elbow re-solve (two-bone IK) runs in retarget_noamp.py,
                  where shoulder/elbow/wrist joint positions exist — the
                  body-solve JSON carries arm DIRECTIONS, not joint
                  positions, so an elbow solve here would invent a shoulder.
                  (Foot pinning is fused into stage 2 — see above;
                  footlock.foot_lock remains the standalone lock for
                  pre-filtered inputs.)

Input/output: the body-solve JSON schema used by our retarget stage
(frames[] with root/ankL/ankR/kneeL/kneeR positions, ua*/fa*/hd* arm
direction vectors, pelvis/chest/head {L,U,F} bases, plantL/plantR flags,
vis per-joint visibility). The cleaned file keeps the schema bit-for-bit
apart from the cleaned signals, so it drops straight back into the
retarget stage it came from.

Metrics are computed by jitter_metrics on the raw and cleaned signals and
written beside the output — a cleanup run without before/after numbers
did not happen. The gate (jitter_metrics.gate) is reported in the same
metrics file: foot skate, amplitude retention, wrist-jump p95.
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
import pop_repair

POS_KEYS = ["root", "ankL", "ankR", "kneeL", "kneeR"]
DIR_KEYS = ["uaL", "faL", "hdL", "uaR", "faR", "hdR"]
BASIS_KEYS = ["pelvis", "chest", "head"]
VIS_FOR_POS = {"ankL": "ankL", "ankR": "ankR", "kneeL": "kneeL", "kneeR": "kneeR"}

# Hand-plant derivation (used only when the doc carries no explicit
# plantHandL/R flags): a wrist that stays within 5 mm/frame for >= 4
# frames is held still against something (cheek, floor, prop). The hook
# beat is the named case — fingertip on cheek — and a capture that marks
# contact explicitly always wins over this derivation. Derived runs are
# reported in the metrics file under "hand_plant_derived".
HAND_PLANT_SPEED_MM = 5.0
HAND_PLANT_MIN_RUN = 4


def _stack(frames, key):
    return np.array([f[key] for f in frames], dtype=float)


def _unstack(frames, key, arr):
    for f, row in zip(frames, arr):
        f[key] = [float(v) for v in row]


def _norm_rows(v):
    return v / np.linalg.norm(v, axis=1, keepdims=True)


def derive_hand_plants(wrist_xyz, speed_mm=HAND_PLANT_SPEED_MM,
                       min_run=HAND_PLANT_MIN_RUN):
    """Derive hand-plant flags from sustained low wrist speed.

    Returns (flags, runs). Flags are True on planted frames. Only used
    when the doc has no explicit plantHand flags — and the derivation
    is reported, so a reader can tell derived plants from marked ones.
    """
    w = np.asarray(wrist_xyz, dtype=float)
    jumps = np.linalg.norm(np.diff(w, axis=0), axis=1) * 1000.0
    still = np.zeros(len(w), dtype=bool)
    still[1:] = jumps < speed_mm
    still[0] = still[1] if len(still) > 1 else False
    runs = jm.plant_runs(list(still), min_len=min_run)
    flags = np.zeros(len(w), dtype=bool)
    for s, e in runs:
        flags[s:e] = True
    return flags, runs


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
    for side in ("L", "R"):
        wkey = "refWrist" + side
        if frames and wkey in frames[0]:
            m["wristJump" + side] = jm.wrist_jump(_stack(frames, wkey))
    return m


def clean(doc, vis_threshold=0.35, one_euro_kw=None):
    fps = float(doc["fps"])
    frames = [dict(f) for f in doc["frames"]]
    report = {"pop_repair": {}, "gapfill": {}, "filter": {},
              "hand_plant_derived": {}}
    # 0. POP REPAIR — before gapfill, before any filter (A6).
    doc0 = dict(doc)
    doc0["frames"] = frames
    repaired, pop_rep = pop_repair.repair_doc(doc0)
    frames = repaired["frames"]
    report["pop_repair"] = pop_rep
    # 1. gap repair on gated position signals
    for key, vkey in VIS_FOR_POS.items():
        vis = np.array([f.get("vis", {}).get(vkey, 1.0) for f in frames])
        untrusted = vis < vis_threshold
        if untrusted.any():
            filled, rep = gapfill.hermite_bridge(_stack(frames, key), untrusted)
            _unstack(frames, key, filled)
            report["gapfill"][key] = rep
    # 2. One Euro, per-joint profiles. Ankles are the exception: they
    # run the CONTACT-AWARE filter (filters.filter_plant_aware), which
    # fuses filtering and foot-locking into this stage. Separating them
    # was measured to make skate WORSE than raw on both test clips:
    # One Euro's causal lag smears swing into heel-strike (LAFAN1
    # filter-only skate 0.045 -> 0.165 m/s) and SavGol's window averages
    # swing into plant edges (waddle 0.0 -> 0.155 m/s), and a post-hoc
    # lock cannot fix either — its ramps drag the same offset (0.23
    # m/s). The plant-aware filter never lets the filter cross a plant
    # boundary (swings filtered independently, plants pinned to the
    # measured raw-median anchor), so there is no smear left to ramp
    # away. footlock.foot_lock remains the standalone lock for
    # pre-filtered inputs; it is not re-run here, because the plants
    # are already pinned and re-locking them can only add ramp drag.
    # (Stage-order note, A6: the pin is fused into the filter stage
    # for this measured reason; pop-repair-before-filtering is
    # unchanged and the hand plant stays a separate stage 3.)
    for k in ("root", "kneeL", "kneeR"):
        prof = filters.SIGNAL_PROFILES.get(k, "limb")
        _unstack(frames, k, filters.one_euro_profile(_stack(frames, k), fps, prof))
    for k in ("ankL", "ankR"):
        raw = _stack(frames, k)
        side = k[-1]
        flt, anchors = filters.filter_plant_aware(
            raw, fps, [f["plant" + side] for f in frames])
        _unstack(frames, k, flt)
        ret_y = float((np.percentile(flt[:, 1], 95) - np.percentile(flt[:, 1], 5))
                      / (np.percentile(raw[:, 1], 95) - np.percentile(raw[:, 1], 5)))
        report["filter"][k] = {"method": "plant_aware_savgol",
                               "retention_y": ret_y,
                               "plant_anchors": anchors}
    for k in DIR_KEYS:
        prof = filters.SIGNAL_PROFILES.get(k, "limb")
        _unstack(frames, k, _norm_rows(
            filters.one_euro_profile(_stack(frames, k), fps, prof)))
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
        prof = filters.SIGNAL_PROFILES.get(k, "slow")
        q = _norm_rows(filters.one_euro_profile(q, fps, prof))
        M2 = Rotation.from_quat(q).as_matrix()
        for f, m in zip(frames, M2):
            f[k] = {"L": [float(v) for v in m[:, 0]], "U": [float(v) for v in m[:, 1]],
                    "F": [float(v) for v in m[:, 2]]}
    # 3. hand plant (foot pinning is fused into stage 2 — see above).
    # The wrist is never filtered (refWrist is not a POS_KEY), so there
    # is no filter lag to fight here, and the plant is the mechanism
    # that kills arm jitter at contact (the hook beat).
    for side in ("L", "R"):
        wkey = "refWrist" + side
        if wkey not in frames[0]:
            continue
        pkey = "plantHand" + side
        if pkey in frames[0]:
            plant = [bool(f[pkey]) for f in frames]
            report["hand_plant_derived"]["wrist" + side] = "explicit flags"
        else:
            plant_arr, runs = derive_hand_plants(_stack(frames, wkey))
            plant = list(plant_arr)
            report["hand_plant_derived"]["wrist" + side] = {
                "derived_runs": [[int(s), int(e)] for s, e in runs]}
        planted = footlock.hand_plant(_stack(frames, wkey), plant)
        _unstack(frames, wkey, planted)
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
               "amplitude": amplitude_check(doc, cleaned),
               "gate": jm.gate(doc, cleaned, float(doc["fps"]))},
              open(dst + ".metrics.json", "w"), indent=1)
    print("cleaned ->", dst)
    print("gate:", json.dumps(jm.gate(doc, cleaned, float(doc["fps"]))["checks"]))
