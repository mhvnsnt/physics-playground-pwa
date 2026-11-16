#!/usr/bin/env python3
"""Leg debug probe for the 471 v3 bake. Dumps thigh/shin/foot bone
rotations (local euler) and foot world positions at a few W1 frames,
to find why the feet are asymmetric (L in the air, R under the floor).
Usage:
  blender --background <baked.blend> --python probe_471_legs.py -- \
    --action RETARGETED_TOP15_v471_pond_v3 --frames 1868,1970,2103
"""
import argparse, json, math, sys
import bpy
from mathutils import Vector

def parse():
    argv = sys.argv[sys.argv.index("--") + 1:]
    p = argparse.ArgumentParser()
    p.add_argument("--action", required=True)
    p.add_argument("--frames", default="1868,1970,2103")
    p.add_argument("--armature", default="tsuyu rig")
    return p.parse_args(argv)

a = parse()
arm = bpy.data.objects.get(a.armature)
act = bpy.data.actions.get(a.action)
arm.animation_data_create()
arm.animation_data.action = act
scene = bpy.context.scene
scene.render.fps = 30
pb = arm.pose.bones

def head_world(name):
    b = pb.get(name)
    return tuple(round(v, 3) for v in (arm.matrix_world @ b.head)) if b else None

def rot(name):
    b = pb.get(name)
    if b is None:
        return None
    e = b.rotation_euler
    return tuple(round(math.degrees(v), 1) for v in e)

for f in [int(x) for x in a.frames.split(",")]:
    scene.frame_set(f)
    bpy.context.view_layer.update()
    print("FRAME %d" % f)
    for n in ["thigh.L", "thigh.R", "shin.L", "shin.R", "foot.L", "foot.R"]:
        print("  %-8s rot_euler_deg=%s head=%s" % (n, rot(n), head_world(n)))
    print("  Root rot=%s loc=%s" % (rot("Root"), tuple(round(v, 3) for v in pb["Root"].location)))
    print("  spine.001 rot=%s head=%s" % (rot("spine.001"), head_world("spine.001")))
