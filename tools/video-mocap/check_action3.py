#!/usr/bin/env python3
"""Diagnostic v3: evaluated depsgraph pose-bone rotation ranges per action.
Usage (Blender): blender --background --python check_action3.py -- <glb> <spine_bone>"""
import bpy, sys, json
argv = sys.argv[sys.argv.index("--") + 1:]
glb, spine = argv[0], argv[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
if not arm.animation_data:
    arm.animation_data_create()
out = {}
for act in bpy.data.actions:
    arm.animation_data.action = act
    f0, f1 = int(act.frame_range[0]), int(act.frame_range[1])
    step = max(1, (f1 - f0) // 20)
    vals = []
    for fr in range(f0, f1 + 1, step):
        bpy.context.scene.frame_set(fr)
        dg = bpy.context.evaluated_depsgraph_get()
        dg.update()
        eval_pb = arm.evaluated_get(dg).pose.bones.get(spine)
        if eval_pb is not None:
            vals.append([round(v, 4) for v in eval_pb.rotation_euler])
    ranges = [round(max(v[i] for v in vals) - min(v[i] for v in vals), 4) for i in range(3)] if vals else []
    out[act.name] = {"frames": [f0, f1], "samples": len(vals), "spine_rot_range_xyz": ranges}
print("RESULT", json.dumps(out))
