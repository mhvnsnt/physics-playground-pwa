import bpy, sys, json
path = sys.argv[sys.argv.index("--")+1]
out = sys.argv[sys.argv.index("--")+2]
bpy.ops.wm.open_mainfile(filepath=path)
res = {"file": path, "objects": [], "armatures": [], "images": [], "actions": [a.name for a in bpy.data.actions]}
for o in bpy.data.objects:
    d = {"name": o.name, "type": o.type, "hide_render": o.hide_render}
    if o.type == 'MESH':
        d["verts"] = len(o.data.vertices)
        d["materials"] = [m.name if m else None for m in o.data.materials]
        d["vgroups"] = len(o.vertex_groups)
        d["shapekeys"] = len(o.data.shape_keys.key_blocks) if o.data.shape_keys else 0
        d["modifiers"] = [(m.type, m.name) for m in o.modifiers]
    if o.type == 'ARMATURE':
        d["bones"] = len(o.data.bones)
        res["armatures"].append({"name": o.name, "bones": len(o.data.bones)})
    res["objects"].append(d)
for im in bpy.data.images:
    # do NOT touch has_data/size (loads pixels); packed flag is metadata
    try: packed = bool(im.packed_file)
    except Exception: packed = None
    res["images"].append({"name": im.name, "packed": packed, "filepath": im.filepath})
json.dump(res, open(out, "w"), indent=1)
print("WROTE", out, flush=True)
