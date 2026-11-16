import bpy, math
import numpy as np
from mathutils import Vector

BLEND = "/home/hatch/workspace/models-do-top15/out/v471-pond-v10-repivot-elbow.blend"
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
print("boots object:", boots.name if boots else None, "| verts:", len(boots.data.vertices) if boots else 0)
# rest pose: boots sole min Z
arm.data.pose_position = "REST"
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
be = boots.evaluated_get(dg)
co = np.array([be.matrix_world @ Vector(v.co) for v in be.data.vertices])
print("boots REST: min Z %.3f | X range %.2f..%.2f | Z range %.2f..%.2f" % (co[:,2].min(), co[:,0].min(), co[:,0].max(), co[:,2].min(), co[:,2].max()))
# foot bone rest head Z (ankle) for reference
print("foot.L rest head:", tuple(round(v,3) for v in arm.data.bones["foot.L"].head_local))
arm.data.pose_position = "POSE"
# planted frames: boots min Z (per foot? boots is one object; split by X sign of the ankle)
# use the foot bone head X to split L/R: L foot is at +Y, R at -Y. The boots verts: split by Y sign.
HEEL_SEGS = {"L": [(1868, 1882), (1926, 1985), (2028, 2089)],
             "R": [(1868, 1935), (1981, 2034), (2081, 2103)]}
for side, ysign in (("L", 1), ("R", -1)):
    vals = []
    for (s0, s1) in HEEL_SEGS[side]:
        for f in range(s0, s1 + 1, 7):
            scene.frame_set(f)
            bpy.context.view_layer.update()
            dg = bpy.context.evaluated_depsgraph_get()
            be = boots.evaluated_get(dg)
            co = np.array([be.matrix_world @ Vector(v.co) for v in be.data.vertices])
            sel = co[co[:,1] * ysign > 0]
            vals.append(float(sel[:,2].min()) - (-0.2009))
    print("BOOTS %s planted sole above floor: min %.3f max %.3f median %.3f (n=%d)" % (
        side, min(vals), max(vals), float(np.median(vals)), len(vals)))
print("PROBE_BOOTS DONE")
