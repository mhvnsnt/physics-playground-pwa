import bpy, sys, json, os

def clear():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    for coll in (bpy.data.meshes, bpy.data.armatures, bpy.data.actions,
                 bpy.data.images, bpy.data.materials, bpy.data.curves):
        for x in list(coll):
            try:
                coll.remove(x)
            except Exception:
                pass

def measure(path):
    clear()
    bpy.ops.import_scene.gltf(filepath=path)
    meshes, arms, others = [], [], []
    total_verts = total_tris = 0
    for o in bpy.data.objects:
        if o.type == 'MESH':
            me = o.data
            v = len(me.vertices)
            tris = sum(len(p.vertices) - 2 for p in me.polygons)
            total_verts += v; total_tris += tris
            sk = me.shape_keys.key_blocks.keys() if (me.shape_keys and me.shape_keys.key_blocks) else []
            meshes.append({"name": o.name, "verts": v, "tris": tris,
                           "materials": [m.name if m else None for m in me.materials],
                           "shape_keys": len(sk),
                           "vertex_groups": len(o.vertex_groups)})
        elif o.type == 'ARMATURE':
            arms.append({"name": o.name, "bones": len(o.data.bones),
                         "bone_names_sample": [b.name for b in o.data.bones[:12]]})
        else:
            others.append({"name": o.name, "type": o.type})
    actions = []
    for a in bpy.data.actions:
        fr = a.frame_range
        actions.append({"name": a.name, "frame_start": fr[0], "frame_end": fr[1],
                        "frames": fr[1] - fr[0],
                        "real": (fr[1] - fr[0]) > 0})
    images = []
    for im in bpy.data.images:
        try:
            w, h = im.size[0], im.size[1]
        except Exception:
            w = h = 0
        try:
            has_data = im.has_data
        except Exception:
            has_data = None
        images.append({"name": im.name, "width": w, "height": h,
                       "source": im.source, "filepath": im.filepath,
                       "packed": im.packed_file is not None,
                       "has_data": has_data, "users": im.users})
    # material image nodes with missing image
    missing_nodes = []
    for mat in bpy.data.materials:
        if mat.node_tree:
            for n in mat.node_tree.nodes:
                if n.type == 'TEX_IMAGE' and n.image is None:
                    missing_nodes.append({"material": mat.name, "node": n.name})
    # jiggle-ish bone names across all armatures
    jiggle = []
    keys = ('breast', 'bust', 'butt', 'thigh', 'belly', 'hair', 'tail', 'skirt', 'chest')
    for arm in bpy.data.objects:
        if arm.type == 'ARMATURE':
            for b in arm.data.bones:
                bl = b.name.lower()
                if any(k in bl for k in keys):
                    jiggle.append({"armature": arm.name, "bone": b.name})
    return {
        "source": path, "source_bytes": os.path.getsize(path),
        "objects_total": len(bpy.data.objects),
        "mesh_count": len(meshes), "meshes": meshes,
        "total_verts": total_verts, "total_tris": total_tris,
        "armatures": arms, "total_bones": sum(a["bones"] for a in arms),
        "other_objects": others,
        "actions": actions, "action_count": len(actions),
        "images": images, "image_count": len(images),
        "missing_image_nodes": missing_nodes,
        "jiggle_bone_hits": jiggle[:60], "jiggle_bone_hit_count": len(jiggle),
    }

argv = sys.argv[sys.argv.index("--") + 1:]
outdir = argv[0]
os.makedirs(outdir, exist_ok=True)
results = {}
for label, path in (("scarlett", "/home/hatch/workspace/hold-none-work/src/Scarlett.glb"),
                    ("madelyn", "/home/hatch/workspace/hold-none-work/src/Madelyn.glb")):
    r = measure(path)
    results[label] = r
    with open(os.path.join(outdir, label + ".json"), "w") as f:
        json.dump(r, f, indent=2)
    print("MEASURED", label, "meshes", r["mesh_count"], "tris", r["total_tris"],
          "bones", r["total_bones"], "actions", r["action_count"],
          "images", r["image_count"], "missing_nodes", len(r["missing_image_nodes"]))
with open(os.path.join(outdir, "both.json"), "w") as f:
    json.dump(results, f, indent=2)
print("DONE")
