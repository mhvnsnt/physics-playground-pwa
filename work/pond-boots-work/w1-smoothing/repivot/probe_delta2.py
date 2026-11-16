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
print("objects:", [o.name for o in bpy.data.objects if o.type == "MESH"][:20])
# torso band, core X, Y clamped to exclude hair (hair is far back, Y < -0.3)
for zlo, zhi, label in ((3.0, 3.4, "shoulder"), (2.9, 3.2, "scapula"), (2.4, 2.8, "mid-back")):
    band = verts[(np.abs(verts[:,0]) < 0.35) & (verts[:,2] > zlo) & (verts[:,2] < zhi)]
    torso = band[band[:,1] > -0.30]
    print("%s band: n=%d (torso n=%d) Y min %.3f max %.3f -> delta %.3f" % (label, len(band), len(torso), torso[:,1].min(), torso[:,1].max(), 0.019-torso[:,1].min()))
# hair check: verts with Y < -0.3 in shoulder band, their X distribution
band = verts[(verts[:,2] > 3.0) & (verts[:,2] < 3.4) & (verts[:,1] < -0.30)]
print("far-back verts in shoulder band: n=%d X range %.2f..%.2f" % (len(band), band[:,0].min(), band[:,0].max()))
json.dump({"delta_shoulder_torso": float(0.019 - verts[(np.abs(verts[:,0])<0.35)&(verts[:,2]>3.0)&(verts[:,2]<3.4)&(verts[:,1]>-0.30)][:,1].min())},
          open("/home/hatch/workspace/pond-boots-work/w1-smoothing/repivot/delta.json","w"))
print("PROBE_DELTA2 DONE")
