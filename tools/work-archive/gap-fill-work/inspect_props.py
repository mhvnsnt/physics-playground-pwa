# Inspect-only pass over Toybox WORKING copies (originals never opened).
# Dumps: objects, armature actions, action fcurve counts, material node trees
# (TEX_IMAGE nodes + their links), image size/packed/filepath.
# Usage: blender -b --python inspect_props.py -- <workblend> [...]
import bpy, sys, os, json
for path in sys.argv[sys.argv.index("--") + 1:]:
    bpy.ops.wm.open_mainfile(filepath=path)
    d = {"file": os.path.basename(path), "objects": [], "actions": [], "materials": {}, "images": []}
    for o in bpy.data.objects:
        act = None
        if o.animation_data and o.animation_data.action:
            act = o.animation_data.action.name
        d["objects"].append({"name": o.name, "type": o.type, "action": act})
    for a in bpy.data.actions:
        fc = 0
        try:
            fc = sum(len(layer.strips) if hasattr(layer, "strips") else 0 for layer in a.layers) if hasattr(a, "layers") else len(a.fcurves)
        except Exception:
            pass
        try:
            fc = len(a.fcurves)
        except Exception:
            pass
        d["actions"].append({"name": a.name, "fcurves": fc})
    for m in bpy.data.materials:
        nodes, links = [], []
        if m.use_nodes and m.node_tree:
            for n in m.node_tree.nodes:
                info = {"name": n.name, "type": n.type}
                if n.type == "TEX_IMAGE" and n.image is not None:
                    info["image"] = n.image.name
                nodes.append(info)
            for l in m.node_tree.links:
                links.append({"from": f"{l.from_node.name}.{l.from_socket.name}",
                              "to": f"{l.to_node.name}.{l.to_socket.name}"})
        d["materials"][m.name] = {"nodes": nodes, "links": links}
    for i in bpy.data.images:
        d["images"].append({"name": i.name, "size": list(i.size),
                            "packed": bool(i.packed_file), "filepath": i.filepath,
                            "has_data": bool(i.pixels) if i.size[0] * i.size[1] > 0 else False})
    print("PROP_INSPECT_JSON " + json.dumps(d), flush=True)
