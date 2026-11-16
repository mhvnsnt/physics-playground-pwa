import bpy, os, json
W = "/home/hatch/workspace/blender-top3-work"
EXP = os.path.join(W, "exports")
os.makedirs(EXP, exist_ok=True)
res = {}

bpy.ops.wm.open_mainfile(filepath=os.path.join(W, "golden-thumbs-rigified.blend"))
char = bpy.data.objects.get("Character")
rig = bpy.data.objects.get("rig")
res['rig_bones'] = len(rig.data.bones)
res['char_verts'] = len(char.data.vertices)
res['char_polys'] = len(char.data.polygons)

# --- skinning attempt: parent with automatic weights ---
bpy.ops.object.select_all(action='DESELECT')
char.select_set(True); rig.select_set(True)
bpy.context.view_layer.objects.active = rig
try:
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    # count properly: vertex.groups is a list of (group_index, weight)
    gidx = {g.name: g.index for g in char.vertex_groups}
    nonempty = 0
    weighted_verts = 0
    for g in char.vertex_groups:
        n = sum(1 for v in char.data.vertices
                for (gi, w) in v.groups if gi == g.index and w > 0)
        if n > 0:
            nonempty += 1
    weighted_verts = sum(1 for v in char.data.vertices if len(v.groups) > 0)
    res['skin_attempt'] = {"parent": char.parent.name if char.parent else None,
                           "vertex_groups": len(char.vertex_groups),
                           "nonempty_groups": nonempty,
                           "weighted_verts": weighted_verts,
                           "total_verts": len(char.data.vertices)}
    print("SKIN_OK", res['skin_attempt'])
except Exception as e:
    res['skin_attempt'] = {"error": f"{type(e).__name__}: {e}"}
    print("SKIN_FAILED", res['skin_attempt'])

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(W, "golden-thumbs-skinned.blend"))
print("SAVED_SKINNED")

# --- export selected: Character + rig only ---
bpy.ops.object.select_all(action='DESELECT')
char.select_set(True); rig.select_set(True)
bpy.context.view_layer.objects.active = rig
fbx = os.path.join(EXP, "golden-thumbs-rigified.fbx")
glb = os.path.join(EXP, "golden-thumbs-rigified.glb")
try:
    bpy.ops.export_scene.fbx(filepath=fbx, use_selection=True, apply_unit_scale=True)
    res['fbx'] = {"path": fbx, "bytes": os.path.getsize(fbx)}
    print("FBX_OK", res['fbx'])
except Exception as e:
    res['fbx_error'] = f"{type(e).__name__}: {e}"; print("FBX_FAILED", res['fbx_error'])
try:
    bpy.ops.export_scene.gltf(filepath=glb, export_format='GLB', use_selection=True)
    res['glb'] = {"path": glb, "bytes": os.path.getsize(glb)}
    print("GLB_OK", res['glb'])
except Exception as e:
    res['glb_error'] = f"{type(e).__name__}: {e}"; print("GLB_FAILED", res['glb_error'])
with open(os.path.join(W, "export_result2.json"), "w") as f:
    json.dump(res, f, indent=2)
print("EXPORT_JSON_WRITTEN")
