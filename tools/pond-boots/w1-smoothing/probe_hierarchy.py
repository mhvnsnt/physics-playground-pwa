#!/usr/bin/env python3
"""Probe the Pond armature hierarchy + rest orientations (v7 limb fix).

Prints JSON for the bones the v7 aim solve needs: parent name, rest world
rotation (matrix_local 3x3), and the rest world directions of local X/Y/Z.
Run inside Blender (background) on the BASE blend (never saved).
"""
import json
import bpy
from mathutils import Vector

BONES = ["Root", "spine", "spine.001", "spine.003", "spine.004", "Face",
         "shoulder.L", "shoulder.R",
         "upper_arm.L", "upper_arm.R", "forearm.L", "forearm.R",
         "hand.L", "hand.R",
         "thigh.L", "thigh.R", "shin.L", "shin.R", "foot.L", "foot.R"]

arm = next((o for o in bpy.data.objects if o.type == "ARMATURE"), None)
print(json.dumps({"armature": arm.name if arm else None,
                  "arm_obj_matrix": [list(r) for r in arm.matrix_world]
                  if arm else None}))
out = {}
for name in BONES:
    b = arm.data.bones.get(name)
    if b is None:
        out[name] = None
        continue
    R = b.matrix_local.to_3x3()
    dirs = {}
    for ax, vec in (("X", Vector((1, 0, 0))), ("Y", Vector((0, 1, 0))),
                    ("Z", Vector((0, 0, 1)))):
        d = R @ vec
        dirs[ax] = [round(v, 4) for v in d]
    parent = b.parent.name if b.parent else None
    # rest-local rotation: parent rest world rot^-1 @ bone rest world rot
    if b.parent is not None:
        Rp = b.parent.matrix_local.to_3x3()
        Rloc = Rp.inverted() @ R
    else:
        Rloc = R
    out[name] = {
        "parent": parent,
        "head": [round(v, 4) for v in b.head_local],
        "tail": [round(v, 4) for v in b.tail_local],
        "rest_world_dirs": dirs,
        "rest_local_rot": [[round(v, 4) for v in row] for row in Rloc],
        "rest_world_rot": [[round(v, 4) for v in row] for row in R],
    }
print("HIERARCHY_JSON_BEGIN")
print(json.dumps(out, indent=1))
print("HIERARCHY_JSON_END")
