#!/usr/bin/env python3
"""Spine-axis probe for the v5 Root/spine split. RUNS INSIDE BLENDER ONLY.
In the rest pose, rotate the Root about local axis 1 (the v4 tip axis) and
the spine.001 about local axes 0 and 2, and measure the spine.001 bone's
world Y-axis projected onto X-Z (angle from straight down, atan2(wx, -wz)
— the SAME convention as probe_sign.py / probe_295_limbs.py).
Question: which spine local axis tips the torso in the image plane, and
does +rotation on it move the probe angle the SAME way as +rotation on
the Root's axis 1 (same sign per radian)? That decides the sign of the
spine term in the v5 split.
Usage:
  blender --background <pond_boots_work.blend> --python probe_spine_axis.py --
"""
import json, math
import bpy
from mathutils import Vector

ARMATURE = "tsuyu rig"
arm = bpy.data.objects.get(ARMATURE)
if arm is None:
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode="POSE")
pb = arm.pose.bones
for b in pb:
    for c in b.constraints:
        if c.type in ("IK", "COPY_TRANSFORMS", "COPY_LOCATION",
                      "COPY_ROTATION", "STRETCH_TO", "DAMPED_TRACK",
                      "TRACK_TO"):
            c.mute = True

scene = bpy.context.scene
scene.frame_set(1)

def probe_angle(name):
    b = pb.get(name)
    if b is None:
        return None
    v = (arm.matrix_world.to_3x3() @ b.matrix.to_3x3()
         @ Vector((0, 1, 0))).normalized()
    return math.degrees(math.atan2(v.x, -v.z))

def local_axes_world(name):
    b = pb.get(name)
    if b is None:
        return None
    m = arm.matrix_world.to_3x3() @ b.matrix.to_3x3()
    out = {}
    for i, ax in enumerate("XYZ"):
        vec = Vector((1, 0, 0)) if i == 0 else Vector((0, 1, 0)) if i == 1 else Vector((0, 0, 1))
        v = (m @ vec).normalized()
        out[ax] = [round(v.x, 3), round(v.y, 3), round(v.z, 3)]
    return out

def wrap180(d):
    while d > 180:
        d -= 360
    while d < -180:
        d += 360
    return d

out = {}
out["rest_spine_probe_deg"] = round(probe_angle("spine.001"), 2)
out["Root_local_axes_world"] = local_axes_world("Root")
out["spine_local_axes_world"] = local_axes_world("spine.001")
out["chest_local_axes_world"] = local_axes_world("spine.003")

def test(bone, axis, amount=0.35):
    b = pb.get(bone)
    rest = probe_angle("spine.001")
    b.rotation_mode = "XYZ"
    b.rotation_euler[axis] = amount
    bpy.context.view_layer.update()
    moved = probe_angle("spine.001")
    b.rotation_euler[axis] = 0.0
    bpy.context.view_layer.update()
    d = wrap180(moved - rest)
    return {"rest": round(rest, 2), "moved": round(moved, 2),
            "delta_deg": round(d, 2),
            "delta_per_rad": round(d / amount, 2)}

out["Root_axis1_plus035"] = test("Root", 1)
out["Root_axis1_minus035"] = test("Root", 1, -0.35)
out["spine_axis0_plus035"] = test("spine.001", 0)
out["spine_axis0_minus035"] = test("spine.001", 0, -0.35)
out["spine_axis2_plus035"] = test("spine.001", 2)
out["spine_axis2_minus035"] = test("spine.001", 2, -0.35)
# also: does rotating the spine move the chest the same way (inheritance)?
out["chest_rest_probe_deg"] = round(probe_angle("spine.003"), 2)
print("SPINEAXIS " + json.dumps(out))
