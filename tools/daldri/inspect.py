import bpy, json, os
src = "/home/hatch/workspace/browser_downloads/sess-730209713/browser-download-20261103T170424.632030939Z-5-Daldri_Final_2.02_H9dlq2G.blend"
bpy.ops.wm.open_mainfile(filepath=src)
out = {"blender_version": bpy.app.version_string, "objects": [], "armatures": [], "images": [], "materials": [], "actions": []}
for o in bpy.data.objects:
    d = {"name": o.name, "type": o.type, "parent": o.parent.name if o.parent else None}
    if o.type == 'ARMATURE':
        d["bones"] = len(o.data.bones)
        d["bone_names_sample"] = [b.name for b in o.data.bones[:20]]
    if o.type == 'MESH':
        d["verts"] = len(o.data.vertices)
        d["polys"] = len(o.data.polygons)
        d["shapekeys"] = [sk.name for sk in o.data.shape_keys.key_blocks] if o.data.shape_keys else []
        d["modifiers"] = [(m.type, m.name, getattr(m, 'object', None).name if getattr(m, 'object', None) else None) for m in o.modifiers]
        d["materials"] = [m.name if m else None for m in o.data.materials]
        d["vertex_groups_sample"] = [g.name for g in o.vertex_groups[:20]]
        d["vertex_group_count"] = len(o.vertex_groups)
    out["objects"].append(d)
    if o.type == 'ARMATURE':
        out["armatures"].append({"name": o.name, "bones": len(o.data.bones), "pose_bones": len(o.pose.bones)})
for im in bpy.data.images:
    out["images"].append({"name": im.name, "size": list(im.size), "packed": bool(im.packed_file), "filepath": im.filepath, "has_data": im.has_data})
for m in bpy.data.materials:
    out["materials"].append({"name": m.name, "use_nodes": m.use_nodes, "node_types": [n.type for n in m.node_tree.nodes] if m.use_nodes else []})
for a in bpy.data.actions:
    out["actions"].append({"name": a.name, "frame_range": list(a.frame_range) if hasattr(a, 'frame_range') else None})
# missing files via library? report images with no data
out["images_missing_data"] = [i["name"] for i in out["images"] if not i["has_data"]]
out["scene"] = {"camera": bpy.context.scene.camera.name if bpy.context.scene.camera else None, "render_engine": bpy.context.scene.render.engine, "frame": [bpy.context.scene.frame_start, bpy.context.scene.frame_end]}
with open("/home/hatch/workspace/daldri-work/inspect.json","w") as f: json.dump(out, f, indent=2)
print("OBJECTS", len(out["objects"]), "ARM", out["armatures"], "IMAGES", len(out["images"]), "MISSING", out["images_missing_data"])
for o in out["objects"][:60]: print(o)
