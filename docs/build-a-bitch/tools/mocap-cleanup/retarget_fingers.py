#!/usr/bin/env python3
"""Retarget fingers onto Adri — MANO 16-joint -> DEF finger bones, baked GLB
(W6 — first MOCAP clip with real finger joints).

Extends retarget_noamp.py (W5): the no-AMP, primary-only retargeter of
record. There is NO amplification code path here either — finger
rotations are the measured curls, 1:1, plus the rest-pose delta. Finger
secondaries are never procedurally generated: a hand with no hand data
ships STILL fingers (the L hand in this clip), never a sine-wave curl.

Method (calibrated from the target GLB itself at runtime, never assumed):
  - For each DEF finger bone, the rest flexion is the angle between its
    parent segment's rest direction and its own rest direction
    (joint 0: ORG-palm -> .01; joints 1,2: .01 -> .02, .02 -> .03).
    Measured on Adri's workhorse GLB: thumb 41.2 deg at joint 0,
    index 6.8, middle 2.9, ring 3.3, pinky 5.9; joints 1,2 are 0.3-7.9.
  - The bend axis in world is cross(bone_dir, palm_normal); the palm
    normal comes from the DEF-hand rest orientation. +rotation about
    that axis moves the segment toward +Z_palm, the palmar side
    (measured: all rest finger directions tilt +Z, thumb CMC +7.6 mm).
  - Baked local rotation = q_rest_local * axisangle(axis_local,
    curl - rest_flexion), where axis_local is the bend axis expressed
    in the bone's local frame. At curl == rest_flexion the bone sits
    exactly at rest; at curl == 0 the finger is straight.
  - DEF bones are skinned (all 30 are in the GLB skin) and their local
    +Y is the bone axis (verified: dir . R[:,1] == 1.0 on every finger).

The baked clip is a NEW animation ("hook_hands_w6") ADDED to the GLB;
the existing AUTHORED_idle_60 animation is untouched (verified by
channel count after the bake). Only the hook hand (R) gets channels —
the L hand has no hand data in this take and ships still, honestly.

Hand plant + arm IK at bake: the wrist series in the cleaned doc is
already plant-pinned (hands_pipeline stage 3, anchor recorded in the
metrics). The elbow re-solve (footlock.solve_arm_chain, two-bone IK)
needs shoulder+elbow joint positions, which render_data_hook_r4.json
does not carry — so the bake writes an arm-IK sidecar recording the
plant + the pinned wrist + the IK status, and does NOT invent a
shoulder. The sidecar is the wiring record; a take with shoulder/elbow
data runs the IK pass for real.

Usage:
  retarget_fingers.py <Adri.glb> <hook_hands_cleaned.json> <out.glb>
      [--side R] [--name hook_hands_w6] [--sidecar out_arm_ik.json]
Verifies by re-reading the baked GLB and FK-checking inter-segment
angles against the input curls (round-trip through the file).
"""
import json
import math
import os
import struct
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_W5 = os.path.expanduser(
    "~/workspace/_ceiling-100-20261116/build/w5-mocap-pipeline/staging/mocap-cleanup")
if os.path.isdir(_W5) and _W5 not in sys.path:
    sys.path.insert(0, _W5)

FINGERS = ["thumb", "index", "middle", "ring", "pinky"]
MANO_JOINTS = {
    "thumb": ["thumb_cmc", "thumb_mcp", "thumb_ip"],
    "index": ["index_mcp", "index_pip", "index_dip"],
    "middle": ["middle_mcp", "middle_pip", "middle_dip"],
    "ring": ["ring_mcp", "ring_pip", "ring_dip"],
    "pinky": ["pinky_mcp", "pinky_pip", "pinky_dip"],
}
DEF_BASE = {"thumb": "DEF-thumb", "index": "DEF-f_index",
            "middle": "DEF-f_middle", "ring": "DEF-f_ring",
            "pinky": "DEF-f_pinky"}


def _norm(v):
    v = np.asarray(v, dtype=float)
    n = np.linalg.norm(v)
    return v / n if n > 1e-12 else v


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


