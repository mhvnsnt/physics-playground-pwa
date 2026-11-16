#!/usr/bin/env python3
"""Check the 471 figure's GLOBAL orientation — RUNS INSIDE BLENDER.
Prints world positions of head/hips/knees/ankles + the spine's long-axis
direction at frames 1868/1970/2103. Decides: is she lying down (spine
horizontal) or upright-folded (spine vertical, limbs contorted)?
"""
import bpy
import mathutils

arm = bpy.data.objects.get("tsuyu rig")
act = bpy.data.actions.get("RETARGETED_TOP15_v471_pond")
arm.animation_data_create()
arm.animation_data.action = act
scene = bpy.context.scene
pb = arm.pose.bones


def wpos(name):
    b = pb.get(name)
    if b is None:
        return None
    return tuple(round(v, 2) for v in (arm.matrix_world @ b.head))


def ydir(name):
    b = pb.get(name)
    if b is None:
        return None
    v = (arm.matrix_world.to_3x3() @ b.matrix.to_3x3()
         @ mathutils.Vector((0, 1, 0))).normalized()
    return tuple(round(x, 2) for x in v)


for f in (1868, 1970, 2103):
    scene.frame_set(f)
    bpy.context.view_layer.update()
    print("FRAME %d" % f)
    for n in ("Face", "Root", "spine", "spine.001", "spine.003",
              "thigh.L", "thigh.R", "shin.L", "shin.R",
              "foot.L", "foot.R"):
        print("  %-10s head=%s" % (n, wpos(n)))
    print("  spine.001 Y dir (world) = %s  [Z~1 upright, Z~0 lying]" % (ydir("spine.001"),))
    print("  Root loc = %s euler = %s" % (
        tuple(round(v, 3) for v in pb["Root"].location),
        tuple(round(v, 2) for v in pb["Root"].rotation_euler)))
