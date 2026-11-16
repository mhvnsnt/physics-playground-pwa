#!/usr/bin/env python3
"""Pop detection + repair — the FIRST stage of the R4 gated mocap pipeline.

Why this stage exists (R4 root cause, stage 2): the visible "skeleton jumps
around" is not (only) continuous jitter — it is single-frame teleports.
The hook fix measured wrist jumps of 50-100 mm/frame in 7 clusters
(65 frames), caused by the lost template->final arm conversion, NOT by
tracking. A filter cannot fix these: One Euro reads a teleport as very
fast motion, opens up, and lets most of the jump through (Casiez et al.;
animforgesystems explainer). Filtering first smears the teleport into a
fast swoop. So pops are DETECTED and REPAIRED here, BEFORE any filter
runs (STACK-RANKED §5 adjustment A6 — mandatory stage order).

Detection (R4 §5 stage 1):
  - position jump: |p[t] - p[t-1]| > 25 mm/frame (body-solve wrist
    positions, metres), OR
  - tracker confidence: vis[t] < 0.35 (the tracker's own visibility).
  A teleport is a STEP, not a spike: the signal jumps away and jumps
  back a few frames later. The detector therefore pairs each onset jump
  with the next jump and flags the whole plateau between them, then
  VERIFIES the return (the post-return frame must land near the
  pre-onset trajectory, or the plateau is genuine fast motion and is
  unflagged). Flagging only the jump frames would leave a plateau's
  interior frames "trusted" and anchor the bridge on displaced values.

Repair:
  - clusters of <= 12 frames: C1 Hermite bridge through the trusted
    boundary frames, matching boundary velocities (gapfill.hermite_bridge
    — the repo stack's own measured rule; a 34-frame hole was REFUSED,
    not invented, in the waddle proof).
  - clusters > 12 frames: reported in `long_gaps`, NOT filled — a long
    hole goes to diffusion inbetweening / re-track, never invented silently.
  - direction vectors (arm dirs ua/fa/hd): bridged the same way, then
    re-normalised; body basis frames (L/U/F): bridged, then re-orthonormalised
    by Gram-Schmidt, so a repaired frame never ships a sheared basis.

This module REPLACES the lost template->final arm conversion as the pop
source: that conversion is dead and is not called anywhere in this
pipeline. Arm data now flows BVH/GLB -> bvh_glb_adapter -> pop repair
(this stage) -> filter -> plant/IK -> no-AMP retarget. Repairing the
conversion's output per clip was surgery on a symptom; removing the
conversion from the chain kills the defect.

Units: positions in METRES, jumps reported in millimetres. The 25 mm
threshold applies to body-solve positions (refWrist, ankles, knees).
Track-space series with genuinely fast motion (e.g. the hook beat's
tracked wrist, median ~44 mm/frame) must NOT be fed to this detector
with the 25 mm threshold — run the wrist-jump metric on them and report,
do not repair.
"""
import numpy as np

import gapfill

POP_JUMP_MM = 25.0
POP_CONF_THRESHOLD = 0.35
POP_MAX_GAP = 12


def _clusters(flagged):
    """Consecutive True runs as [(start, end_exclusive)]."""
    runs, s = [], None
    for i, f in enumerate(flagged):
        if f and s is None:
            s = i
        elif not f and s is not None:
            runs.append((s, i))
            s = None
    if s is not None:
        runs.append((s, len(flagged)))
    return runs


def _plateau_flags(jumps, thresh, max_gap):
    """Flag displaced frames from a per-frame jump-magnitude series.

    jumps[k] is the jump between frame k and frame k+1 (len T-1).
    A teleport is a STEP: the signal jumps away and, a few frames later,
    jumps back. Flagging only the jump frames leaves the plateau's
    interior frames "trusted" (their in/out jumps are both small) — and
    the bridge would then anchor on displaced values. So for each onset
    jump we take the NEXT big jump as the return: every frame between
    onset and return is the displaced plateau and is flagged whole.
    If no return lands within max_gap + 2 frames, only the onset pair
    is flagged and the cluster is reported as an unpaired onset (a level
    shift, not a step-and-return).
    Returns (flagged (T,) bool, clusters, unpaired_onsets).
    """
    T = len(jumps) + 1
    flagged = np.zeros(T, dtype=bool)
    big = [k for k in range(len(jumps)) if jumps[k] > thresh]
    clusters, unpaired = [], []
    used = set()
    for k1 in big:
        if k1 in used:
            continue
        k2 = None
        for k in big:
            if k <= k1:
                continue
            if k - k1 > max_gap + 2:
                break
            k2 = k
            break
        if k2 is not None:
            s, e = k1 + 1, k2 + 1  # flagged frames [s, e)
            flagged[s:e] = True
            clusters.append((s, e))
            used.add(k1)
            used.add(k2)
        else:
            flagged[k1] = True
            flagged[k1 + 1] = True
            clusters.append((k1, k1 + 2))
            unpaired.append(k1)
            used.add(k1)
    return flagged, clusters, unpaired


