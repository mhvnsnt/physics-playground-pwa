# Inspect action fcurves + scene range + Sharpie Grip links (working copies only).
import bpy, sys, os, json
for path in sys.argv[sys.argv.index("--") + 1:]:
    bpy.ops.wm.open_mainfile(filepath=path)
    d = {"file": os.path.basename(path),
         "frame": [bpy.context.scene.frame_start, bpy.context.scene.frame_end],
         "actions": [], "grip": None}
    for a in bpy.data.actions:
        fcs = []
        try:
            for fc in a.fcurves:
                pts = [(kp.co[0], kp.co[1]) for kp in fc.keyframe_points]
                fcs.append({"data_path": fc.data_path, "index": fc.array_index, "keys": pts[:6], "nkeys": len(pts)})
        except Exception as e:
            fcs = [{"error": str(e)}]
        # layered actions (Blender 5.x): also try layers/strips
        if not fcs and hasattr(a, "layers"):
            for layer in a.layers:
                for strip in layer.strips:
                    ch = getattr(strip, "channelbag", None)
                    if ch:
                        for fc in ch.fcurves:
                            pts = [(kp.co[0], kp.co[1]) for kp in fc.keyframe_points]
                            fcs.append({"data_path": fc.data_path, "index": fc.array_index, "keys": pts[:6], "nkeys": len(pts)})
        d["actions"].append({"name": a.name, "fcurves": fcs})
    m = bpy.data.materials.get("Sharpie_Grip")
    if m and m.use_nodes and m.node_tree:
        d["grip"] = {"links": [(l.from_node.name + "." + l.from_socket.name, l.to_node.name + "." + l.to_socket.name) for l in m.node_tree.links],
                     "texnodes": [(n.name, n.image.name if n.image else None, list(n.image.size) if n.image else None, bool(n.image.packed_file) if n.image else None) for n in m.node_tree.nodes if n.type == "TEX_IMAGE"]}
    print("ACT_INSPECT_JSON " + json.dumps(d), flush=True)
