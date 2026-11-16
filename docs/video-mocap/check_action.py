#!/usr/bin/env python3
"""Diagnostic (no render): for a retarget GLB, list actions, then for each action
sample the spine bone rotation range over its frame range. Proves whether the
RETARGETED action actually moves (vs the carried source clip).
Usage (Blender): blender --background --python check_action.py -- <glb> <spine_bone>"""
import bpy, sys, json
argv = sys.argv[sys.argv.index("--") + 1:]
glb, spine = argv[0], argv[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
print("ACTIONS", [a.name for a in bpy.data.actions])
print("ACTIVE_BEFORE", arm.animation_data.action.name if arm.animation_data and arm.animation_data.action else None)
out = {}
for act in bpy.data.actions:
    if not arm.animation_data:
        arm.animation_data_create()
    arm.animation_data.action = act
    f0, f1 = int(act.frame_range[0]), int(act.frame_range[1])
    vals = []
    pb = arm.pose.bones.get(spine)
    if pb is None:
        out[act.name] = {"error": f"no bone {spine}"}; continue
    for fr in range(f0, f1 + 1, max(1, (f1 - f0) // 20)):
        bpy.context.scene.frame_set(fr)
        vals.append([round(v, 4) for v in pb.rotation_euler])
    import math
    ranges = [round(max(v[i] for v in vals) - min(v[i] for v in vals), 4) for i in range(3)] if vals else []
    out[act.name] = {"frames": [f0, f1], "spine_rot_range_xyz": ranges, "samples": len(vals)}
print("RESULT", json.dumps(out))
