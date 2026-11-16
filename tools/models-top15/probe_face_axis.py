#!/usr/bin/env python3
"""Face-axis probe (models-do-top15). RUNS INSIDE BLENDER ONLY, NO RENDER.
For each named pose bone, tries rotation +/-0.35 rad on each local axis
(X=0, Y=1, Z=2) and reports the bone-tail displacement in world space.
Blink = upper-lid tail moves DOWN (-Z); jaw open = jaw tail moves DOWN.
Usage:
  blender --background <blend> --python probe_face_axis.py -- \
    --bones "Head_eyelid_left_upper_1b,Head_eyelid_left_lower_1b,Jaw,Head_lip_corner_left"
"""
import argparse, json, sys

import bpy


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:]
    p = argparse.ArgumentParser()
    p.add_argument("--bones", required=True)
    p.add_argument("--scale", type=float, default=0.35)
    return p.parse_args(argv)


def main():
    a = parse_args()
    arm = next((o for o in bpy.data.objects if o.type == "ARMATURE"), None)
    if arm is None:
        raise SystemExit("no armature found")
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="POSE")
    pb = arm.pose.bones
    # Kiriko Genesis face bones are COPY_TRANSFORMS-driven from Rigify
    # DEF bones (same override as the limbs) — mute copy constraints in
    # this throwaway session so the tail-displacement probe measures the
    # bone's own rotation, not the constraint source.
    for b in pb:
        for c in b.constraints:
            if c.type in ("COPY_TRANSFORMS", "COPY_LOCATION",
                          "COPY_ROTATION"):
                c.mute = True
    out = {}
    for name in [x.strip() for x in a.bones.split(",") if x.strip()]:
        b = pb.get(name)
        if b is None:
            out[name] = "MISSING"
            continue
        b.rotation_mode = "XYZ"
        base = (arm.matrix_world @ b.tail).copy()
        res = {}
        for axis in range(3):
            for sign in (1, -1):
                b.rotation_euler = (0, 0, 0)
                b.rotation_euler[axis] = sign * a.scale
                bpy.context.view_layer.update()
                tail = arm.matrix_world @ b.tail
                d = tail - base
                res["axis%d%s" % (axis, "+" if sign > 0 else "-")] = [
                    round(d[0], 4), round(d[1], 4), round(d[2], 4)]
        b.rotation_euler = (0, 0, 0)
        out[name] = res
    bpy.ops.object.mode_set(mode="OBJECT")
    print("FACE_AXIS_PROBE " + json.dumps(out))


main()
