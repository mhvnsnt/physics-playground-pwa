#!/usr/bin/env python3
"""Diagnostic v2 (no render, no depsgraph): read F-curve keyframe values directly
from each action for the spine bone's rotation_euler channels.
Usage (Blender): blender --background --python check_action2.py -- <glb> <spine_bone>"""
import bpy, sys, json
argv = sys.argv[sys.argv.index("--") + 1:]
glb, spine = argv[0], argv[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
out = {}
for act in bpy.data.actions:
    chans = {}
    # layered actions (5.x): act.layers[].strips[].channelbag().fcurves
    fcurves = []
    try:
        for layer in act.layers:
            for strip in layer.strips:
                cb = strip.channelbag()
                if cb:
                    fcurves.extend(cb.fcurves)
    except Exception:
        fcurves = getattr(act, "fcurves", []) or []
    for fc in fcurves:
        if spine in fc.data_path and "rotation_euler" in fc.data_path:
            idx = fc.array_index
            vals = [kp.co[1] for kp in fc.keyframe_points]
            if vals:
                chans[idx] = {"n_keys": len(vals), "min": round(min(vals), 4),
                              "max": round(max(vals), 4), "range": round(max(vals) - min(vals), 4)}
    out[act.name] = {"frame_range": [int(act.frame_range[0]), int(act.frame_range[1])],
                     "spine_rot_channels": chans}
print("RESULT", json.dumps(out))
