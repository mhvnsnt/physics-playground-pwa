#!/usr/bin/env python3
"""Diffeomorphic / MHX name-table check, Blender-free self-test.
Diffeomorphic imports a DAZ figure Jay owns into Blender and can convert
its rig to MHX or Rigify. DAZ content itself is SKIPPED until ownership is
proven item by item (see mix plan) -- this script tests only the MHX bone
name table, not any DAZ import. Run: python3 diffeomorphic-mhx-check.py --selftest
"""
import sys

MHX_CORE = ["pelvis", "spine", "chest", "neck", "head",
            "thigh.L", "shin.L", "foot.L", "thigh.R", "shin.R", "foot.R",
            "upper_arm.L", "forearm.L", "hand.L", "upper_arm.R", "forearm.R", "hand.R"]


def coverage(bone_list):
    have = set(bone_list)
    hit = [b for b in MHX_CORE if b in have]
    return len(hit) / len(MHX_CORE)


def selftest():
    assert coverage(MHX_CORE) == 1.0
    assert coverage(["pelvis", "head"]) < 0.2
    print("diffeomorphic-mhx-check SELFTEST PASS (table only; add-on + import still to do)")
    return 0


if __name__ == "__main__":
    sys.exit(selftest() if "--selftest" in sys.argv else 0)
