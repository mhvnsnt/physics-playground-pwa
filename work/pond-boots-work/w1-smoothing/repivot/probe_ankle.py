import bpy, csv, math
import numpy as np
from mathutils import Vector

BLEND = "/home/hatch/workspace/models-do-top15/out/v471-pond-v10-repivot.blend"
CSV   = "/home/hatch/workspace/pond-boots-work/w1-smoothing/v471_pose_smooth.csv"
bpy.ops.wm.open_mainfile(filepath=BLEND)
arm = bpy.data.objects.get("tsuyu rig")
scene = bpy.context.scene
arm.data.pose_position = "POSE"
bpy.context.view_layer.update()
try:
    arm.data["wiggle_enable"] = False
except Exception:
    pass
# rest pose: shin tail vs foot head (are they connected?)
arm.data.pose_position = "REST"
bpy.context.view_layer.update()
print("REST shin.L tail:", tuple(round(v,3) for v in arm.data.bones["shin.L"].tail_local),
      "| foot.L head:", tuple(round(v,3) for v in arm.data.bones["foot.L"].head_local))
print("REST shin.R tail:", tuple(round(v,3) for v in arm.data.bones["shin.R"].tail_local),
      "| foot.R head:", tuple(round(v,3) for v in arm.data.bones["foot.R"].head_local))
print("REST thigh.L tail:", tuple(round(v,3) for v in arm.data.bones["thigh.L"].tail_local),
      "| shin.L head:", tuple(round(v,3) for v in arm.data.bones["shin.L"].head_local),
      "| Knee.L head:", tuple(round(v,3) for v in arm.data.bones["Knee.L"].head_local))
arm.data.pose_position = "POSE"
# expected ankle target (same logic as the build): planted L f1870 -> lock X -0.647, Z 0.1863
rows = {}
with open(CSV) as fh:
    for r in csv.DictReader(fh):
        rows[int(float(r["frame"])) + 1] = r
for f in (1870, 1950, 2050):
    scene.frame_set(f)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ae = arm.evaluated_get(dg)
    pb = ae.pose.bones
    sh_tail = Vector(pb["shin.L"].tail)
    ft_head = Vector(pb["foot.L"].head)
    th_head = Vector(pb["thigh.L"].head)
    print("f%d L: thigh head %s | shin tail %s | foot head(ankle) %s | shin-tail minus foot-head %s" % (
        f, tuple(round(v,3) for v in th_head), tuple(round(v,3) for v in sh_tail),
        tuple(round(v,3) for v in ft_head), tuple(round(v,3) for v in (sh_tail - ft_head))))
print("PROBE_ANKLE DONE")
