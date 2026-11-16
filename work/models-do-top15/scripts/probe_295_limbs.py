#!/usr/bin/env python3
"""Limb-direction probe for the 295 v3 standing check. RUNS INSIDE BLENDER ONLY.
Dumps, at given frames, each limb bone's world Y-axis projected onto the
X-Z plane (the render image plane: camera on +Y), as an angle from straight
DOWN in degrees. + = toward world +X, - = toward world -X.
Compare against the source CSV's 2D segment angles (angle from down in the
image, + = toward image right). If the bake is correct, the baked angle
tracks the source angle (same sign, similar magnitude). If mirrored, the
baked angle is the NEGATION of the source angle.
Usage:
  blender --background <baked.blend> --python probe_295_limbs.py -- \
    --action RETARGETED_TOP15_v295_pond_v3 --frames 1,45,92
"""
import argparse, json, math, sys
import bpy
from mathutils import Vector

def parse():
    argv = sys.argv[sys.argv.index("--") + 1:]
    p = argparse.ArgumentParser()
    p.add_argument("--action", required=True)
    p.add_argument("--frames", default="1,45,92")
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

def bone_y_world(name):
    b = pb.get(name)
    if b is None:
        return None
    return (arm.matrix_world.to_3x3() @ b.matrix.to_3x3()
            @ Vector((0, 1, 0))).normalized()

def angle_from_down_xz(v):
    # project onto X-Z, angle from straight down (0,0,-1). + = toward +X.
    if v is None:
        return None
    wx, wz = v.x, v.z
    if abs(wx) < 1e-6 and abs(wz) < 1e-6:
        return None
    return round(math.degrees(math.atan2(wx, -wz)), 1)

out = {"action": a.action, "frames": {}}
for f in [int(x) for x in a.frames.split(",")]:
    scene.frame_set(f)
    bpy.context.view_layer.update()
    d = {}
    for n in ["upper_arm.L", "upper_arm.R", "forearm.L", "forearm.R",
              "thigh.L", "thigh.R", "shin.L", "shin.R"]:
        d[n] = angle_from_down_xz(bone_y_world(n))
    # spine + root for context
    d["spine.001"] = angle_from_down_xz(bone_y_world("spine.001"))
    rt = pb.get("Root")
    d["Root_rot_Y_deg"] = round(math.degrees(rt.rotation_euler[1]), 1) if rt else None
    out["frames"][f] = d
print("LIMBS295 " + json.dumps(out))
