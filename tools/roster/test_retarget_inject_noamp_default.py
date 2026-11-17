#!/usr/bin/env python3
"""Regression test — C-32: retarget_inject.py defaults to NO-AMP, primaries-only.

The old default amplified near-frozen primaries (AMP_KEYS: head 2.8x, neck 1.6x,
hands 2.2x, chest 1.4x, spine2 1.3x) and invented twist / spine-follow /
finger-curl (sin-phase) / toe secondary channels from primaries. Any lane
reusing the upstream tool unmodified re-injected the R4 defect.

This test builds two minimal synthetic GLBs (source clip + target rig) and
runs the tool three ways:
  1. DEFAULT (no flags): head channel must equal the source head channel
     (0.000 deviation — no amplification), and the output must carry ZERO
     secondary channels even though the target rig HAS twist / finger / toe
     nodes that the old default would have filled.
  2. --amp: the nearly-frozen head channel MUST be amplified (proves the
     opt-in path still works and the default run above is not a no-op).
  3. --allow-secondary: secondary channels MUST appear (proves the opt-in
     path still works).

Run: python3 test_retarget_inject_noamp_default.py  (cwd = tools/roster/)
Exit 0 = pass, 1 = fail. No network, no Blender, no real model needed.
"""
import json
import math
import os
import struct
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(HERE, "retarget_inject.py")
sys.path.insert(0, HERE)
from measure_glb import load, acc  # noqa: E402

# Mixamo names — every one matches a pattern in retarget_inject.pats().
PRIMARY_NAMES = [
    "Hips", "Spine", "Spine1", "Spine2", "Neck", "Head",
    "LeftShoulder", "LeftArm", "LeftForeArm", "LeftHand",
    "RightShoulder", "RightArm", "RightForeArm", "RightHand",
    "LeftUpLeg", "LeftLeg", "LeftFoot",
    "RightUpLeg", "RightLeg", "RightFoot",
]
# Nodes the OLD default would have filled as secondaries.
SECONDARY_NAMES = [
    "DEF-upper_arm.L.001",   # twist
    "DEF-upper_arm.R.001",   # twist
    "f_index.01.L", "f_middle.01.L", "f_ring.01.L", "f_pinky.01.L",  # fingers
    "thumb.01.L", "thumb.01.R",                                       # thumbs
    "toe.L", "toe.R",                                                  # toes
    "chestUpper",                                                      # spine follow
]
FPS = 30.0
NFRAMES = 10
HEAD_DEG = 1.0  # nearly-frozen head: deviation 1-cos(0.5deg) ~ 3.8e-5 < 0.02 -> AMP fires


def _quat_x(deg):
    h = math.radians(deg) / 2.0
    return np.array([math.sin(h), 0.0, 0.0, math.cos(h)])


def _glb(path, node_names, anim_rots=None, anim_name="TEST"):
    """Minimal GLB: nodes + one skin + optional one rotation animation."""
    nodes = [{"name": n} for n in node_names]
    # Chain: Hips->Spine->Spine1->Spine2->Neck->Head; shoulders/legs hang off Hips.
    children = {
        0: [1, 6, 10, 14, 17],
        1: [2], 2: [3], 3: [4], 4: [5],
        6: [7], 7: [8], 8: [9],
        10: [11], 11: [12], 12: [13],
        14: [15], 15: [16],
        17: [18], 18: [19],
    }
    for i, ch in children.items():
        nodes[i]["children"] = ch
    js = {
        "asset": {"version": "2.0", "generator": "l5a-c32-test"},
        "nodes": nodes,
        "skins": [{"joints": list(range(len(node_names)))}],
        "buffers": [{"byteLength": 0}],
        "bufferViews": [],
        "accessors": [],
        "animations": [],
    }
    binb = bytearray()

    def add(arr, typ):
        nonlocal binb
        while len(binb) % 4:
            binb.append(0)
        off = len(binb)
        data = np.asarray(arr, dtype="<f4").tobytes()
        binb.extend(data)
        js["bufferViews"].append({"buffer": 0, "byteOffset": off, "byteLength": len(data)})
        js["accessors"].append({"bufferView": len(js["bufferViews"]) - 1,
                                "componentType": 5126, "count": len(arr), "type": typ})
        return len(js["accessors"]) - 1

    if anim_rots is not None:
        times = np.linspace(0, (NFRAMES - 1) / FPS, NFRAMES)
        ti = add(times.reshape(-1, 1), "SCALAR")
        anim = {"name": anim_name, "channels": [], "samplers": []}
        for ni, rots in anim_rots.items():
            oi = add(np.asarray(rots, dtype=float), "VEC4")
            anim["samplers"].append({"input": ti, "output": oi, "interpolation": "LINEAR"})
            anim["channels"].append({"sampler": len(anim["samplers"]) - 1,
                                     "target": {"node": ni, "path": "rotation"}})
        js["animations"].append(anim)
    js["buffers"][0]["byteLength"] = len(binb)
    jb = json.dumps(js, separators=(",", ":")).encode()
    while len(jb) % 4:
        jb += b" "
    total = 12 + 8 + len(jb) + 8 + len(binb)
    with open(path, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, total))
        f.write(struct.pack("<II", len(jb), 0x4E4F534A))
        f.write(jb)
        f.write(struct.pack("<II", len(binb), 0x004E4942))
        f.write(binb)


