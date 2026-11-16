#!/usr/bin/env python3
"""Independent diag of the run-3 saved blend: does the WiggleBake NLA strip
reproduce the rigid pose at f1974? Read-only. Checks: strip exists/muted,
strip tip vs rigid tip (sim off) at f1974, and what the strip's keys look
like (first few rotation_quaternion values) for one chain bone."""
import bpy
from mathutils import Vector

BLEND = "/home/hatch/workspace/models-do-top15/out/v471-pond-v10-pelvic-closed.blend"
bpy.ops.wm.open_mainfile(filepath=BLEND)
arm = [o for o in bpy.data.objects if o.type == "ARMATURE"][0]
scene = bpy.context.scene
TIP_BONES = ["WIG_Labium_L_02", "WIG_Labium_R_02", "WIG_Perianal_L_02", "WIG_Perianal_R_02"]

def tip(b):
    pb = arm.pose.bones[b]
    return Vector(arm.matrix_world @ pb.tail)

print("DIAG tracks:", [(t.name, [(s.name, s.mute, s.action.name if s.action else None) for s in t.strips]) for t in arm.animation_data.nla_tracks], flush=True)
print("DIAG active_action:", arm.animation_data.action.name if arm.animation_data and arm.animation_data.action else None, flush=True)
try:
    print("DIAG wiggle_freeze:", arm.wiggle_freeze, "scene.wiggle_enable:", scene.wiggle_enable, "arm.wiggle_enable:", arm.wiggle_enable, flush=True)
except Exception as e:
    print("DIAG wiggle props err:", e, flush=True)

# rigid baseline: sim off, strip muted, step to f1974
scene.wiggle_enable = False
arm.wiggle_enable = False
for tr in arm.animation_data.nla_tracks:
    for st in tr.strips:
        st.mute = True
scene.frame_set(1838)
bpy.context.view_layer.update()
scene.frame_set(1974)
bpy.context.view_layer.update()
rigid = {b: tip(b) for b in TIP_BONES}
print("DIAG rigid f1974:", {b: [round(v, 4) for v in rigid[b]] for b in TIP_BONES}, flush=True)

# strip playback: sim off, strip unmuted, step to f1974
for tr in arm.animation_data.nla_tracks:
    for st in tr.strips:
        st.mute = False
scene.frame_set(1838)
bpy.context.view_layer.update()
scene.frame_set(1974)
bpy.context.view_layer.update()
strip = {b: tip(b) for b in TIP_BONES}
print("DIAG strip f1974:", {b: [round(v, 4) for v in strip[b]] for b in TIP_BONES}, flush=True)
print("DIAG strip-vs-rigid mm:", {b: round((strip[b] - rigid[b]).length * 1000, 2) for b in TIP_BONES}, flush=True)

# strip keys for one chain bone: first 5 rotation_quaternion key values
for tr in arm.animation_data.nla_tracks:
    for st in tr.strips:
        act = st.action
        if act is None:
            continue
        for fc in act.fcurves:
            if fc.data_path == 'pose.bones["WIG_Labium_L_02"].rotation_quaternion' and fc.array_index == 0:
                kps = [(round(k.co.x, 1), round(k.co.y, 4)) for k in fc.keyframe_points[:6]]
                print("DIAG WIG_Labium_L_02 rotW keys (frame,val) first6:", kps, "n_keys:", len(fc.keyframe_points), flush=True)
                break
print("DIAG_DONE")
