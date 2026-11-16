import bpy, json
import numpy as np
from mathutils import Vector
from collections import Counter

BLEND = "/home/hatch/workspace/models-do-top15/out/v471-pond-v10-life-elbow.blend"
bpy.ops.wm.open_mainfile(filepath=BLEND)
tsuyu = bpy.data.objects.get("tsuyu")
arm = bpy.data.objects.get("tsuyu rig")
scene = bpy.context.scene
arm.data.pose_position = "REST"
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
te = tsuyu.evaluated_get(dg)
me = te.data
verts = np.array([te.matrix_world @ Vector(v.co) for v in me.vertices])
# far-back verts in shoulder band: which vertex groups dominate?
sel = [i for i, v in enumerate(verts) if 3.0 < v[2] < 3.4 and abs(v[0]) < 0.35 and v[1] < -0.30]
cnt = Counter()
for i in sel:
    best, bw = None, 0.0
    for grp in me.vertices[i].groups:
        if grp.weight > bw:
            bw = grp.weight; best = te.vertex_groups[grp.group].name
    cnt[best] += 1
print("far-back verts n=%d, top groups: %s" % (len(sel), cnt.most_common(8)))
# back skin: verts in shoulder band weighted to spine.003/spine.004, min Y
spine_names = {"spine", "spine.001", "spine.002", "spine.003", "spine.004", "spine.005"}
ys = []
for i, v in enumerate(verts):
    if not (3.0 < v[2] < 3.4 and abs(v[0]) < 0.35):
        continue
    for grp in me.vertices[i].groups:
        if te.vertex_groups[grp.group].name in spine_names and grp.weight > 0.3:
            ys.append(v[1]); break
ys = np.array(ys)
print("spine-weighted shoulder-band verts: n=%d Y min %.3f max %.3f -> delta %.3f" % (len(ys), ys.min(), ys.max(), 0.019-ys.min()))
json.dump({"delta_spine_weighted": float(0.019-ys.min())}, open("/home/hatch/workspace/pond-boots-work/w1-smoothing/repivot/delta.json","w"))
print("PROBE_DELTA3 DONE")