def _angle_deg(q):
    q = np.asarray(q, dtype=float)
    q = q / np.linalg.norm(q)
    return math.degrees(2.0 * math.acos(min(1.0, abs(q[3]))))


def _head_angles(path):
    js, b = load(path)
    anim = js["animations"][0]
    head_node = next(i for i, n in enumerate(js["nodes"]) if n.get("name") == "Head")
    for ch in anim["channels"]:
        if ch["target"]["node"] == head_node and ch["target"]["path"] == "rotation":
            v = acc(js, b, anim["samplers"][ch["sampler"]]["output"])
            return [_angle_deg(q) for q in v]
    raise AssertionError("no Head rotation channel in output")


def _channel_nodes(path):
    js, _ = load(path)
    anim = js["animations"][0]
    return {ch["target"]["node"] for ch in anim["channels"]}, anim["extras"]


def _run(args, cwd):
    r = subprocess.run([sys.executable, TOOL] + args, cwd=cwd,
                       capture_output=True, text=True)
    return r


def main():
    import tempfile
    failures = []
    with tempfile.TemporaryDirectory() as td:
        src = os.path.join(td, "src.glb")
        tgt = os.path.join(td, "tgt.glb")
        head_q = _quat_x(HEAD_DEG)
        ident = np.array([0.0, 0.0, 0.0, 1.0])
        rots = {i: [head_q if PRIMARY_NAMES[i] == "Head" else ident] * NFRAMES
                for i in range(len(PRIMARY_NAMES))}
        _glb(src, PRIMARY_NAMES, rots)
        _glb(tgt, PRIMARY_NAMES + SECONDARY_NAMES)

        # 1. DEFAULT — no flags.
        out_def = os.path.join(td, "out_default.glb")
        r = _run([src, "TEST", tgt, out_def, "--fps", "30"], HERE)
        if r.returncode != 0:
            print("DEFAULT RUN FAILED:\n", r.stdout, r.stderr)
            return 1
        print("default stdout:", r.stdout.strip().replace("\n", " | "))
        def_nodes, def_extras = _channel_nodes(out_def)
        n_prim = len(PRIMARY_NAMES)
        if len(def_nodes) != n_prim:
            failures.append(f"DEFAULT: {len(def_nodes)} channels, expected primaries-only {n_prim}")
        sec_names_out = {SECONDARY_NAMES[i - n_prim] for i in def_nodes if i >= n_prim}
        if sec_names_out:
            failures.append(f"DEFAULT: secondary channels present: {sorted(sec_names_out)}")
        if def_extras.get("secondary", {}).get("secondary", -1) != 0:
            failures.append(f"DEFAULT: extras.secondary != 0: {def_extras.get('secondary')}")
        def_angles = _head_angles(out_def)
        def_max = max(def_angles)
        if abs(def_max - HEAD_DEG) > 0.05:
            failures.append(f"DEFAULT: head angle {def_max:.3f} deg, expected {HEAD_DEG} (un-amplified)")
        print(f"DEFAULT: channels={len(def_nodes)} (primaries {n_prim}), "
              f"secondary={def_extras.get('secondary')}, head max angle={def_max:.3f} deg")

        # 2. --amp — the old amplification must still fire when opted in.
        out_amp = os.path.join(td, "out_amp.glb")
        r = _run([src, "TEST", tgt, out_amp, "--fps", "30", "--amp"], HERE)
        if r.returncode != 0:
            print("AMP RUN FAILED:\n", r.stdout, r.stderr)
            return 1
        amp_angles = _head_angles(out_amp)
        amp_max = max(amp_angles)
        if amp_max < 2.0 * HEAD_DEG:
            failures.append(f"--amp: head angle {amp_max:.3f} deg, expected ~{2.8 * HEAD_DEG:.1f} (amplified)")
        print(f"--amp: head max angle={amp_max:.3f} deg (expected ~2.8x of {HEAD_DEG} deg)")

        # 3. --allow-secondary — secondaries must appear when opted in.
        out_sec = os.path.join(td, "out_secondary.glb")
        r = _run([src, "TEST", tgt, out_sec, "--fps", "30", "--allow-secondary"], HERE)
        if r.returncode != 0:
            print("SECONDARY RUN FAILED:\n", r.stdout, r.stderr)
            return 1
        sec_nodes, sec_extras = _channel_nodes(out_sec)
        if len(sec_nodes) <= n_prim:
            failures.append(f"--allow-secondary: {len(sec_nodes)} channels, expected > {n_prim}")
        if sec_extras.get("secondary", {}).get("secondary", 0) <= 0:
            failures.append(f"--allow-secondary: extras.secondary not > 0: {sec_extras.get('secondary')}")
        print(f"--allow-secondary: channels={len(sec_nodes)}, secondary={sec_extras.get('secondary')}")

    if failures:
        print("FAIL:")
        for f in failures:
            print(" -", f)
        return 1
    print("PASS: default is no-AMP + primaries-only; --amp and --allow-secondary opt-ins still work (C-32).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
