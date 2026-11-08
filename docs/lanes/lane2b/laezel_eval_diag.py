"""Tiny evaluation diagnostic: why did armfix samples come out identical
across frames? Prints, for frames 1 and 75: scene frame, rig action,
strip mute/influence, hip fcurve value, hip pose-bone location, and
depsgraph-evaluated hip head position. Also reports the auto-execution
preference attribute if present (BG3 rig uses Python drivers that
background Blender restricts by default).
No save, no render.
"""
import bpy

bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/lane2b-work/laezel_working.blend")
rig = bpy.data.objects["BG3 Female Rig"]
act = bpy.data.actions["BG3 Female Rig.001|Scene"]
print("ACTION_LAYERS", len(act.layers), flush=True)
for layer in act.layers:
    for strip in layer.strips:
        print("STRIP", strip.type, getattr(strip, 'name', ''), "mute?", getattr(strip, 'mute', 'n/a'),
              "influence", getattr(strip, 'influence', 'n/a'), flush=True)
        for cb in strip.channelbags:
            print("  CHANNELBAG", len(cb.fcurves), "fcurves", flush=True)
            break
if rig.animation_data is None: rig.animation_data_create()
rig.animation_data.action = act
print("RIG_ACTION_AFTER_ASSIGN", rig.animation_data.action.name if rig.animation_data.action else None, flush=True)
print("SCENES", [s.name for s in bpy.data.scenes], "CTX_SCENE", bpy.context.scene.name, flush=True)
print("VIEWLAYERS", [vl.name for vl in bpy.context.scene.view_layers], flush=True)
prefs = bpy.context.preferences.filepaths
for attr in dir(prefs):
    if 'auto' in attr.lower() or 'script' in attr.lower() or 'exec' in attr.lower():
        print("PREF_ATTR", attr, getattr(prefs, attr), flush=True)
sc = bpy.context.scene
hip_fc = None
for layer in act.layers:
    for strip in layer.strips:
        for cb in strip.channelbags:
            for fc in cb.fcurves:
                if 'pose.bones["hip"].location' in fc.data_path and fc.array_index == 1:
                    hip_fc = fc
print("HIP_FC_FOUND", hip_fc is not None, flush=True)
for fr in (1, 75, 150):
    sc.frame_set(fr)
    bpy.context.view_layer.update()
    pb = rig.pose.bones["hip"]
    print("FRAME", fr, "scene.frame_current", sc.frame_current,
          "hip_pose_location", tuple(round(v, 4) for v in pb.location),
          "hip_fc_eval", round(hip_fc.evaluate(fr), 4) if hip_fc else None, flush=True)
    dg = bpy.context.evaluated_depsgraph_get()
    ev = rig.evaluated_get(dg)
    epb = ev.pose.bones["hip"]
    w = ev.matrix_world @ epb.matrix.translation
    print("  EVAL hip head world", tuple(round(v, 4) for v in w), flush=True)
print("EVAL_DIAG_DONE", flush=True)
