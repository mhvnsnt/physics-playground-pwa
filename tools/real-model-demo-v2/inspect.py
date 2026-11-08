import bpy, sys, json, os
path = sys.argv[sys.argv.index("--")+1]
bpy.ops.wm.open_mainfile(filepath=path)
out = {"file": path, "blender": bpy.app.version_string, "armatures": [], "actions": [], "meshes": [], "objects": len(bpy.data.objects)}
for a in bpy.data.armatures:
    out["armatures"].append({"name": a.name, "bones": len(a.bones)})
for act in bpy.data.actions:
    try:
        fr = act.frame_range
    except Exception:
        fr = [0, 0]
    out["actions"].append({"name": act.name, "frames": [float(fr[0]), float(fr[1])]})
for m in bpy.data.meshes:
    out["meshes"].append({"name": m.name, "verts": len(m.vertices), "polys": len(m.polygons), "shape_keys": len(m.shape_keys.key_blocks) if m.shape_keys else 0})
# shape keys / materials texture check
imgs = [i.name for i in bpy.data.images]
out["images"] = imgs[:60]
out["image_count"] = len(imgs)
missing = [i.name for i in bpy.data.images if i.source == 'FILE' and i.filepath and not os.path.exists(bpy.path.abspath(i.filepath))]
out["missing_image_paths_sample"] = missing[:10]
print("INSPECT_JSON:" + json.dumps(out))
