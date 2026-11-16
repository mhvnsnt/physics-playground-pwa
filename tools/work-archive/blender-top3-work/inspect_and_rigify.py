import bpy, os, json, traceback

SRC = "/home/hatch/workspace/local-models/primaries/golden-thumbs-feminine-humanoid-base-mesh.blend"
OUT = "/home/hatch/workspace/blender-top3-work"
os.makedirs(OUT, exist_ok=True)
res = {}

# --- open base file ---
bpy.ops.wm.open_mainfile(filepath=SRC)
print("OPENED", SRC)
for o in bpy.data.objects:
    print("OBJ", o.type, o.name, "loc", tuple(round(v,4) for v in o.location))
    if o.type == 'MESH':
        me = o.data
        tris = len(me.polygons)
        print("MESH", o.name, "verts", len(me.vertices), "polys", tris,
              "dims", tuple(round(v,4) for v in o.dimensions))
        res['mesh'] = {"name": o.name, "verts": len(me.vertices), "polys": tris,
                       "dims": [round(v,4) for v in o.dimensions]}
    if o.type == 'ARMATURE':
        print("ARMATURE", o.name, "bones", len(o.data.bones))
        res['source_armature'] = {"name": o.name, "bones": len(o.data.bones)}
res.setdefault('source_armature', None)

# --- Rigify availability ---
try:
    bpy.ops.preferences.addon_enable(module='rigify')
    print("RIGIFY_ENABLED", 'rigify' in bpy.context.preferences.addons)
    res['rigify_enabled'] = 'rigify' in bpy.context.preferences.addons
except Exception as e:
    print("RIGIFY_ENABLE_FAILED", type(e).__name__, e)
    res['rigify_enabled'] = False
    traceback.print_exc()

# --- add human metarig ---
meta = None
if res['rigify_enabled']:
    try:
        bpy.ops.object.select_all(action='DESELECT')
        # 5.2 operator name
        try:
            bpy.ops.object.armature_human_metarig_add()
        except Exception:
            bpy.ops.object.armature_basic_human_metarig_add()
        meta = bpy.context.object
        print("METARIG", meta.name, "edit_bones", len(meta.data.edit_bones))
        res['metarig'] = {"name": meta.name, "edit_bones": len(meta.data.edit_bones),
                          "bone_names": [b.name for b in meta.data.edit_bones]}
    except Exception as e:
        print("METARIG_FAILED", type(e).__name__, e)
        traceback.print_exc()
        res['metarig_error'] = f"{type(e).__name__}: {e}"

# --- generate rig ---
if meta is not None:
    try:
        bpy.ops.object.mode_set(mode='POSE')
        bpy.ops.pose.rigify_generate()
        rig = bpy.context.object
        print("GENERATED", rig.name, "pose_bones", len(rig.pose.bones),
              "data_bones", len(rig.data.bones))
        res['generated_rig'] = {"name": rig.name, "pose_bones": len(rig.pose.bones),
                                "data_bones": len(rig.data.bones)}
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "golden-thumbs-rigified.blend"))
        print("SAVED_RIGIFIED")
        res['rigified_blend'] = os.path.join(OUT, "golden-thumbs-rigified.blend")
    except Exception as e:
        print("GENERATE_FAILED", type(e).__name__, e)
        traceback.print_exc()
        res['generate_error'] = f"{type(e).__name__}: {e}"

with open(os.path.join(OUT, "inspect_result.json"), "w") as f:
    json.dump(res, f, indent=2)
print("RESULT_JSON_WRITTEN")
