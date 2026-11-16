#!/usr/bin/env python3
"""Sign probe: for each Pond limb bone, rotate it +0.35 rad about its swing
axis (pose mode, rest pose) and measure the change in the probe angle
(bone world Y-axis projected onto X-Z, angle from straight down,
atan2(wx, -wz) — the SAME convention as probe_295_limbs.py and the source
CSV's 2D segment angles). The sign of (probe-angle change)/(local rotation)
is the per-bone sign s: a positive local rotation changes the image angle
by s * local. This decides, per bone, whether the retarget's swing/bend
deviation must be negated or not.
RUNS INSIDE BLENDER ONLY:
  blender --background <pond_boots_work.blend> --python probe_sign.py --
"""
import json, math
import bpy
from mathutils import Vector

ARMATURE = "tsuyu rig"
# swing axis per bone, from retarget_top15_v3.py LIMB_AXES["pond"]
AXES = {"upper_arm.L": 0, "upper_arm.R": 0,
        "forearm.L": 0, "forearm.R": 0,
        "thigh.L": 2, "thigh.R": 2,
        "shin.L": 2, "shin.R": 2}
BONES = list(AXES)

arm = bpy.data.objects.get(ARMATURE)
if arm is None:
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode="POSE")
pb = arm.pose.bones
# mute transform-overriding constraints so the probe rotation takes effect
# (same set the retarget mutes)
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
    """Local X/Y/Z axes of the bone in world space at rest (unit vectors)."""
    b = pb.get(name)
    if b is None:
        return None
    m = arm.matrix_world.to_3x3() @ b.matrix.to_3x3()
    out = {}
    for i, ax in enumerate("XYZ"):
        v = (m @ Vector((1, 0, 0)) if i == 0 else
             m @ Vector((0, 1, 0)) if i == 1 else
             m @ Vector((0, 0, 1))).normalized()
        out[ax] = [round(v.x, 3), round(v.y, 3), round(v.z, 3)]
    return out

out = {}
for name in BONES:
    b = pb.get(name)
    if b is None:
        out[name] = {"error": "missing bone"}
        continue
    rest = probe_angle(name)
    axes = local_axes_world(name)
    axis = AXES[name]
    b.rotation_mode = "XYZ"
    b.rotation_euler[axis] = 0.35
    bpy.context.view_layer.update()
    moved = probe_angle(name)
    b.rotation_euler[axis] = 0.0
    bpy.context.view_layer.update()
    d = None if (rest is None or moved is None) else moved - rest
    # wrap the delta to [-180, 180]
    if d is not None:
        while d > 180:
            d -= 360
        while d < -180:
            d += 360
    out[name] = {"axis": axis, "rest_deg": None if rest is None else round(rest, 1),
                 "moved_deg": None if moved is None else round(moved, 1),
                 "delta_deg": None if d is None else round(d, 1),
                 "sign": (None if d is None else (1 if d > 0 else -1)),
                 "local_axes_world": axes}
print("SIGNPROBE " + json.dumps(out))
