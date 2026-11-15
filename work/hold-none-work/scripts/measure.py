import bpy, sys, json, os
def stats(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    try:
        bpy.ops.wm.open_mainfile(filepath=path)
        err=""
    except Exception as e:
        err=str(e)
    meshes=[o for o in bpy.data.objects if o.type=='MESH']
    arms=[o for o in bpy.data.objects if o.type=='ARMATURE']
    tris=0; verts=0
    for o in meshes:
        try:
            me=o.data; tris+=len(me.polygons); verts+=len(me.vertices)
        except Exception: pass
    bones=sum(len(a.data.bones) for a in arms) if arms else 0
    sk=[]
    for o in meshes:
        if o.data.shape_keys:
            sk.append((o.name, len(o.data.shape_keys.key_blocks), [kb.name for kb in o.data.shape_keys.key_blocks][:8]))
    print(json.dumps({"file":os.path.basename(path),"meshes":len(meshes),"tris":tris,"verts":verts,
      "armatures":[(a.name,len(a.data.bones)) for a in arms],"bones_total":bones,
      "actions":[(a.name, int(a.frame_range[0]), int(a.frame_range[1])) for a in bpy.data.actions],
      "shape_keys":sk[:6],"open_error":err}, default=str), flush=True)
for f in sys.argv[sys.argv.index("--")+1:]:
    stats(f)
