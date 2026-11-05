import bpy, json, sys
from collections import Counter
out = {"file": bpy.data.filepath}
arms = []
for arm in bpy.data.armatures:
    bones = arm.bones
    names = [b.name for b in bones]
    arms.append({
        "name": arm.name, "bones": len(bones),
        "DEF": sum(1 for n in names if n.startswith("DEF-")),
        "MCH": sum(1 for n in names if n.startswith("MCH-")),
        "ORG": sum(1 for n in names if n.startswith("ORG-")),
        "sample": names[:40],
        "root_bones": [b.name for b in bones if b.parent is None][:20],
    })
out["armatures"] = arms
meshes = []
for ob in bpy.data.objects:
    if ob.type != "MESH":
        continue
    me = ob.data
    keys = []
    if me.shape_keys:
        keys = [kb.name for kb in me.shape_keys.key_blocks]
    mods = [(m.type, m.name) for m in ob.modifiers]
    mats = [s.name if s else None for s in me.materials]
    meshes.append({
        "name": ob.name, "verts": len(me.vertices), "polys": len(me.polygons),
        "parent": ob.parent.name if ob.parent else None,
        "hide_render": ob.hide_render, "shapekeys": len(keys), "shapekey_sample": keys[:12],
        "modifiers": mods, "materials": mats, "uv_layers": len(me.uv_layers),
        "vertex_groups": len(ob.vertex_groups),
    })
meshes.sort(key=lambda m: -m["verts"])
out["meshes"] = meshes
out["objects_by_type"] = dict(Counter(o.type for o in bpy.data.objects))
out["images"] = [{"name": i.name, "size": list(i.size), "packed": bool(i.packed_file),
                  "filepath": i.filepath} for i in bpy.data.images]
out["materials"] = []
for mt in bpy.data.materials:
    nodes = []
    if mt.use_nodes and mt.node_tree:
        nodes = [n.type for n in mt.node_tree.nodes]
    out["materials"].append({"name": mt.name, "use_nodes": mt.use_nodes, "node_types": nodes})
out["actions"] = [a.name for a in bpy.data.actions]
out["drivers"] = sum(len(o.animation_data.drivers) for o in bpy.data.objects if o.animation_data)
print("TEARDOWN_JSON_START")
print(json.dumps(out))
print("TEARDOWN_JSON_END")
