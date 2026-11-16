import bpy, sys, json, os
argv = sys.argv[sys.argv.index("--") + 1:]
path, out = argv[0], argv[1]
bpy.ops.wm.open_mainfile(filepath=path)
info = {"file": path, "size": os.path.getsize(path)}
arms = []
for o in bpy.data.objects:
    if o.type == 'ARMATURE':
        arms.append({"name": o.name, "bones": len(o.data.bones),
                     "pose_bones": len(o.pose.bones)})
info["armatures"] = arms
acts = []
for a in bpy.data.actions:
    try:
        fr = a.frame_range
    except Exception:
        fr = [0, 0]
    nch = 0
    try:
        for fc in a.layers[0].strips[0].channelbag.fcurves:
            nch += 1
    except Exception:
        try:
            nch = len(a.fcurves)
        except Exception:
            nch = -1
    acts.append({"name": a.name, "frame_range": [float(fr[0]), float(fr[1])], "channels": nch})
info["actions"] = acts
meshes = []
for o in bpy.data.objects:
    if o.type == 'MESH':
        mats = [m.name if m else None for m in o.data.materials]
        mods = [(m.type, m.object.name if getattr(m, 'object', None) else None) for m in o.modifiers]
        meshes.append({"name": o.name, "verts": len(o.data.vertices), "polys": len(o.data.polygons),
                       "materials": mats, "modifiers": mods,
                       "parent": o.parent.name if o.parent else None})
info["meshes"] = meshes
imgs = []
for im in bpy.data.images:
    try:
        packed = im.packed_file is not None
    except Exception:
        packed = False
    imgs.append({"name": im.name, "size": list(im.size), "packed": packed,
                 "filepath": im.filepath})
info["images"] = {"count": len(imgs), "packed": sum(1 for i in imgs if i["packed"]),
                  "max_dim": max([max(i["size"]) for i in imgs] or [0]), "list": imgs[:80]}
info["objects_total"] = len(bpy.data.objects)
info["shape_keys"] = {}
for o in bpy.data.objects:
    if o.type == 'MESH' and o.data.shape_keys:
        info["shape_keys"][o.name] = [kb.name for kb in o.data.shape_keys.key_blocks]
with open(out, "w") as f:
    json.dump(info, f, indent=1)
print("INSPECT_DONE", out)
for a in arms:
    print("ARM", a)
for a in acts:
    print("ACT", a)
print("MESHES", len(meshes), "IMAGES", info["images"]["count"], "packed", info["images"]["packed"])
