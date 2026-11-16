import bpy, sys
import numpy as np
from mathutils import Vector

def interior(arm, side, f):
    bpy.context.scene.frame_set(f)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ae = arm.evaluated_get(dg)
    pb = ae.pose.bones
    sh = Vector(pb["shoulder.%s" % side].head)
    el = Vector(pb["upper_arm.%s" % side].tail)
    wr = Vector(pb["forearm.%s" % side].tail)
    u = (el - sh).normalized()
    v = (wr - el).normalized()
    return np.degrees(np.arccos(np.clip(float(u.dot(v)), -1, 1)))

for blend, label in [
    ("/home/hatch/workspace/models-do-top15/out/v471-pond-v10-life-elbow.blend", "LIFE-ELBOW (orig, elbow-fixed)"),
    ("/home/hatch/workspace/models-do-top15/out/v471-pond-v10-repivot.blend", "REPIVOT (pre-elbow re-run)"),
    ("/home/hatch/workspace/models-do-top15/out/v471-pond-v10-repivot-elbow.blend", "REPIVOT-ELBOW (post-elbow re-run)"),
]:
    bpy.ops.wm.open_mainfile(filepath=blend)
    arm = bpy.data.objects.get("tsuyu rig")
    arm.data.pose_position = "POSE"
    bpy.context.view_layer.update()
    try:
        arm.data["wiggle_enable"] = False
    except Exception:
        pass
    for side in ("L", "R"):
        vals = [interior(arm, side, f) for f in (1870, 1880, 1900, 1950, 2000, 2050, 2100)]
        print("%s %s interior: %s (median %.1f)" % (label, side,
              " ".join("%.0f" % v for v in vals), float(np.median(vals))))
print("PROBE_ELBOW_INTERIOR DONE")
