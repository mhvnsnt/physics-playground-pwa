"""Evaluation diagnostic 2: background Blender disables Python drivers by
default (use_scripts_auto_execute=False, seen in diag 1). The BG3 rig's
pose bones are heavily driver-driven (PyDriver evalMorphs2 errors in
every log). Hypothesis: with drivers restricted, the Scene action's
fcurves are overridden by failing drivers -> static pose, which is why
armfix samples were identical across frames even though fcurves vary.
Test: enable auto-execution BEFORE opening the file (same as opening
in the GUI and allowing scripts — the file's OWN drivers, no gate
bypass, no external code), assign the Scene action, and sample poses.
No save, no render.
"""
import bpy

bpy.context.preferences.filepaths.use_scripts_auto_execute = True
print("AUTO_EXEC_SET", bpy.context.preferences.filepaths.use_scripts_auto_execute, flush=True)
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/lane2b-work/laezel_working.blend")
rig = bpy.data.objects["BG3 Female Rig"]
act = bpy.data.actions["BG3 Female Rig.001|Scene"]
if rig.animation_data is None: rig.animation_data_create()
rig.animation_data.action = act
sc = bpy.context.scene
for fr in (1, 75, 150, 250, 400, 501):
    sc.frame_set(fr)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ev = rig.evaluated_get(dg)
    row = {}
    for name in ("hip", "Hand.L", "Hand.R", "ShldrBend.L", "ForearmBend.L", "ThighBend.L"):
        pb = ev.pose.bones.get(name)
        if pb is None: row[name] = None; continue
        w = ev.matrix_world @ pb.matrix.translation
        row[name] = [round(w.x, 4), round(w.y, 4), round(w.z, 4)]
    print("EVAL2", fr, row, flush=True)
print("EVAL2_DONE", flush=True)
