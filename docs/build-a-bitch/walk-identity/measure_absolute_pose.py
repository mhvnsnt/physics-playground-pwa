#!/usr/bin/env python3
"""Absolute-pose check for retargeted walk GLBs (Stream C, 2026-11-17).

WHY THIS EXISTS: measure_retarget.py PASSED all 6 defective lane-built
retargets (max residual <= 2.20 deg) because it verifies RELATIVE motion
transfer (directions after offset removal, FFT) — it is BLIND to a
constant absolute-pose offset baked into the retarget. The w3s4 defect
(head tilted back ~60 deg, abdomenLower folded ~87 deg, present at every
frame) passed every relative measure. This check reads the retarget GLB's
own animation tracks and compares each sampled local rotation against the
node's BASE (rest) rotation from the GLB JSON: the delta
inv(R_rest) * R(t) is exactly Blender's pose-bone rotation relative to
rest (validated: reproduces the Blender probe numbers on both the
defective w3s4 GLB and the clean walk1 control). A natural walk has
head/neck/spine deltas of a few degrees (walk1 control: head 2-6 deg,
neck 4-6 deg); a baked-in rest-offset defect shows as a large
NEAR-CONSTANT delta angle.

Usage:
  measure_absolute_pose.py <retarget.glb> <anim-name> <target.glb>
      [--frames 36 72 107] [--fps 24]
Prints per-bone median/max local-rot angle over the clip + the CONSTANT
component (angle of the sign-aligned mean quaternion of the local deltas)
+ a PASS/FAIL line: axial bones (hips/spine1/spine2/chest/neck/head)
must stay < 10 deg on the CONSTANT component for the retarget to be
called good. The gate is on the constant component, not the median or
max: the defect is a NEAR-CONSTANT baked-in offset (defective w3s4:
constant ~45-86 deg), while real gait motion oscillates around ~0
(walk1 control constants 0.09-0.22 deg; mean-mode w3s4 head 0.86 deg,
neck 0.13 deg — its median 11.56/max 34.56 deg is faithful source motion,
the subject looking around, not a defect). Median/max are reported
alongside for the record.
Exit 0 on PASS, 1 on FAIL.
"""
import math
import sys

import numpy as np

sys.path.insert(0, __file__.rsplit("/", 1)[0] +
                "/repo-files/docs/build-a-bitch/tools/mocap-cleanup")
from retarget_noamp import load, Rig, build_map, sample, ORDER, qmul, qinv

AXIAL = ["hips", "spine1", "spine2", "chest", "neck", "head"]
GATE_DEG = 10.0


def ang(q):
    return 2 * math.degrees(math.acos(
        max(-1.0, min(1.0, abs(q[3])))))


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("glb")
    ap.add_argument("anim")
    ap.add_argument("target")
    ap.add_argument("--fps", type=float, default=24)
    a = ap.parse_args()
    js, b = load(a.glb)
    tj, _tb = load(a.target)
    Tg = Rig(tj)
    tm = build_map(Tg, sorted({j for s in tj["skins"] for j in s["joints"]}))
    anim = next(x for x in js["animations"] if x.get("name") == a.anim)
    nodes = {tm[k] for k in ORDER if k in tm}
    _T, srot = sample(js, b, anim, nodes, a.fps)
    print(f"ABSOLUTE-POSE {a.glb.split('/')[-1]} anim={a.anim} "
          f"frames={len(_T)}")
    worst = 0.0
    worst_key = None
    for k in ORDER:
        if k not in tm or tm[k] not in srot:
            print(f"  {k:12s} NOT MAPPED")
            continue
        # Delta from the node's BASE (rest) rotation: this is Blender's
        # pose-bone rotation relative to rest. Raw track values alone
        # include the rest orientation itself (walk1 hips/spine1 read
        # ~180 deg raw, ~0 deg as a delta).
        r0 = np.array(js["nodes"][tm[k]].get("rotation", [0, 0, 0, 1.0]),
                      dtype=float)
        deltas = qmul(srot[tm[k]], np.tile(qinv(r0), (len(_T), 1)))
        deltas /= np.linalg.norm(deltas, axis=1, keepdims=True)
        angs = np.array([ang(q) for q in deltas])
        # Constant component: sign-aligned mean quaternion of the deltas.
        # A baked-in rest offset shows up here; oscillating gait motion
        # averages to ~0.
        ref = deltas[0]
        aligned = deltas.copy()
        aligned[np.einsum("ij,j->i", aligned, ref) < 0] *= -1
        const = ang(aligned.mean(axis=0) /
                    np.linalg.norm(aligned.mean(axis=0)))
        med = float(np.median(angs))
        mx = float(np.max(angs))
        gate = ""
        if k in AXIAL:
            gate = "PASS" if const < GATE_DEG else "FAIL"
            if const > worst:
                worst, worst_key = const, k
        print(f"  {k:12s} median {med:6.2f} deg  max {mx:6.2f} deg  "
              f"const {const:6.2f} deg  {gate}")
    ok = worst < GATE_DEG
    print(f"ABSOLUTE-POSE {'PASS' if ok else 'FAIL'}: worst axial "
          f"{worst_key} constant {worst:.2f} deg "
          f"(gate constant < {GATE_DEG} deg)")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
