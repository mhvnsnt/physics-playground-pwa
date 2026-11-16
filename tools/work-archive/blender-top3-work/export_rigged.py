import bpy, os, json, traceback
W = "/home/hatch/workspace/blender-top3-work"
EXP = os.path.join(W, "exports")
os.makedirs(EXP, exist_ok=True)
res = {}

bpy.ops.wm.open_mainfile(filepath=os.path.join(W, "golden-thumbs-rigified.blend"))
char = bpy.data.objects.get("Character")
rig = bpy.data.objects.get("rig")
print("CHAR", char.name if char else None, "RIG", rig.name if rig else None)
# sample deform bone names
defs = [b.name for b in rig.data.bones if b.name.startswith("DEF-")][:12]
print("DEF_SAMPLE", defs)
res['def_sample'] = defs
res['rig_bones'] = len(rig.data.bones)

# --- skinning attempt on a COPY of the mesh (does not change the export) ---
skin = None
try:
    bpy.ops.object.select_all(action='DESELECT')
    char.select_set(True); rig.select_set(True)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    skin = {"parent": char.parent.name if char.parent else None,
            "vertex_groups": len(char.vertex_groups),
            "nonempty_groups": sum(1 for g in char.vertex_groups
                                   if any(g.weight(v.index) > 0 for v in char.data.vertices))}
    print("SKIN_ATTEMPT", skin)
except Exception as e:
    skin = {"error": f"{type(e).__name__}: {e}"}
    print("SKIN_ATTEMPT_FAILED", skin)
    traceback.print_exc()
res['skin_attempt'] = skin
# undo the parenting so the export is the clean unskinned rig+mesh
try:
    bpy.ops.ed.undo()
    print("SKIN_UNDONE parent:", char.parent)
except Exception as e:
    print("UNDO_NOTE", type(e).__name__, e)
res['char_parent_after_undo'] = char.parent.name if char.parent else None
res['char_vgroups_after_undo'] = len(char.vertex_groups)

# --- export selected: Character + rig only ---
bpy.ops.object.select_all(action='DESELECT')
char.select_set(True); rig.select_set(True)
bpy.context.view_layer.objects.active = rig
fbx = os.path.join(EXP, "golden-thumbs-rigified.fbx")
glb = os.path.join(EXP, "golden-thumbs-rigified.glb")
try:
    bpy.ops.export_scene.fbx(filepath=fbx, use_selection=True, apply_unit_scale=True)
    print("FBX_OK", fbx, os.path.getsize(fbx))
    res['fbx'] = {"path": fbx, "bytes": os.path.getsize(fbx)}
except Exception as e:
    print("FBX_FAILED", type(e).__name__, e); res['fbx_error'] = str(e)
try:
    bpy.ops.export_scene.gltf(filepath=glb, export_format='GLB', export_selected=True)
    print("GLB_OK", glb, os.path.getsize(glb))
    res['glb'] = {"path": glb, "bytes": os.path.getsize(glb)}
except Exception as e:
    print("GLB_FAILED", type(e).__name__, e); res['glb_error'] = str(e)
with open(os.path.join(W, "export_result.json"), "w") as f:
    json.dump(res, f, indent=2)
print("EXPORT_JSON_WRITTEN")
