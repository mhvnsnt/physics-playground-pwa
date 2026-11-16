"""Evaluation diagnostic 3: the BG3 rig's drivers call evalMorphs2, a
function defined by the file's OWN embedded script (Daz rig driver
script). Background Blender skips embedded script auto-run, so the
function is never defined and every PyDriver fails -> pose frozen.
Test: list text blocks, exec the one(s) defining evalMorphs2 in this
session (the file's own code, same as a GUI load with auto-run on),
then sample poses. No save, no render.
"""
import bpy

bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/lane2b-work/laezel_working.blend")
print("TEXTBLOCKS", [(t.name, len(t.as_string())) for t in bpy.data.texts], flush=True)
for t in bpy.data.texts:
    src = t.as_string()
    if 'evalMorphs2' in src:
        print("FOUND_EVALMORPHS2_IN", t.name, flush=True)
        try:
            exec(compile(src, t.name, 'exec'), {'bpy': bpy})
            print("EXEC_OK", t.name, flush=True)
        except Exception as e:
            print("EXEC_FAIL", t.name, repr(e), flush=True)
print("DRIVER_NS_HAS_EVALMORPHS2", 'evalMorphs2' in bpy.app.driver_namespace, flush=True)
rig = bpy.data.objects["BG3 Female Rig"]
act = bpy.data.actions["BG3 Female Rig.001|Scene"]
if rig.animation_data is None: rig.animation_data_create()
rig.animation_data.action = act
sc = bpy.context.scene
for fr in (1, 75, 150, 250, 501):
    sc.frame_set(fr)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ev = rig.evaluated_get(dg)
    row = {}
    for name in ("hip", "Hand.L", "Hand.R", "ThighBend.L", "ShldrBend.L"):
        pb = ev.pose.bones.get(name)
        if pb is None: row[name] = None; continue
        w = ev.matrix_world @ pb.matrix.translation
        row[name] = [round(w.x, 4), round(w.y, 4), round(w.z, 4)]
    print("EVAL3", fr, row, flush=True)
print("EVAL3_DONE", flush=True)
