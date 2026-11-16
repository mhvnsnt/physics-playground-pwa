#!/usr/bin/env python3
"""Hands stage of the R4 gated mocap pipeline (W6 — MediaPipe Hands, first
real finger data).

Takes the hand data of ONE take — wrist position + palm basis + per-finger
curls (3 flexion angles per finger, radians, 0 = straight) — through the
gated pipeline in the mandatory stage order (STACK-RANKED §5 A6):

  0. POP REPAIR (pop_repair.py) — wrist teleports detected + Hermite
     bridged <= 12 frames BEFORE any filter runs. The hook take's wrist
     was already repaired in solve_hook run 4, so this stage is expected
     to find ~nothing here; it still runs, because a pipeline that skips
     its first stage on trust is not a pipeline.
  1. GAP REPAIR (gapfill.py) — frames where hand_ok is False are holes,
     not data: Hermite-bridged <= 12 frames, longer runs reported, never
     invented.
  2. FILTER (filters.py, One Euro "finger" profile 2.5/0.15 — the
     gentlest in the pipeline, because over-filtering eats small-amplitude
     finger motion, the ankle-lift tripwire from the waddle proof).
  3. PLANT + IK (footlock.py) — the hook beat IS a hand plant
     (fingertip on cheek, f161-350 per HOOK-FIX-REPORT): the wrist is
     pinned to the plant anchor with hand_plant(), and the elbow re-solve
     (solve_arm_chain, two-bone IK) runs wherever shoulder+elbow joint
     positions exist. render_data_hook_r4.json carries NO shoulder/elbow
     positions, so on THIS take the elbow re-solve is a named gap (see
     run report) — the plant itself is wired and measured, the IK
     function is unit-tested and runs in retarget_fingers.py's sidecar
     when the data exists. Never invent a shoulder.
  4. MANO SOLVE (hands_solve.py convention) — curls -> MANO 16-joint
     local rotation quaternions (parent-relative, chaining by
     multiplication, exactly as solve_hand() returns them), plus FK
     hand-skeleton positions from Adri's own measured hand geometry.

Data source (this lane): render_data_hook_r4.json — the hook take, 391
frames @ 30 fps, the SAME take as the body (PR #196 lineage). Its curls
are the take's solve of record: the fingertip was seated onto the
stretched cheek with tip_err p95 2.0 mm. MediaPipe Hand Landmarker
(Apache-2.0, FETCH-VERIFIED this lane by direct run on the rendered
hook frames: hand found 27/40 sampled frames, handedness Right) is the
live hand source for FUTURE takes — it CANNOT re-derive the occluded
hook finger from the render (it reads a curled finger, PIP ~80 deg,
where the recorded hook is extended, PIP ~21-26 deg; R4's predicted
self-occlusion failure), so a re-track is not the bake source here.
See mediapipe_verify.py + out/mediapipe_verify.json.

Units: wrist/palm are in the take's track space (NOT metres — do not
call wrist jumps "mm"); curls are radians; FK skeleton is millimetres
in the palm frame. Gate numbers are reported in degrees for fingers.

Usage:
  hands_pipeline.py <render_data_hook_r4.json> <out_cleaned.json>
      [--metrics out_metrics.json]
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
# W5 modules live in the same repo dir as this file once landed; during
# development they are read from the W5 staging dir.
_W5 = os.path.expanduser(
    "~/workspace/_ceiling-100-20261116/build/w5-mocap-pipeline/staging/mocap-cleanup")
if os.path.isdir(_W5) and _W5 not in sys.path:
    sys.path.insert(0, _W5)
import gapfill
import pop_repair
import footlock
from filters import one_euro_profile
from jitter_metrics import signal_metrics, amplitude_retention_vector

FINGERS = ["thumb", "index", "middle", "ring", "pinky"]
MANO_JOINTS = {
    "thumb": ["thumb_cmc", "thumb_mcp", "thumb_ip"],
    "index": ["index_mcp", "index_pip", "index_dip"],
    "middle": ["middle_mcp", "middle_pip", "middle_dip"],
    "ring": ["ring_mcp", "ring_pip", "ring_dip"],
    "pinky": ["pinky_mcp", "pinky_pip", "pinky_dip"],
}

# Adri's own hand geometry, measured from the workhorse GLB
# (_three-bodies-20261109/glb/Adri.glb) rest pose — DEF finger-bone
# head-to-head lengths + MCP base positions/directions in the palm
# frame (origin wrist/DEF-hand head, Y along the middle finger,
# X index->pinky, Z palm normal). Right hand = the hook hand.
# Segment lengths are mm; .03 (tip) length = .02 length (no child joint
# to measure from — recorded, not hidden).
ADRI_HAND_R = {
    "lengths_mm": {
        "thumb": [43.1, 31.5, 31.5], "index": [41.7, 22.1, 22.1],
        "middle": [46.1, 26.7, 26.7], "ring": [42.7, 23.2, 23.2],
        "pinky": [29.6, 17.8, 17.8]},
    "base_mm": {
        "thumb": [16.8, 15.3, 7.6], "index": [31.7, 82.5, 0.5],
        "middle": [10.1, 86.4, -1.5], "ring": [-9.7, 81.1, -0.6],
        "pinky": [-31.0, 74.8, 5.4]},
    "base_dir": {
        "thumb": [0.805, 0.56, 0.193], "index": [0.137, 0.985, 0.104],
        "middle": [0.049, 0.997, 0.058], "ring": [-0.062, 0.994, 0.095],
        "pinky": [-0.114, 0.99, 0.082]},
}
# Rest flexion (inter-segment angle at rest, degrees, from the same GLB
# measurement): the curls are flexion-from-straight, so the delta a bone
# must ADD over rest is curl - rest_flexion.
REST_FLEXION_DEG = {
    "thumb": [22.4, 12.3, 0.0], "index": [3.6, 1.3, 0.0],
    "middle": [6.7, 7.9, 0.0], "ring": [1.1, 0.9, 0.0],
    "pinky": [0.4, 0.3, 0.0]}
# Hook-beat engagement window (HOOK-FIX-REPORT): the fingertip is seated
# on the stretched cheek f161-350. The plant flags are hand_ok AND in
# this window — a documented window, never invented per frame.
PLANT_START, PLANT_END = 161, 350


def _norm(v):
    v = np.asarray(v, dtype=float)
    n = np.linalg.norm(v)
    return v / n if n > 1e-12 else v


def _axisangle(axis, angle_rad):
    """Quaternion (x, y, z, w) for rotation about unit axis by angle."""
    axis = _norm(axis)
    s = math.sin(angle_rad / 2.0)
    return np.array([axis[0] * s, axis[1] * s, axis[2] * s,
                     math.cos(angle_rad / 2.0)])


def _qmul(a, b):
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return np.array([
        aw * bx + ax * bw + ay * bz - az * by,
        aw * by - ax * bz + ay * bw + az * bx,
        aw * bz + ax * by - ay * bx + az * bw,
        aw * bw - ax * bx - ay * by - az * bz])


def _qinv(q):
    return np.array([-q[0], -q[1], -q[2], q[3]])


def _qrot(q, v):
    return _qmul(_qmul(q, np.array([*v, 0.0])), _qinv(q))[:3]


def _flexion_sign(finger, geom=ADRI_HAND_R):
    """+1 for every finger: the sign of curl about the finger's bend
    axis that curls the fingertip toward the palm face (measured, not
    assumed).

    Bend axis = base_dir x palm-Z. Rotating the base direction about
    that axis by +angle moves it toward +Z: (axis x dir).z =
    1 - dir.z**2 > 0 always. And +Z IS the palmar side in this palm
    frame, measured from the GLB rest pose: all five finger base
    directions tilt toward +Z (z = +0.05..+0.19), and the thumb CMC
    sits +7.6 mm on the +Z side of the palm plane — the hand's natural
    curl is toward +Z. (An earlier distance-to-a-point test picked -1
    for thumb/pinky; it was wrong — the test point was dominated by
    the base's X offset, not the flexion direction — and is replaced
    by this analytic sign. The Blender stills in the proof step are
    the own-eyes check that curled fingers curl toward the palm.)
    """
    return 1.0


FLEX_SIGN = {f: _flexion_sign(f) for f in FINGERS}


def load_hook_hands(path):
    """render_data_hook_r4.json -> hand series dict.

    Returns {"fps", "wrist": (T,3), "palm": (T,3,3),
             "curls_rad": (T,5,3) thumb..pinky x [3 joints],
             "hand_ok": (T,) bool, "hand_interp": (T,) bool}.
    Palm basis columns are x/y/z as stored in the file.
    """
    doc = json.load(open(path))
    frames = doc["frames"]
    T = len(frames)
    wrist = np.array([f["arm"]["wrist"] for f in frames], dtype=float)
    palm = np.array([[f["arm"]["palm"]["x"], f["arm"]["palm"]["y"],
                      f["arm"]["palm"]["z"]] for f in frames], dtype=float)
    # palm stored as rows x/y/z; transpose to columns
    palm = np.transpose(palm, (0, 2, 1))
    curls = np.array([[f["arm"]["curls"][fn] for fn in FINGERS]
                      for f in frames], dtype=float)
    return {"fps": float(doc.get("fps", 30.0)), "wrist": wrist,
            "palm": palm, "curls_rad": curls,
            "hand_ok": np.array([bool(f.get("hand_ok", True)) for f in frames]),
            "hand_interp": np.array([bool(f.get("hand_interp", False))
                                     for f in frames])}


def curls_to_mano(curls_rad, geom=ADRI_HAND_R):
    """(T,5,3) curls (rad) -> per-frame MANO 16-joint local quats.

    Same convention as hands_solve.solve_hand(): each quat is
    parent-relative and chains by multiplication. The bend axis is
    fixed in the palm frame (all joints of a finger curl in one
    plane); q_world for joint j is the axis-angle rotation by the
    signed curl, q_local = inv(parent_q) * q_world.
    Curls carry flexion only — no abduction/spread is invented;
    spread is reported as 0.0 with that note.
    Returns {"quats": {joint: (T,4)}, "flexion_deg": {joint: (T,)}}.
    """
    curls = np.asarray(curls_rad, dtype=float)
    if curls.ndim == 2:
        curls = curls[None, :, :]
    T = curls.shape[0]
    quats = {j: np.zeros((T, 4)) for js in MANO_JOINTS.values() for j in js}
    flex = {j: np.zeros(T) for js in MANO_JOINTS.values() for j in js}
    for fi, finger in enumerate(FINGERS):
        d0 = _norm(np.array(geom["base_dir"][finger], float))
        axis = _norm(np.cross(d0, [0, 0, 1.0]))
        sign = FLEX_SIGN[finger]
        for t in range(T):
            parent_q = np.array([0.0, 0.0, 0.0, 1.0])
            for j, joint in enumerate(MANO_JOINTS[finger]):
                q_world = _axisangle(axis, sign * curls[t, fi, j])
                q_local = _qmul(_qinv(parent_q), q_world)
                q_local = q_local / np.linalg.norm(q_local)
                quats[joint][t] = q_local
                flex[joint][t] = math.degrees(curls[t, fi, j])
                parent_q = _qmul(parent_q, q_local)
    return {"quats": quats, "flexion_deg": flex}


def fk_hand_skeleton(curls_rad, geom=ADRI_HAND_R):
    """(T,5,3) curls -> (T,21,3) joint positions in the palm frame (mm).

    Layout: [0] wrist origin, then per finger 4 joints (base/MCP,
    PIP, DIP, tip) in thumb/index/middle/ring/pinky order — the
    MediaPipe 21-point layout, so this skeleton drops straight into
    the W5 proof-video renderer and into hands_solve.solve_hand
    round-trip checks. Segment directions start at the measured base
    direction and rotate about the finger's bend axis by the signed
    curl at each joint.
    """
    curls = np.asarray(curls_rad, dtype=float)
    if curls.ndim == 2:
        curls = curls[None, :, :]
    T = curls.shape[0]
    out = np.zeros((T, 21, 3))
    for fi, finger in enumerate(FINGERS):
        base = np.array(geom["base_mm"][finger], float)
        d = _norm(np.array(geom["base_dir"][finger], float))
        axis = _norm(np.cross(d, [0, 0, 1.0]))
        sign = FLEX_SIGN[finger]
        lens = geom["lengths_mm"][finger]
        for t in range(T):
            pos = base.copy()
            out[t, 1 + fi * 4] = pos
            direction = d.copy()
            for j in range(3):
                q = _axisangle(axis, sign * curls[t, fi, j])
                # rotate the CURRENT segment direction by this joint's
                # curl to get the NEXT segment's direction — but the
                # segment leaving joint j uses the direction AFTER
                # joint j's rotation, so rotate first, then step.
                # Joint j's own rotation bends the chain AT joint j:
                # the segment from joint j to j+1 leaves along the
                # direction rotated by curl[j].
                direction = _qrot(q, direction)
                pos = pos + direction * lens[j]
                out[t, 1 + fi * 4 + 1 + j] = pos
    return out


def fk_flexion_angles(skeleton):
    """Inter-segment flexion (deg) recomputed from FK positions.

    Round-trip check: FK(curls) must reproduce the input curls.
    Returns (T,5,3) flexion in degrees.
    """
    sk = np.asarray(skeleton, dtype=float)
    T = sk.shape[0]
    out = np.zeros((T, 5, 3))
    for fi in range(5):
        pts = sk[:, 1 + fi * 4: 1 + fi * 4 + 4, :]  # base..tip
        # incoming direction into joint j: base_dir for j=0, else seg j-1
        # (recomputed from the skeleton itself, not the input)
        for j in range(3):
            if j == 0:
                continue  # base joint: no incoming segment in skeleton
            vin = pts[:, j, :] - pts[:, j - 1, :]
            vin = vin / np.linalg.norm(vin, axis=1, keepdims=True)
            vout = pts[:, j + 1, :] - pts[:, j, :]
            vout = vout / np.linalg.norm(vout, axis=1, keepdims=True)
            cos = np.clip(np.sum(vin * vout, axis=1), -1, 1)
            out[:, fi, j] = np.degrees(np.arccos(cos))
    # j=0 (MCP/CMC): angle between the finger's base direction and its
    # first segment — the base direction is geometry, so recompute it
    # from the first segment vs the stored base direction.
    for fi, finger in enumerate(FINGERS):
        d0 = _norm(np.array(ADRI_HAND_R["base_dir"][finger], float))
        seg0 = sk[:, 1 + fi * 4 + 1, :] - sk[:, 1 + fi * 4, :]
        seg0 = seg0 / np.linalg.norm(seg0, axis=1, keepdims=True)
        out[:, fi, 0] = np.degrees(np.arccos(
            np.clip(seg0 @ d0, -1, 1)))
    return out


def run_hands_pipeline(render_data_path, out_path, metrics_path=None):
    """Full hands stage on one take. Writes the cleaned hand doc + metrics."""
    data = load_hook_hands(render_data_path)
    fps = data["fps"]
    wrist_raw = data["wrist"]
    curls_raw = data["curls_rad"]  # (T,5,3) rad
    hand_ok = data["hand_ok"]
    T = len(wrist_raw)
    report = {"take": os.path.basename(render_data_path), "frames": T,
              "fps": fps, "stages": {}}

    # ---- Stage 0: pop repair (BEFORE filtering — A6 mandatory) ----
    # Wrist: already pop-repaired upstream in solve_hook run 4, and its
    # track-space scale is unconfirmed for the 25 mm threshold (W5
    # PROOF §4: the 25 mm bar does not apply to track space — do not
    # conflate with the body-solve wrist). So the wrist detector runs
    # DIAGNOSTIC-ONLY here: flags are reported, never repaired.
    # Curls: the actual W6 signal — pop detection runs on the
    # per-frame max |Δcurl| over fingers (0.6 rad/frame plateau
    # threshold), verified plateaus <= 12 frames are Hermite-bridged.
    jumps = np.linalg.norm(np.diff(wrist_raw, axis=0), axis=1)
    wflag, wrep = pop_repair.detect_pops(wrist_raw, conf=None, jump_mm=25.0)
    dcurl = np.abs(np.diff(curls_raw, axis=0)).max(axis=(1, 2))
    cflag, cclusters, cunpaired = pop_repair._plateau_flags(
        dcurl, 0.6, pop_repair.POP_MAX_GAP)
    curls_pop = curls_raw.reshape(T, -1)
    curls_pop, pop_info = gapfill.hermite_bridge(
        curls_pop, cflag, max_gap=12)
    curls_pop = curls_pop.reshape(T, 5, 3)
    report["stages"]["pop_repair"] = {
        "wrist_track_units": {
            "median": float(np.median(jumps)),
            "p95": float(np.percentile(jumps, 95)),
            "max": float(jumps.max())},
        "wrist_detector_diagnostic_only": {
            "flagged_frames": int(wrep["frames_flagged"]),
            "clusters": wrep["clusters"],
            "note": "diagnostic only — wrist already repaired in "
                    "solve_hook run 4; track-space scale unconfirmed "
                    "for the 25 mm threshold, so no repair is applied "
                    "to the wrist here."},
        "curl_pops": {
            "max_dcurl_rad_per_frame_median": float(np.median(dcurl)),
            "max_dcurl_rad_per_frame_p95": float(np.percentile(dcurl, 95)),
            "flagged_frames": int(np.sum(cflag)),
            "clusters": [[int(a), int(b)] for a, b in cclusters],
            "repaired_frames": int(pop_info.get("filled_frames", 0)),
            "long_gaps": [[int(a), int(b)] for a, b in
                          pop_info.get("long_gaps", [])]}}
    # The wrist handed to the plant stage is the raw (already repaired
    # upstream) wrist — no re-repair applied in this lane.
    wrist_rep = wrist_raw

    # ---- Stage 1: gap repair on curls (hand_ok == False are holes) ----
    # Input is the pop-repaired curl series (stage order kept: pop
    # repair BEFORE gap repair BEFORE filtering).
    curls_flat = curls_pop.reshape(T, -1)
    untrusted_curl = ~hand_ok
    curls_gap, gap_info = gapfill.hermite_bridge(
        curls_flat, untrusted_curl, max_gap=12)
    curls_gap = curls_gap.reshape(T, 5, 3)
    report["stages"]["gap_repair"] = {
        "untrusted_frames": int(np.sum(untrusted_curl)),
        "filled_frames": int(gap_info.get("filled_frames", 0)),
        "long_gaps": [[int(a), int(b)] for a, b in
                      gap_info.get("long_gaps", [])]}

    # ---- Stage 2: filter curls (One Euro "finger", gentlest) ----
    curls_deg = np.degrees(curls_gap)
    curls_filt_deg = one_euro_profile(curls_deg.reshape(T, -1), fps,
                                      profile="finger").reshape(T, 5, 3)
    curls_filt = np.radians(curls_filt_deg)

    # ---- Stage 3: hand plant (hook beat) on the wrist ----
    plant = hand_ok & (np.arange(T) >= PLANT_START) & (np.arange(T) <= PLANT_END)
    wrist_planted = footlock.hand_plant(wrist_rep, plant, min_run=4, ramp=3)
    swim = wrist_rep[plant]
    swim_after = wrist_planted[plant]
    report["stages"]["hand_plant"] = {
        "plant_window": [PLANT_START, PLANT_END],
        "plant_frames": int(np.sum(plant)),
        "wrist_swim_track_units_std_before": float(np.std(swim, axis=0).mean())
        if len(swim) else None,
        "wrist_swim_track_units_std_after": float(np.std(swim_after, axis=0).mean())
        if len(swim_after) else None,
        "anchor": [float(v) for v in np.median(swim, axis=0)]
        if len(swim) else None,
        "elbow_ik": "NOT RUN on this take — render_data carries no "
                    "shoulder/elbow joint positions; solve_arm_chain is "
                    "unit-tested and runs in retarget_fingers.py when the "
                    "data exists. Never invent a shoulder."}

    # ---- Stage 4: MANO solve + FK skeleton ----
    mano = curls_to_mano(curls_filt)
    skel = fk_hand_skeleton(curls_filt)
    skel_raw = fk_hand_skeleton(curls_raw)
    # Round-trip: FK angles vs cleaned curls
    rt = fk_flexion_angles(skel)
    rt_err = np.abs(rt - np.degrees(curls_filt))
    # j=0 compares against the base direction (geometry), j=1,2 are the
    # true round-trip; report all three, gate on j=1,2.
    report["stages"]["mano_solve"] = {
        "flexion_sign": {f: float(FLEX_SIGN[f]) for f in FINGERS},
        "round_trip_max_err_deg": {
            "joint0_mcp_cmc": float(rt_err[:, :, 0].max()),
            "joint1_pip_mcp": float(rt_err[:, :, 1].max()),
            "joint2_dip_ip": float(rt_err[:, :, 2].max())},
        "note": "curls carry flexion only — spread is 0.0, not invented."}

    # ---- Gate numbers (fingers, degrees) ----
    gate = {}
    for fi, finger in enumerate(FINGERS):
        before = np.degrees(curls_raw[:, fi, :])
        after = np.degrees(curls_filt[:, fi, :])
        m_before = signal_metrics(before, fps)
        m_after = signal_metrics(after, fps)
        gate[finger] = {
            "jerk_rms_deg_s3_before": m_before["jerk_rms"],
            "jerk_rms_deg_s3_after": m_after["jerk_rms"],
            "jerk_change_pct": 100.0 * (m_after["jerk_rms"] - m_before["jerk_rms"])
            / m_before["jerk_rms"] if m_before["jerk_rms"] else 0.0,
            "amplitude_retention_vector": amplitude_retention_vector(before, after)}
    report["gate"] = gate
    report["gate_thresholds"] = {
        "amplitude_retention_vector_min": 0.90,
        "round_trip_max_err_deg": 0.5}
    gate_pass = all(v["amplitude_retention_vector"] >= 0.90
                    for v in gate.values()) and \
        report["stages"]["mano_solve"]["round_trip_max_err_deg"]["joint1_pip_mcp"] <= 0.5 and \
        report["stages"]["mano_solve"]["round_trip_max_err_deg"]["joint2_dip_ip"] <= 0.5
    report["gate_pass"] = bool(gate_pass)

    # ---- Write cleaned doc ----
    out = {
        "fps": fps, "frames": T, "source": os.path.basename(render_data_path),
        "wrist": [[float(v) for v in row] for row in wrist_planted],
        "wrist_raw": [[float(v) for v in row] for row in wrist_raw],
        "palm": [[[float(v) for v in row] for row in frame]
                 for frame in data["palm"]],
        "curls_rad": [[[float(v) for v in j] for j in frame]
                      for frame in curls_filt],
        "curls_rad_raw": [[[float(v) for v in j] for j in frame]
                          for frame in curls_raw],
        "hand_ok": [bool(v) for v in hand_ok],
        "plant": [bool(v) for v in plant],
        "mano_quats": {j: [[float(v) for v in q] for q in mano["quats"][j]]
                       for j in mano["quats"]},
        "fk_skeleton_mm": [[[float(v) for v in p] for p in frame]
                           for frame in skel],
        "report": report,
    }
    json.dump(out, open(out_path, "w"), indent=1)
    if metrics_path:
        json.dump(report, open(metrics_path, "w"), indent=1)
    return report


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("render_data")
    ap.add_argument("out")
    ap.add_argument("--metrics", default=None)
    a = ap.parse_args()
    rep = run_hands_pipeline(a.render_data, a.out, a.metrics)
    print(json.dumps(rep, indent=1))
