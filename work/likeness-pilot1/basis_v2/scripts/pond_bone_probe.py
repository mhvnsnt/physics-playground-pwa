"""Probe Pond's file for the v2 box cut: dump the 'Face' head-bone
head/tail (world) + the tsuyu mesh bbox, then compute the v2 box by
extending the v1 box along the chin direction (=-bone axis) by 0.08 m.
Writes pond_box_v2.json next to this script's outdir.
Run inside Blender (holds the lock):
blender -b --factory-startup -noaudio --python pond_bone_probe.py -- <src> <outdir>
NEVER writes back to the source file.
"""
import sys, os, json
import bpy
from mathutils import Vector
import numpy as np

argv = sys.argv[sys.argv.index("--") + 1:]
SRC, OUTDIR = argv[0], argv[1]
os.makedirs(OUTDIR, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=SRC)

deps = bpy.context.evaluated_depsgraph_get()
ob = bpy.data.objects.get("tsuyu")
assert ob is not None, "tsuyu mesh not found"
# world bbox of the mesh
bb = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
mn = [min(v[i] for v in bb) for i in range(3)]
mx = [max(v[i] for v in bb) for i in range(3)]
print("tsuyu world bbox min", [round(x, 4) for x in mn], "max", [round(x, 4) for x in mx])

# find the armature + 'Face' bone
arm = None
for o in bpy.data.objects:
    if o.type == 'ARMATURE':
        arm = o
        break
assert arm is not None, "no armature found"
bone = arm.pose.bones.get("Face")
assert bone is not None, "no 'Face' bone"
head_w = arm.matrix_world @ bone.head
tail_w = arm.matrix_world @ bone.tail
axis = np.array(tail_w) - np.array(head_w)
L = float(np.linalg.norm(axis))
axis = axis / L
print("Face bone head", [round(float(x), 4) for x in head_w],
      "tail", [round(float(x), 4) for x in tail_w], "len", round(L, 4))
print("bone axis (head->tail, toward crown):", [round(float(x), 4) for x in axis])
print("chin direction (-axis):", [round(float(x), 4) for x in -axis])

# v1 box (from head_inventory.json)
v1 = [-0.27, 0.27, -0.38, 0.20, 3.36, 4.06]
# extend 0.08 m along the chin direction + 0.02 pad on every side
d = -axis * 0.08
box = v1[:]
for i in range(3):
    if d[i] < 0:
        box[2 * i] += d[i] - 0.02
        box[2 * i + 1] += 0.02
    else:
        box[2 * i] -= 0.02
        box[2 * i + 1] += d[i] + 0.02
box = [round(float(x), 4) for x in box]
print("v1 box:", v1)
print("v2 box:", box)
# sanity: the bone head (skull base) must be inside the v2 box
inside = all(box[2 * i] <= float(head_w[i]) <= box[2 * i + 1] for i in range(3))
print("bone head inside v2 box:", inside)
assert inside, "bone head outside v2 box — box computation wrong"
out = {"model": "Pond", "source": SRC, "v1_box": v1, "v2_box": box,
       "face_bone_head": [round(float(x), 4) for x in head_w],
       "face_bone_tail": [round(float(x), 4) for x in tail_w],
       "face_bone_len": round(L, 4),
       "bone_axis": [round(float(x), 4) for x in axis],
       "tsuyu_bbox_min": [round(float(x), 4) for x in mn],
       "tsuyu_bbox_max": [round(float(x), 4) for x in mx]}
with open(os.path.join(OUTDIR, "pond_box_v2.json"), "w") as f:
    json.dump(out, f, indent=1)
print("POND BOX DONE", json.dumps(out))
