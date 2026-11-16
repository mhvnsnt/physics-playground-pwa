import bpy, json, math
import numpy as np
from mathutils import Vector

BLEND = "/home/hatch/workspace/models-do-top15/out/v471-pond-v10-life-elbow.blend"
bpy.ops.wm.open_mainfile(filepath=BLEND)
arm = bpy.data.objects.get("tsuyu rig")
tsuyu = bpy.data.objects.get("tsuyu")
scene = bpy.context.scene
arm.data.pose_position = "POSE"
try: scene.wiggle_enable = False
except Exception: pass
try: arm.wiggle_enable = False
except Exception: pass

# REST pose torso depth at shoulder height + ankle height
arm.data.pose_position = "REST"
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
te = tsuyu.evaluated_get(dg)
verts = np.array([te.matrix_world @ Vector(v.co) for v in te.data.vertices])
# torso depth at shoulder height: verts with Z in [3.0, 3.4] (shoulder area), Y range
sh = verts[(verts[:,2] > 3.0) & (verts[:,2] < 3.4)]
print("REST shoulder-height verts: n=%d Y range %.3f..%.3f (depth %.3f) X range %.3f..%.3f" % (len(sh), sh[:,1].min(), sh[:,1].max(), sh[:,1].max()-sh[:,1].min(), sh[:,0].min(), sh[:,0].max()))
# shoulder joint Y (rest) = 0.019; back surface = min Y in that band
print("shoulder joint Y ~0.019; back surface Y %.3f -> delta (joint to back) %.3f" % (sh[:,1].min(), 0.019 - sh[:,1].min()))
# chest front
print("chest front Y (max Y in band) %.3f" % sh[:,1].max())
# ankle height: foot verts (X near 0.24, Z < 0.5)
ft = verts[(np.abs(verts[:,0]-0.24) < 0.35) & (verts[:,2] < 0.5)]
print("REST foot-area verts: n=%d Z min %.3f max %.3f" % (len(ft), ft[:,2].min(), ft[:,2].max()))
print("ankle joint Z (foot.L head rest) 0.174; sole min Z %.3f -> ankle height %.3f" % (ft[:,2].min(), 0.174 - ft[:,2].min()))
# pelvis/back depth at hip height (Z 1.9-2.3)
hp = verts[(verts[:,2] > 1.9) & (verts[:,2] < 2.3)]
print("REST hip-height verts: n=%d Y range %.3f..%.3f" % (len(hp), hp[:,1].min(), hp[:,1].max()))
json.dump({"shoulder_back_Y": float(sh[:,1].min()), "shoulder_depth": float(sh[:,1].max()-sh[:,1].min()),
           "sole_min_Z": float(ft[:,2].min()), "ankle_height": float(0.174-ft[:,2].min())},
          open("/home/hatch/workspace/pond-boots-work/w1-smoothing/repivot/mesh_measure.json","w"))
print("PROBE_MESH DONE")
