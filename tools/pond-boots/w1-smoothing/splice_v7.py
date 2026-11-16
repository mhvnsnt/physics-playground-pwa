#!/usr/bin/env python3
"""Splice the v7 blocks into retarget_top15_v7.py (bottom-up, asserted)."""
import sys

path = "/home/hatch/workspace/models-do-top15/scripts/retarget_top15_v7.py"
lines = open(path).read().split("\n")

def block(name):
    return open("/home/hatch/workspace/pond-boots-work/w1-smoothing/"
                 + name).read().rstrip("\n").split("\n")

def check(idx, frag, what):
    assert frag in lines[idx], "MISMATCH %s: line %d is %r" % (
        what, idx + 1, lines[idx])
    print("ok %s @ line %d" % (what, idx + 1))

# 3b: spine/chest set_rot calls + pairs loop -> v7 loop block (lines 770-805)
check(769, 'set_rot("spine", bend, axis=lax["spine_bend"])', "3b start")
check(772, 'pairs = [("upperArm_L"', "3b pairs")
check(804, "pass", "3b end")
lines[769:805] = block("v7_block_loop.py")

# 3a: delete set_rot def (lines 691-694)
check(690, "def set_rot(job, val, axis=1, clamp=2.0 * math.pi):", "3a start")
check(693, "b.rotation_euler[axis] = max(-clamp, min(clamp, val))", "3a end")
del lines[690:694]

# 2: insert setup block before the action creation (line 673, now 669 after 3a)
idx = next(i for i, l in enumerate(lines)
           if l.startswith("    action = bpy.data.actions.new(name=a.action)"))
print("ok setup insert @ line %d" % (idx + 1))
lines[idx:idx] = block("v7_block_setup.py") + [""]

# 1: precompute block replaces _pelvis_img..meds (lines 443-627)
i0 = next(i for i, l in enumerate(lines) if l.startswith("    _pelvis_img = {}"))
i1 = next(i for i, l in enumerate(lines)
          if l.startswith("    # face rows keyed by source frame"))
print("ok precompute splice lines %d..%d" % (i0 + 1, i1))
lines[i0:i1] = block("v7_block_precompute.py") + [""]

open(path, "w").write("\n".join(lines))
print("wrote", path, len(lines), "lines")
