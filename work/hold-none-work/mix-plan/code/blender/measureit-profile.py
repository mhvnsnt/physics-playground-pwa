#!/usr/bin/env python3
"""MeasureIt-pattern measurement, Blender-free self-test.
MeasureIt is Blender's bundled, GPL add-on for viewport measurements
(vertex-to-vertex, object-to-object, saved in the .blend file).
It was NOT run in Blender here (no Blender on this VM). This script tests
the same MATH on plain point data: distance between two named points, and
a proportion ratio (part / height). The Blender step is: enable MeasureIt,
add the same segments in the viewport, compare numbers.
Run: python3 measureit-profile.py --selftest
"""
import math
import sys


def distance(a, b):
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))


def ratio(part, whole):
    if whole == 0:
        raise ValueError("whole must not be 0")
    return part / whole


def selftest():
    assert abs(distance((0, 0, 0), (3, 4, 0)) - 5.0) < 1e-9
    assert abs(ratio(1, 2) - 0.5) < 1e-9
    try:
        ratio(1, 0)
        raise AssertionError("ratio(1,0) should have raised")
    except ValueError:
        pass
    print("measureit-profile SELFTEST PASS (math only; Blender MeasureIt run still to do)")
    return 0


if __name__ == "__main__":
    sys.exit(selftest() if "--selftest" in sys.argv else 0)
