#!/usr/bin/env python3
"""Rigify + Wiggle 2 check, Blender-free self-test.
Rigify ships with Blender (meta-rig -> Generate -> DEF-bone skinning).
Wiggle 2 is a jiggle add-on (stiffness/damping on bones).
Neither was run in Blender here (no Blender on this VM): this script tests
only the TABLES that a Blender run will use -- jiggle chains present, and
the profile numbers clamped. Run: python3 rigify-wiggle-check.py --selftest
"""
import sys

JIGGLE_CHAINS = {
    "chest": ["spine", "chest"],
    "belly": ["spine", "belly"],
    "hips": ["hips"],
    "hair": ["head", "hair"],
    "tail": ["hips", "tail"],
}


def profile_for(bulk):
    bulk = max(0, min(100, bulk))
    return {"stiffness": round(160 - bulk * 0.9), "damping": round(8 + bulk * 0.08, 1)}


def selftest():
    assert "chest" in JIGGLE_CHAINS and "tail" in JIGGLE_CHAINS
    assert profile_for(50)["stiffness"] == 115
    assert profile_for(0)["stiffness"] == 160
    assert profile_for(100)["damping"] == 16.0
    print("rigify-wiggle-check SELFTEST PASS (tables only; Blender run still to do)")
    return 0


if __name__ == "__main__":
    sys.exit(selftest() if "--selftest" in sys.argv else 0)
