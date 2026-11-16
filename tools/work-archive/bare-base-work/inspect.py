import bpy, sys, json, os
path = sys.argv[sys.argv.index("--")+1]
out = sys.argv[sys.argv.index("--")+2]
bpy.ops.wm.open_mainfile(filepath=path)
res = {"file": path, "objects": [], "armatures": [], "images": [], "actions": []}
for o in bpy.data.objects:
    d = {"name": o.name, "type": o.type, "hide_render": o.hide_render, "parent": o.parent.name if o.parent else None}
    if o.type == 'MESH':
        d["verts"] = len(o.data.vertices)
        d["materials"] = [m.name if m else None for m in o.data.materials]
        d["vgroups"] = len(o.vertex_groups)
        d["shapekeys"] = len(o.data.shape_keys.key_blocks) if o.data.shape_keys else 0
        d["modifiers"] = [(m.type, m.name, getattr(m, 'object', None).name if getattr(m, 'object', None) else None) for m in o.modifiers]
    if o.type == 'ARMATURE':
        d["bones"] = len(o.data.bones)
        d["pose_bones"] = len(o.pose.bones)
    res["objects"].append(d)
    if o.type == 'ARMATURE':
        res["armatures"].append({"name": o.name, "bones": len(o.data.bones)})
for im in bpy.data.images:
    res["images"].append({"name": im.name, "packed": bool(im.packed_file), "size": list(im.size), "has_data": im.has_data, "filepath": im.filepath})
for a in bpy.data.actions:
    res["actions"].append(a.name)
json.dump(res, open(out, "w"), indent=1)
print("WROTE", out, "objects", len(res["objects"]), "images", len(res["images"]))
