#!/usr/bin/env python3
"""Unit tests for hands_pipeline.py — synthetic ground truth known."""
import sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.expanduser("~/workspace/_ceiling-100-20261116/build/w5-mocap-pipeline/staging/mocap-cleanup"))
import hands_pipeline as hp
import hands_solve

# 1. Straight hand: all curls 0 -> all flexion 0, all quats unit length
curls = np.zeros((5, 5, 3))
mano = hp.curls_to_mano(curls)
for j, q in mano["quats"].items():
    assert abs(np.linalg.norm(q[0]) - 1.0) < 1e-9, j
    assert abs(mano["flexion_deg"][j][0]) < 1e-9, j
sk = hp.fk_hand_skeleton(curls)
assert np.allclose(hp.fk_flexion_angles(sk), 0, atol=1e-6)
print("1. straight hand PASS")

# 2. Curled index PIP 90 deg, rest straight -> FK angles match input
curls = np.zeros((5, 5, 3))
curls[:, 1, 1] = np.radians(90.0)  # index PIP
curls[:, 1, 2] = np.radians(45.0)  # index DIP
sk = hp.fk_hand_skeleton(curls)
rt = hp.fk_flexion_angles(sk)
assert abs(rt[0, 1, 1] - 90.0) < 1e-6, rt[0, 1, 1]
assert abs(rt[0, 1, 2] - 45.0) < 1e-6, rt[0, 1, 2]
assert abs(rt[0, 1, 0]) < 1e-6
print("2. curled index FK round-trip PASS (PIP 90, DIP 45)")

# 3. Cross-check vs W5 hands_solve.solve_hand: feed the FK skeleton
# (MediaPipe 21-pt layout, palm frame, mm) as landmarks; solve_hand
# must return the same flexion angles (within 1 deg — solve_hand walks
# the same parent-relative chain).
# NOTE on joint 0: solve_hand measures the first joint against a
# DIFFERENT reference than the curls do — palm-Y for fingers,
# wrist->CMC for the thumb — while curls[0] is measured against the
# finger's own rest base direction. So joint 0's expected solve_hand
# value is the angle between solve_hand's reference and the
# curl-rotated base direction, not curl[0] itself. Joints 1,2 compare
# directly.
def _ang(a, b):
    return float(np.degrees(np.arccos(np.clip(
        np.dot(a / np.linalg.norm(a), b / np.linalg.norm(b)), -1, 1))))
for t in (0, 2):
    lm = sk[t] / 1000.0  # metres; scale cancels in angle math
    solved = hands_solve.solve_hand(lm)
    palm_y = lm[9] - lm[0]
    palm_y = palm_y / np.linalg.norm(palm_y)
    for fi, finger in enumerate(hp.FINGERS):
        axis = np.cross(hp.ADRI_HAND_R["base_dir"][finger], [0, 0, 1.0])
        axis = axis / np.linalg.norm(axis)
        d0 = np.array(hp.ADRI_HAND_R["base_dir"][finger], float)
        q = hp._axisangle(axis, hp.FLEX_SIGN[finger] * curls[t, fi, 0])
        seg0 = hp._qrot(q, d0)
        ref = palm_y if finger != "thumb" else lm[1] / np.linalg.norm(lm[1])
        want0 = _ang(ref, seg0)
        got0 = solved["flexion_deg"][hp.MANO_JOINTS[finger][0]]
        assert abs(got0 - want0) < 1.0, (finger, "joint0", got0, want0)
        for j in (1, 2):
            joint = hp.MANO_JOINTS[finger][j]
            got = solved["flexion_deg"][joint]
            want = float(np.degrees(curls[t, fi, j]))
            assert abs(got - want) < 1.0, (finger, joint, got, want)
print("3. hands_solve.solve_hand cross-check PASS (flexion within 1 deg)")

# 4. Flexion curls the fingertip toward the palm (+Z side): curled
# middle tip z must exceed straight tip z, and tip-to-palm-centre
# distance must shrink.
straight = hp.fk_hand_skeleton(np.zeros((1, 5, 3)))[0]
curled = hp.fk_hand_skeleton(np.tile(np.radians(60.0), (1, 5, 3)))[0]
mid_tip_s, mid_tip_c = straight[1 + 2 * 4 + 3], curled[1 + 2 * 4 + 3]
assert mid_tip_c[2] > mid_tip_s[2], (mid_tip_s, mid_tip_c)
centre = np.array([0.0, 40.0, 0.0])
assert np.linalg.norm(mid_tip_c - centre) < np.linalg.norm(mid_tip_s - centre)
print("4. flexion direction (toward palm) PASS")
print("ALL HANDS_PIPELINE UNIT TESTS PASS")
