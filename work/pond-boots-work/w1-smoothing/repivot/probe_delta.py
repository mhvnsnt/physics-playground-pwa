import bpy, json
import numpy as np
from mathutils import Vector

BLEND = "/home/hatch/workspace/models-do-top15/out/v471-pond-v10-life-elbow.blend"
bpy.ops.wm.open_mainfile(filepath=BLEND)
tsuyu = bpy.data.objects.get("tsuyu")
arm = bpy.data.objects.get("tsuyu rig")
scene = bpy.context.scene
arm.data.pose_position = "REST"
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
te = tsuyu.evaluated_get(dg)
verts = np.array([te.matrix_world @ Vector(v.co) for v in te.data.vertices])
# torso CORE only: |X| < 0.35 (excludes arms/hair), shoulder band Z 3.0-3.4
core = verts[(np.abs(verts[:,0]) < 0.35) & (verts[:,2] > 3.0) & (verts[:,2] < 3.4)]
print("CORE shoulder band: n=%d Y min(back) %.3f max(front) %.3f" % (len(core), core[:,1].min(), core[:,1].max()))
print("shoulder joint Y 0.019 -> delta = %.3f" % (0.019 - core[:,1].min()))
# also upper-back band (scapula, Z 2.9-3.2) core
core2 = verts[(np.abs(verts[:,0]) < 0.35) & (verts[:,2] > 2.9) & (verts[:,2] < 3.2)]
print("CORE scapula band: n=%d Y min %.3f max %.3f -> delta %.3f" % (len(core2), core2[:,1].min(), core2[:,1].max(), 0.019-core2[:,1].min()))
# hip band core
core3 = verts[(np.abs(verts[:,0]) < 0.35) & (verts[:,2] > 1.9) & (verts[:,2] < 2.3)]
print("CORE hip band: n=%d Y min %.3f max %.3f" % (len(core3), core3[:,1].min(), core3[:,1].max()))
json.dump({"delta_shoulder_core": float(0.019-core[:,1].min()), "delta_scapula_core": float(0.019-core2[:,1].min())},
          open("/home/hatch/workspace/pond-boots-work/w1-smoothing/repivot/delta.json","w"))
print("PROBE_DELTA DONE")
