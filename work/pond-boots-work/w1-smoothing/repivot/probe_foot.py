import bpy
import numpy as np
from mathutils import Vector

BLEND = "/home/hatch/workspace/models-do-top15/out/v471-pond-v10-repivot.blend"
bpy.ops.wm.open_mainfile(filepath=BLEND)
arm = bpy.data.objects.get("tsuyu rig")
boots = bpy.data.objects.get("boots")
scene = bpy.context.scene
arm.data.pose_position = "POSE"
bpy.context.view_layer.update()
try:
    arm.data["wiggle_enable"] = False
except Exception:
    pass
for f in (1870, 1950, 2050):
    scene.frame_set(f)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ae = arm.evaluated_get(dg)
    for side in ("L", "R"):
        ft = ae.pose.bones["foot.%s" % side]
        # foot bone world rotation: local axes in world
        Rm = ft.matrix.to_3x3()
        lx = Rm @ Vector((1, 0, 0))
        ly = Rm @ Vector((0, 1, 0))
        lz = Rm @ Vector((0, 0, 1))
        ankle = Vector(ft.head)
        be = boots.evaluated_get(dg)
        co = np.array([be.matrix_world @ Vector(v.co) for v in be.data.vertices])
        ysign = 1 if side == "L" else -1
        sel = co[co[:, 1] * ysign > 0]
        sole_z = float(sel[:, 2].min())
        print("f%d foot.%s ankle Z %.3f | local X %s | local Y(toe) %s | local Z(sole) %s | boot sole min Z %.3f (floor -0.201, above %.3f)" % (
            f, side, ankle.z,
            tuple(round(v, 2) for v in lx), tuple(round(v, 2) for v in ly), tuple(round(v, 2) for v in lz),
            sole_z, sole_z - (-0.2009)))
print("PROBE_FOOT DONE")
