import bpy
import numpy as np
from mathutils import Vector

BLEND = "/home/hatch/workspace/models-do-top15/out/v471-pond-v10-repivot.blend"
bpy.ops.wm.open_mainfile(filepath=BLEND)
arm = bpy.data.objects.get("tsuyu rig")
scene = bpy.context.scene
arm.data.pose_position = "POSE"
bpy.context.view_layer.update()
try:
    arm.data["wiggle_enable"] = False
except Exception:
    pass
# rest lengths
print("rest thigh.L length %.4f | shin.L %.4f | thigh.R %.4f | shin.R %.4f" % (
    arm.data.bones["thigh.L"].length, arm.data.bones["shin.L"].length,
    arm.data.bones["thigh.R"].length, arm.data.bones["shin.R"].length))
# which fcurves exist for the thigh/shin scale?
act = arm.animation_data.action
for layer in act.layers:
    for strip in layer.strips:
        for cb in strip.channelbags:
            for fc in cb.fcurves:
                dp = fc.data_path
                if "thigh." in dp or "shin." in dp:
                    print("fcurve:", dp, "idx", fc.array_index, "keys", len(fc.keyframe_points))
for f in (1870, 1950, 2050):
    scene.frame_set(f)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ae = arm.evaluated_get(dg)
    pb = ae.pose.bones
    for side in ("L", "R"):
        th = pb["thigh.%s" % side]
        sh = pb["shin.%s" % side]
        lt = (Vector(th.tail) - Vector(th.head)).length
        ls = (Vector(sh.tail) - Vector(sh.head)).length
        print("f%d thigh.%s eval length %.4f (rest %.4f, scale %.3f) | shin.%s eval %.4f (rest %.4f, scale %.3f) | pose scale thigh %s shin %s" % (
            f, side, lt, arm.data.bones["thigh.%s" % side].length, lt / arm.data.bones["thigh.%s" % side].length,
            side, ls, arm.data.bones["shin.%s" % side].length, ls / arm.data.bones["shin.%s" % side].length,
            tuple(round(v, 3) for v in th.scale), tuple(round(v, 3) for v in sh.scale)))
print("PROBE_SCALE DONE")
