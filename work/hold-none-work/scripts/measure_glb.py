import bpy, sys, json, os
for f in sys.argv[sys.argv.index("--")+1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=f)
    meshes=[o for o in bpy.data.objects if o.type=='MESH']
    arms=[o for o in bpy.data.objects if o.type=='ARMATURE']
    tris=sum(len(o.data.polygons) for o in meshes); verts=sum(len(o.data.vertices) for o in meshes)
    print(json.dumps({"file":os.path.basename(f),"size":os.path.getsize(f),"meshes":len(meshes),"tris":tris,"verts":verts,
      "armatures":[(a.name,len(a.data.bones)) for a in arms],"bones_total":sum(len(a.data.bones) for a in arms),
      "mesh_names":[(o.name,len(o.data.polygons)) for o in meshes][:20],
      "actions":[(a.name,int(a.frame_range[0]),int(a.frame_range[1])) for a in bpy.data.actions]}, default=str), flush=True)
