import bpy
import numpy as np
from mathutils import Vector

BLEND = "/home/hatch/workspace/models-do-top15/out/v471-pond-v10-repivot-elbow.blend"
bpy.ops.wm.open_mainfile(filepath=BLEND)
arm = bpy.data.objects.get("tsuyu rig")
boots = bpy.data.objects.get("boots")
scene = bpy.context.scene
arm.data.pose_position = "REST"
bpy.context.view_layer.update()
# foot bone rest matrix (armature space)
fb = arm.data.bones["foot.L"]
Rw = fb.matrix_local.to_3x3()          # bone local -> armature
head = Vector(fb.head_local)
print("foot.L rest head:", tuple(round(v,3) for v in head), "| tail:", tuple(round(v,3) for v in fb.tail_local))
print("bone local Y (head->tail dir):", tuple(round(v,3) for v in (Vector(fb.tail_local)-head).normalized()))
# boot verts in armature space (boots object is parented to the armature; use its matrix_world at rest)
dg = bpy.context.evaluated_depsgraph_get()
be = boots.evaluated_get(dg)
co = np.array([be.matrix_world @ Vector(v.co) for v in be.data.vertices])
# sole verts: the lowest 3% by Z (rest)
thr = np.percentile(co[:,2], 3)
sole = co[co[:,2] <= thr]
print("sole verts (lowest 3%%): n=%d, centroid:" % len(sole), tuple(round(v,3) for v in sole.mean(axis=0)))
# sole direction in the foot bone local frame: (sole_centroid - head) expressed in bone-local axes
d = sole.mean(axis=0) - np.array(head)
# bone-local coords: R^T @ d
local = np.array(Rw.transposed() @ Vector(d))
print("sole offset from ankle in foot-bone LOCAL frame (x,y,z):", tuple(round(v,3) for v in local))
print("  |offset| = %.3f ; the sole is mostly along local %s" % (
    float(np.linalg.norm(local)), "XYZ"[int(np.argmax(np.abs(local)))]))
# ankle-to-sole perpendicular distance: the component along the sole normal.
# sole normal = the local axis the sole offset points along (sign: toward the sole)
ax = int(np.argmax(np.abs(local)))
sole_normal_local = np.zeros(3); sole_normal_local[ax] = np.sign(local[ax])
print("sole normal (bone-local):", tuple(round(v,2) for v in sole_normal_local))
# the ankle height above the sole when the foot is flat = the sole offset along the sole normal
print("ankle-to-sole distance along sole normal: %.3f" % abs(local[ax]))
# also: foot bone local X and Z axes in armature space (for the roll reference)
print("bone local X in armature:", tuple(round(v,3) for v in Rw @ Vector((1,0,0))))
print("bone local Z in armature:", tuple(round(v,3) for v in Rw @ Vector((0,0,1))))
print("PROBE_SOLE_DIR DONE")