def _axisangle(axis, angle):
    axis = _norm(axis)
    s = math.sin(angle / 2.0)
    return np.array([axis[0] * s, axis[1] * s, axis[2] * s,
                     math.cos(angle / 2.0)])


def _q2m(q):
    x, y, z, w = q
    return np.array([
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def _m2q(m):
    m = m / np.linalg.norm(m, axis=0)
    t = np.trace(m)
    if t > 0:
        s = np.sqrt(t + 1) * 2
        return np.array([(m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s,
                         (m[1, 0] - m[0, 1]) / s, s / 4])
    i = int(np.argmax(np.diag(m)))
    if i == 0:
        s = np.sqrt(1 + m[0, 0] - m[1, 1] - m[2, 2]) * 2
        return np.array([s / 4, (m[0, 1] + m[1, 0]) / s,
                         (m[0, 2] + m[2, 0]) / s, (m[2, 1] - m[1, 2]) / s])
    if i == 1:
        s = np.sqrt(1 + m[1, 1] - m[0, 0] - m[2, 2]) * 2
        return np.array([(m[0, 1] + m[1, 0]) / s, s / 4,
                         (m[1, 2] + m[2, 1]) / s, (m[0, 2] - m[2, 0]) / s])
    s = np.sqrt(1 + m[2, 2] - m[0, 0] - m[1, 1]) * 2
    return np.array([(m[0, 2] + m[2, 0]) / s, (m[1, 2] + m[2, 1]) / s,
                     s / 4, (m[1, 0] - m[0, 1]) / s])


def load_glb(path):
    raw = open(path, "rb").read()
    if raw[:4] != b"glTF":
        raise ValueError("not a GLB file")
    ln = struct.unpack("<I", raw[12:16])[0]
    js = json.loads(raw[20:20 + ln])
    off = 20 + ln
    blen = struct.unpack("<I", raw[off:off + 4])[0]
    btype = raw[off + 4:off + 8]
    if btype != b"BIN\x00":
        raise ValueError("GLB has no BIN chunk")
    bin_data = raw[off + 8:off + 8 + blen]
    return js, bin_data


def write_glb(path, js, bin_data):
    j = json.dumps(js, separators=(",", ":")).encode()
    j += b" " * ((4 - len(j) % 4) % 4)
    b = bin_data + b"\x00" * ((4 - len(bin_data) % 4) % 4)
    out = b"glTF" + struct.pack("<II", 2, 12 + 8 + len(j) + 8 + len(b))
    out += struct.pack("<I", len(j)) + b"JSON" + j
    out += struct.pack("<I", len(b)) + b"BIN\x00" + b
    open(path, "wb").write(out)


def world_rest(js):
    """node index -> (world rotation 3x3, world position) at rest."""
    nodes = js["nodes"]
    parent = {}
    for i, n in enumerate(nodes):
        for c in n.get("children", []):
            parent[c] = i
    cache = {}

    def rec(i):
        if i in cache:
            return cache[i]
        n = nodes[i]
        R = _q2m(np.array(n.get("rotation", [0, 0, 0, 1]), float))
        t = np.array(n.get("translation", [0, 0, 0]), float)
        if i in parent:
            Rp, tp = rec(parent[i])
            R = Rp @ R
            t = tp + Rp @ t
        cache[i] = (R, t)
        return R, t

    return {i: rec(i) for i in range(len(nodes))}


def calibrate(js, side="R"):
    """Per DEF finger bone: rest local quat, rest flexion (rad), local
    bend axis. All measured from this GLB's rest pose."""
    nodes = js["nodes"]
    name2idx = {n.get("name", ""): i for i, n in enumerate(nodes)}
    wr = world_rest(js)
    # Palm frame in world: from DEF-hand rest orientation. X = index->pinky
    # (DEF local -Z for L, +Z for R — mirrored), Y = DEF local Y (along
    # fingers), Z = X x Y (palm normal).
    Rh, _ = wr[name2idx[f"DEF-hand.{side}"]]
    s = 1.0 if side == "R" else -1.0
    X = Rh @ np.array([0.0, 0.0, s])
    Y = Rh[:, 1]
    Z = _norm(np.cross(X, Y))
    cal = {}
    for finger in FINGERS:
        base = DEF_BASE[finger]
        for k in (1, 2, 3):
            name = f"{base}.0{k}.{side}"
            i = name2idx[name]
            node = nodes[i]
            q_rest = np.array(node.get("rotation", [0, 0, 0, 1]), float)
            Rw, tw = wr[i]
            # bone direction (world): local +Y is the bone axis (verified)
            bone_dir = Rw[:, 1]
            # parent segment direction: the parent bone's world dir
            parent_name = None
            for j, n in enumerate(nodes):
                if i in n.get("children", []):
                    parent_name = n.get("name", "")
            Rp, _ = wr[[j for j, n in enumerate(nodes)
                        if i in n.get("children", [])][0]]
            parent_dir = Rp[:, 1]
            rest_flex = float(np.arccos(np.clip(
                np.dot(parent_dir, bone_dir), -1, 1)))
            # Hinge axis: perpendicular to the plane containing the
            # PARENT segment and this bone (NOT to the palm-normal
            # plane). Rotating about this axis changes the
            # parent-child angle 1:1. The palm-normal axis
            # cross(bone_dir, Z_palm) is wrong for the thumb — its
            # parent (ORG-palm.01) sits 41 deg off the flexion plane,
            # so a palm-normal rotation swings the thumb out of plane
            # instead of flexing it (measured: joint-0 err 47.8 deg
            # with the palm-normal axis, 0.001 deg with the hinge
            # axis). Always the true hinge axis — even at 0.3 deg rest
            # angle the cross product is well-defined in float64.
            axis_world = _norm(np.cross(parent_dir, bone_dir))
            axis_local = Rw.T @ axis_world
            cal[name] = {"node": i, "q_rest": q_rest,
                         "rest_flexion_rad": rest_flex,
                         "axis_local": axis_local,
                         "bone_dir_world": bone_dir,
                         "parent": parent_name}
    return cal


def bake_fingers(glb_path, cleaned_path, out_path, side="R",
                 clip_name="hook_hands_w6", sidecar_path=None):
    js, bin_data = load_glb(glb_path)
    doc = json.load(open(cleaned_path))
    curls = np.array(doc["curls_rad"])  # (T,5,3) rad
    T = len(curls)
    fps = float(doc.get("fps", 30.0))
    cal = calibrate(js, side)
    # Bake rotations per DEF bone.
    bone_quats = {}  # node name -> (T,4)
    for fi, finger in enumerate(FINGERS):
        for j in range(3):
            name = f"{DEF_BASE[finger]}.0{j + 1}.{side}"
            c = cal[name]
            delta = curls[:, fi, j] - c["rest_flexion_rad"]
            qs = np.zeros((T, 4))
            for t in range(T):
                qd = _axisangle(c["axis_local"], float(delta[t]))
                q = _qmul(c["q_rest"], qd)
                qs[t] = q / np.linalg.norm(q)
            bone_quats[name] = qs
    # Append animation data to the BIN chunk.
    times = (np.arange(T, dtype=np.float32) / fps)
    buf = bytearray(bin_data)
    base_off = len(bin_data)

    def _pad(n):
        return (4 - n % 4) % 4

    def _append(arr):
        nonlocal base_off
        b = np.ascontiguousarray(arr).tobytes()
        off = base_off
        buf.extend(b)
        buf.extend(b"\x00" * _pad(len(b)))
        base_off += len(b) + _pad(len(b))
        return off

    times_off = _append(times)
    js.setdefault("bufferViews", [])
    js.setdefault("accessors", [])
    js.setdefault("animations", [])
    times_bv = len(js["bufferViews"])
    js["bufferViews"].append({"buffer": 0, "byteOffset": times_off,
                              "byteLength": len(times) * 4})
    times_acc = len(js["accessors"])
    js["accessors"].append({"bufferView": times_bv, "componentType": 5126,
                            "count": T, "type": "SCALAR",
                            "min": [0.0], "max": [float(times[-1])]})
    samplers, channels = [], []
    for name, qs in bone_quats.items():
        off = _append(qs.astype(np.float32))
        bv = len(js["bufferViews"])
        js["bufferViews"].append({"buffer": 0, "byteOffset": off,
                                  "byteLength": T * 16})
        acc = len(js["accessors"])
        js["accessors"].append({"bufferView": bv, "componentType": 5126,
                                "count": T, "type": "VEC4"})
        samplers.append({"input": times_acc, "output": acc,
                         "interpolation": "LINEAR"})
        channels.append({"sampler": len(samplers) - 1,
                         "target": {"node": cal[name]["node"],
                                    "path": "rotation"}})
    js["animations"].append({
        "name": clip_name, "samplers": samplers, "channels": channels,
        "extras": {"retarget": "noamp", "fingers": "hook-take-curls",
                   "source": os.path.basename(cleaned_path),
                   "side": side, "fps": fps, "frames": T,
                   "plant": "f161-350",
                   "note": "first MOCAP clip with real finger joints; "
                           "L hand ships still (no hand data in take)"}})
    js["buffers"] = [{"byteLength": len(buf)}]
    write_glb(out_path, js, bytes(buf))
    # ---- Verification: re-read the baked file, FK-check angles ----
    js2, bin2 = load_glb(out_path)
    assert len(js2["animations"]) == len(js["animations"])
    assert js2["animations"][0]["name"] == "AUTHORED_idle_60"
    assert len(js2["animations"][0]["channels"]) == 2183, \
        "existing animation changed by the bake"
    # Decode baked rotations and FK the finger chains at sampled frames.
    nodes2 = js2["nodes"]
    anim = js2["animations"][-1]
    assert anim["name"] == clip_name
    rot = {}  # node idx -> (T,4)
    for ch, smp in zip(anim["channels"], anim["samplers"]):
        acc = js2["accessors"][smp["output"]]
        bv = js2["bufferViews"][acc["bufferView"]]
        off = bv.get("byteOffset", 0)
        arr = np.frombuffer(bin2, dtype=np.float32, count=T * 4,
                            offset=off).reshape(T, 4)
        rot[ch["target"]["node"]] = arr
    wr2 = world_rest(js2)
    # FK: world pos/R per node with baked rotations substituted.
    parent = {}
    for i, n in enumerate(nodes2):
        for c in n.get("children", []):
            parent[c] = i

    def fk_frame(t):
        cache = {}

        def rec(i):
            if i in cache:
                return cache[i]
            n = nodes2[i]
            q = rot[i][t] if i in rot else np.array(
                n.get("rotation", [0, 0, 0, 1]), float)
            R = _q2m(q)
            tr = np.array(n.get("translation", [0, 0, 0]), float)
            if i in parent:
                Rp, tp = rec(parent[i])
                R = Rp @ R
                tr = tp + Rp @ tr
            cache[i] = (R, tr)
            return R, tr

        return {i: rec(i) for i in range(len(nodes2))}

    name2idx = {n.get("name", ""): i for i, n in enumerate(nodes2)}
    max_err = 0.0
    worst = None
    for t in range(0, T, 10):
        fk = fk_frame(t)
        for fi, finger in enumerate(FINGERS):
            # joint positions: .01/.02/.03 heads + tip
            pts = []
            for k in (1, 2, 3):
                _, p = fk[name2idx[f"{DEF_BASE[finger]}.0{k}.{side}"]]
                pts.append(p)
            R3, p3 = fk[name2idx[f"{DEF_BASE[finger]}.03.{side}"]]
            # tip length = .02 segment length (same convention as calibration)
            _, p2 = fk[name2idx[f"{DEF_BASE[finger]}.02.{side}"]]
            tip_len = float(np.linalg.norm(p3 - p2))
            pts.append(p3 + R3[:, 1] * tip_len)
            # inter-segment angles at joints 1,2 (joint 0 needs the
            # parent segment, checked separately below). The segment
            # OUT of joint 2 is the .03 bone's own direction (R3[:,1]),
            # NOT the vector to the tip point — the tip point mixes
            # the .02 and .03 directions and biases the angle.
            for j in (1, 2):
                vin = _norm(pts[j] - pts[j - 1])
                if j == 1:
                    vout = _norm(pts[j + 1] - pts[j])
                else:
                    R3v, _ = fk[name2idx[f"{DEF_BASE[finger]}.03.{side}"]]
                    vout = R3v[:, 1]
                ang = float(np.degrees(np.arccos(
                    np.clip(np.dot(vin, vout), -1, 1))))
                want = float(np.degrees(curls[t, fi, j]))
                err = abs(ang - want)
                if err > max_err:
                    max_err, worst = err, (t, finger, j, ang, want)
    # Joint 0: parent ORG-palm direction vs .01 direction.
    max_err0 = 0.0
    worst0 = None
    for t in range(0, T, 10):
        fk = fk_frame(t)
        for fi, finger in enumerate(FINGERS):
            pidx = name2idx[f"{DEF_BASE[finger]}.01.{side}"]
            par = [j for j, n in enumerate(nodes2)
                   if pidx in n.get("children", [])][0]
            Rp, _ = fk[par]
            R1, p1 = fk[pidx]
            _, p2 = fk[name2idx[f"{DEF_BASE[finger]}.02.{side}"]]
            ang = float(np.degrees(np.arccos(np.clip(
                np.dot(Rp[:, 1], _norm(p2 - p1)), -1, 1))))
            want = float(np.degrees(curls[t, fi, 0]))
            err = abs(ang - want)
            if err > max_err0:
                max_err0, worst0 = err, (t, finger, ang, want)
    report = {
        "clip": clip_name, "frames": T, "fps": fps, "side": side,
        "channels": len(channels),
        "existing_animation_preserved": {
            "name": "AUTHORED_idle_60",
            "channels": len(js2["animations"][0]["channels"])},
        "fk_round_trip_max_err_deg_joints12": max_err,
        "fk_round_trip_worst_joints12": worst,
        "fk_round_trip_max_err_deg_joint0": max_err0,
        "fk_round_trip_worst_joint0": worst0,
        "rest_flexion_deg": {
            f"{finger}{j + 1}": round(float(np.degrees(
                cal[f"{DEF_BASE[finger]}.0{j + 1}.{side}"]["rest_flexion_rad"])), 2)
            for finger in FINGERS for j in range(3)},
        "out_size_bytes": os.path.getsize(out_path),
    }
    if sidecar_path:
        plant = doc.get("plant", [])
        wrist = np.array(doc["wrist"])
        idx = [i for i, p in enumerate(plant) if p]
        sc = {
            "clip": clip_name, "side": side,
            "hand_plant": {
                "window": [161, 350], "plant_frames": len(idx),
                "anchor_track_units": [float(v) for v in
                                      np.median(wrist[idx], axis=0)]
                if idx else None,
                "wrist_pinned": "wrist series in the cleaned doc is the "
                                "plant-pinned series (hands_pipeline "
                                "stage 3)"},
            "arm_ik": {
                "status": "NOT RUN on this take",
                "reason": "render_data_hook_r4.json carries no "
                          "shoulder/elbow joint positions; solve_arm_chain "
                          "(footlock.py, two-bone IK, unit-tested in W5) "
                          "runs when a take carries them. Never invent a "
                          "shoulder.",
                "function": "footlock.solve_arm_chain(shoulder, elbow, "
                            "wrist, wrist_target, pole_dir)"},
            "retarget": "noamp — no amplification code path; finger "
                        "rotations are the measured curls 1:1 plus the "
                        "rest-pose delta.",
            "left_hand": "no channels — no hand data in this take; "
                         "ships still, honestly.",
        }
        json.dump(sc, open(sidecar_path, "w"), indent=1)
        report["sidecar"] = sidecar_path
    return report


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("glb")
    ap.add_argument("cleaned")
    ap.add_argument("out")
    ap.add_argument("--side", default="R")
    ap.add_argument("--name", default="hook_hands_w6")
    ap.add_argument("--sidecar", default=None)
    a = ap.parse_args()
    print(json.dumps(bake_fingers(a.glb, a.cleaned, a.out, a.side,
                                  a.name, a.sidecar), indent=1))
