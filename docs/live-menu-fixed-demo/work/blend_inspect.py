import bpy, sys, json, os
argv=sys.argv[sys.argv.index("--")+1:]
path, out = argv[0], argv[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
if path.endswith(".blend"):
    bpy.ops.wm.open_mainfile(filepath=path)
else:
    bpy.ops.import_scene.gltf(filepath=path)
res={"file":path,
 "meshes":[{"name":o.name,"verts":len(o.data.vertices) if o.type=='MESH' else 0,"mats":[m.name if m else None for m in o.data.materials] if o.type=='MESH' else []} for o in bpy.data.objects if o.type=='MESH'],
 "armatures":[{"name":o.name,"bones":len(o.pose.bones)} for o in bpy.data.objects if o.type=='ARMATURE'],
 "images":[{"name":i.name,"size":list(i.size),"packed":bool(i.packed_file),"filepath":i.filepath} for i in bpy.data.images],
 "shapekeys":{o.name:[k.name for k in o.data.shape_keys.key_blocks] if o.type=='MESH' and o.data.shape_keys else [] for o in bpy.data.objects if o.type=='MESH'},
 "materials":len(bpy.data.materials),
 "collections":[c.name for c in bpy.data.collections],
}
# image texture nodes with image
texnodes=[]
for m in bpy.data.materials:
    if m.use_nodes:
        for n in m.node_tree.nodes:
            if n.type=='TEX_IMAGE' and n.image: texnodes.append((m.name,n.image.name))
res["tex_image_nodes"]=texnodes
with open(out,"w") as f: json.dump(res,f,indent=1)
print("INSPECT_OK", path, "meshes",len(res["meshes"]),"arms",len(res["armatures"]),"images",len(res["images"]),"texnodes",len(texnodes))
for a in res["armatures"]: print(" ARM",a)
for i in res["images"][:40]: print(" IMG",i)