def detect_pops(positions, conf=None, jump_mm=POP_JUMP_MM,
                conf_threshold=POP_CONF_THRESHOLD):
    """Flag untrusted frames in a (T, 3) position series (metres).

    Returns (flagged, report) where flagged is a (T,) bool array (True =
    untrusted: pop plateau frame or low-confidence frame) and report has
    jump statistics in mm plus the flagged clusters.
    """
    p = np.asarray(positions, dtype=float)
    jumps = np.linalg.norm(np.diff(p, axis=0), axis=1) * 1000.0  # mm/frame
    flagged, clusters, unpaired = _plateau_flags(jumps, jump_mm, POP_MAX_GAP)
    # Verify each plateau's return against the pre-onset trajectory: a
    # teleport RETURNS (the post-return frame lands near the extrapolated
    # pre-onset position); genuine fast motion does not. A plateau whose
    # return misses is unflagged — the detector must not eat real moves.
    verified = []
    for (s, e) in clusters:
        if s - 1 < 1 or e >= len(p):
            verified.append((s, e))
            continue
        v_pre = p[s - 1] - p[s - 2]
        pred = p[s - 1] + v_pre * (e - (s - 1))
        if np.linalg.norm(p[e] - pred) * 1000.0 <= jump_mm * 2:
            verified.append((s, e))
        else:
            flagged[s:e] = False
    clusters = verified
    if conf is not None:
        conf = np.asarray(conf, dtype=float)
        flagged |= conf < conf_threshold
        clusters = _clusters(flagged)
    report = {
        "jump_mm_median": float(np.median(jumps)) if len(jumps) else 0.0,
        "jump_mm_p95": float(np.percentile(jumps, 95)) if len(jumps) else 0.0,
        "jump_mm_max": float(jumps.max()) if len(jumps) else 0.0,
        "frames_over_threshold": int((jumps > jump_mm).sum()),
        "frames_flagged": int(flagged.sum()),
        "clusters": [[int(s), int(e)] for s, e in clusters],
        "unpaired_onsets": [int(k) for k in unpaired],
    }
    return flagged, report


def detect_direction_pops(dirs, angle_deg=8.0):
    """Flag frames where a unit direction vector swings implausibly fast.

    A wrist teleport of 50-100 mm on a ~300 mm upper arm shows up as a
    ~10-19 deg/frame swing of the arm direction vectors. 8 deg/frame is
    the detector threshold; genuine fast arm motion stays below it on
    our clips (verified against the waddle arm dirs in the proof run).
    """
    v = np.asarray(dirs, dtype=float)
    v = v / np.linalg.norm(v, axis=1, keepdims=True)
    cos = np.clip(np.sum(v[1:] * v[:-1], axis=1), -1.0, 1.0)
    ang = np.degrees(np.arccos(cos))
    # Same step-and-return plateau logic as detect_pops (shared helper),
    # on the angular jump series. No return-verification here: a direction
    # has no position to extrapolate, and this detector is secondary to
    # the wrist-position mask it is OR'd with in repair_doc. Counts are
    # reported, so an over-eager run is visible in the metrics file.
    flagged, clusters, unpaired = _plateau_flags(ang, angle_deg, POP_MAX_GAP)
    report = {
        "angle_deg_median": float(np.median(ang)) if len(ang) else 0.0,
        "angle_deg_p95": float(np.percentile(ang, 95)) if len(ang) else 0.0,
        "angle_deg_max": float(ang.max()) if len(ang) else 0.0,
        "frames_flagged": int(flagged.sum()),
        "clusters": [[int(s), int(e)] for s, e in clusters],
        "unpaired_onsets": [int(k) for k in unpaired],
    }
    return flagged, report


def gram_schmidt(M):
    """Re-orthonormalise a (3, 3) basis (columns L, U, F) in place order.

    L is kept, U is orthogonalised against L, F = L x U. Returns a proper
    rotation matrix (det +1) even if the input was sheared by repair.
    """
    L = np.asarray(M[:, 0], dtype=float)
    U = np.asarray(M[:, 1], dtype=float)
    L = L / np.linalg.norm(L)
    U = U - np.dot(U, L) * L
    U = U / np.linalg.norm(U)
    F = np.cross(L, U)
    return np.stack([L, U, F], axis=1)


