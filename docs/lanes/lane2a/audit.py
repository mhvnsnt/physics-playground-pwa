import bpy, json, sys, os
mode = sys.argv[sys.argv.index('--')+1]
path = sys.argv[sys.argv.index('--')+2]
out = sys.argv[sys.argv.index('--')+3]
bpy.ops.wm.read_factory_settings(use_empty=True)
if path.endswith('.blend'):
    bpy.ops.wm.open_mainfile(filepath=path)
else:
    bpy.ops.import_scene.gltf(filepath=path)
res = {"file": path, "size": os.path.getsize(path)}
res["images"] = []
for im in bpy.data.images:
    fp = im.filepath if hasattr(im, 'filepath') else ''
    res["images"].append({"name": im.name, "filepath": fp, "packed": bool(im.packed_file), "has_data": bool(im.has_data), "size": [im.size[0], im.size[1]] if im.size else None})
res["missing_images"] = [i for i in res["images"] if not i["packed"] and i["filepath"] and not os.path.exists(bpy.path.abspath(i["filepath"]))]
# for .blend, packed check: images with filepath but no packed file and file not beside blend are missing; also report all non-packed
res["nonpacked_images"] = [i for i in res["images"] if not i["packed"]]
res["armatures"] = [{"name": o.name, "bones": len(o.data.bones), "scale": list(o.scale), "location": list(o.location)} for o in bpy.data.objects if o.type=='ARMATURE']
res["actions"] = [a.name for a in bpy.data.actions]
meshes=[]
for o in bpy.data.objects:
    if o.type!='MESH': continue
    m=o.data
    sk=[]
    if m.shape_keys:
        for kb in m.shape_keys.key_blocks:
            sk.append({"name": kb.name, "value": kb.value})
    mods=[{"type": md.type, "object": md.object.name if getattr(md,'object',None) else None} for md in o.modifiers]
    # bounds in world-ish: use bound_box
    try:
        bb=[list(v) for v in o.bound_box]
    except Exception as e:
        bb=str(e)
    meshes.append({"name": o.name, "verts": len(m.vertices), "polys": len(m.polygons), "materials": [mt.name if mt else None for mt in m.materials], "groups": len(o.vertex_groups), "shape_keys": sk, "modifiers": mods, "scale": list(o.scale), "location": list(o.location), "bound_box": bb, "hidden": o.hide_render})
res["meshes"]=meshes
res["materials"]=[]
for mt in bpy.data.materials:
    if mt is None: continue
    nodes=[]
    if mt.use_nodes and mt.node_tree:
        for n in mt.node_tree.nodes:
            if n.type=='TEX_IMAGE':
                img=n.image.name if n.image else None
                nodes.append({"node": n.name, "image": img, "image_filepath": n.image.filepath if n.image else None, "packed": bool(n.image.packed_file) if n.image else None})
    res["materials"].append({"name": mt.name, "tex_image_nodes": nodes})
with open(out,'w') as f: json.dump(res,f,indent=1)
print("WROTE", out, "images", len(res["images"]), "missing_like", len(res["missing_images"]), "nonpacked", len(res["nonpacked_images"]), "arms", [(a["name"],a["bones"]) for a in res["armatures"]], "meshes", len(meshes))
