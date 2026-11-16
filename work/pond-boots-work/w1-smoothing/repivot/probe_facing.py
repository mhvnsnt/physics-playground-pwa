import bpy
import numpy as np
from mathutils import Vector

BLEND = "/home/hatch/workspace/models-do-top15/out/v471-pond-v10-repivot-elbow.blend"
bpy.ops.wm.open_mainfile(filepath=BLEND)
arm = bpy.data.objects.get("tsuyu rig")
boots = bpy.data.objects.get("boots")
tsuyu = bpy.data.objects.get("tsuyu")
scene = bpy.context.scene
arm.data.pose_position = "REST"
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
# nose: the head bone + the face verts. Use the head bone's tail and the
# face_template / tsuyu verts near the head (Z > 3.3) to find the nose direction.
te = tsuyu.evaluated_get(dg)
co = np.array([te.matrix_world @ Vector(v.co) for v in te.data.vertices])
head_verts = co[co[:,2] > 3.35]
print("head verts (Z>3.35): n=%d Y range %.3f..%.3f (nose sticks out one way)" % (
    len(head_verts), head_verts[:,1].min(), head_verts[:,1].max()))
# the most forward head vert (max |Y| from the head centre) tells the facing dir
yc = head_verts[:,1].mean()
print("head Y centre %.3f | most +Y vert Y %.3f | most -Y vert Y %.3f" % (
    yc, head_verts[:,1].max(), head_verts[:,1].min()))
# boots Y extent (toe vs heel): the boot extends further toward the toes
be = boots.evaluated_get(dg)
bco = np.array([be.matrix_world @ Vector(v.co) for v in be.data.vertices])
print("boots Y range %.3f..%.3f (foot.L ankle Y 0.098; toe is the far end)" % (bco[:,1].min(), bco[:,1].max()))
# foot bone tail Y (-0.181) vs the boot extent: is the tail toward the toe or the heel?
print("foot.L tail Y -0.181 | boot Y min %.3f (one end) max %.3f (other end)" % (bco[:,1].min(), bco[:,1].max()))
# chest-forward: spine.003 local Z in rest (armature space)
sp3 = arm.data.bones["spine.003"]
print("spine.003 rest matrix local Z (chest fwd):", tuple(round(v,3) for v in sp3.matrix_local.to_3x3() @ Vector((0,0,1))))
print("PROBE_FACING DONE")