def repair_positions(positions, untrusted, max_gap=POP_MAX_GAP):
    """Hermite-bridge untrusted runs (<= max_gap); longer runs reported."""
    return gapfill.hermite_bridge(np.asarray(positions, dtype=float),
                                   np.asarray(untrusted, dtype=bool),
                                   max_gap=max_gap)


def repair_directions(dirs, untrusted, max_gap=POP_MAX_GAP):
    """Bridge direction vectors, then re-normalise every row to unit length."""
    filled, rep = gapfill.hermite_bridge(np.asarray(dirs, dtype=float),
                                         np.asarray(untrusted, dtype=bool),
                                         max_gap=max_gap)
    n = np.linalg.norm(filled, axis=1, keepdims=True)
    n[n == 0] = 1.0
    return filled / n, rep


def repair_basis(basis, untrusted, max_gap=POP_MAX_GAP):
    """Bridge a (T, 3, 3) basis series (columns L, U, F), then Gram-Schmidt
    every repaired frame so no frame ships a sheared basis."""
    b = np.asarray(basis, dtype=float).copy()
    rep_total = {"filled_frames": 0, "long_gaps": []}
    for c in range(3):
        filled, rep = gapfill.hermite_bridge(b[:, :, c],
                                             np.asarray(untrusted, dtype=bool),
                                             max_gap=max_gap)
        b[:, :, c] = filled
        rep_total["filled_frames"] += rep["filled_frames"]
        rep_total["long_gaps"].extend(rep["long_gaps"])
    for t in range(len(b)):
        b[t] = gram_schmidt(b[t])
    return b, rep_total


def repair_doc(doc, jump_mm=POP_JUMP_MM,
               conf_threshold=POP_CONF_THRESHOLD):
    """Pop-repair a body-solve JSON doc IN PLACE (returns new doc + report).

    Repaired signals:
      - refWristL / refWristR positions, confidence-gated on
        vis.wristL / vis.wristR (the wrist is where the conversion pops
        lived — hook run 3: 65 frames / 7 clusters, p95 47.90 -> 18.27 mm).
      - arm direction vectors ua/fa/hd on each side: the wrist mask for
        that side propagates to its arm chain (a wrist pop corrupts the
        whole arm solve on those frames), plus each dir's own angular
        detector.
      - pelvis / chest / head bases: repaired only if their own angular
        detector fires (bases do not pop from wrist teleports).
    Frames the doc does not carry (no refWrist keys) are skipped, never
    invented. The doc's other signals are untouched by this stage.
    """
    frames = [dict(f) for f in doc["frames"]]
    report = {}
    for side in ("L", "R"):
        wkey = "refWrist" + side
        if wkey not in frames[0]:
            continue
        w = np.array([f[wkey] for f in frames], dtype=float)
        conf = np.array([f.get("vis", {}).get("wrist" + side, 1.0)
                         for f in frames])
        flagged, det = detect_pops(w, conf, jump_mm, conf_threshold)
        filled, rep = repair_positions(w, flagged)
        for f, row in zip(frames, filled):
            f[wkey] = [float(v) for v in row]
        side_rep = {"detection": det, "repair": rep}
        # Propagate the wrist mask to this side's arm dirs, plus their own
        # angular detector; bridge + re-normalise.
        for dkey in ("ua" + side, "fa" + side, "hd" + side):
            if dkey not in frames[0]:
                continue
            d = np.array([f[dkey] for f in frames], dtype=float)
            dflag, ddet = detect_direction_pops(d)
            mask = flagged | dflag
            dfilled, drep = repair_directions(d, mask)
            for f, row in zip(frames, dfilled):
                f[dkey] = [float(v) for v in row]
            side_rep[dkey] = {"detection": ddet, "repair": drep}
        report["wrist" + side] = side_rep
    for bkey in ("pelvis", "chest", "head"):
        if bkey not in frames[0]:
            continue
        M = np.stack([np.array([f[bkey][c] for f in frames], dtype=float)
                      for c in ("L", "U", "F")], axis=-1)
        fwd = M[:, :, 2]
        flagged, det = detect_direction_pops(fwd)
        if not flagged.any():
            report[bkey] = {"detection": det, "repair": "no pops flagged"}
            continue
        M2, rep = repair_basis(M, flagged)
        for f, m in zip(frames, M2):
            f[bkey] = {"L": [float(v) for v in m[:, 0]],
                       "U": [float(v) for v in m[:, 1]],
                       "F": [float(v) for v in m[:, 2]]}
        report[bkey] = {"detection": det, "repair": rep}
    out = dict(doc)
    out["frames"] = frames
    return out, report
