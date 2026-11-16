# Inspect-only: list objects/materials/images/actions in the Lae'zel FEMALE working copy.
# No save, no export. Used to prove the female-only keep-set before exporting.
import bpy, os, json
path = "/home/hatch/workspace/gap-fill-work/work/laezel/Lae'zel.blend"
bpy.ops.wm.open_mainfile(filepath=path)
out = {"objects": [], "materials": {}, "images": [], "actions": []}
for o in bpy.data.objects:
    out["objects"].append({"name": o.name, "type": o.type,
                           "parent": o.parent.name if o.parent else None})
for m in bpy.data.materials:
    imgs = []
    if m.use_nodes and m.node_tree:
        for n in m.node_tree.nodes:
            if n.type == "TEX_IMAGE" and n.image is not None:
                imgs.append({"node": n.name, "image": n.image.name,
                             "packed": bool(n.image.packed_file),
                             "size": list(n.image.size) if n.image.size else None})
    out["materials"][m.name] = imgs
for i in bpy.data.images:
    out["images"].append({"name": i.name, "packed": bool(i.packed_file),
                          "size": list(i.size), "filepath": i.filepath})
out["actions"] = [a.name for a in bpy.data.actions]
print("LAEZEL_INSPECT_JSON " + json.dumps(out))
with open("/home/hatch/workspace/gap-fill-work/work/laezel_inspect.json", "w") as f:
    json.dump(out, f, indent=1)
