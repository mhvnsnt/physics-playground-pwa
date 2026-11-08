import bpy, sys, os, json
path = sys.argv[sys.argv.index('--')+1]
out = sys.argv[sys.argv.index('--')+2]
bpy.ops.wm.open_mainfile(filepath=path)
res={"file":path,"size":os.path.getsize(path),"objects":[],"armatures":{},"images_missing":[],"images_total":0,"actions":[],"shapekeys":{}}
for o in bpy.data.objects:
    if o.type=='MESH':
        me=o.data
        res["objects"].append({"name":o.name,"verts":len(me.vertices),"polys":len(me.polygons),"hidden":o.hide_render,"materials":len(me.materials),"groups":len(o.vertex_groups)})
    if o.type=='ARMATURE':
        a=o.data
        res["armatures"][o.name]={"bones":len(a.bones),"pose_bones":len(o.pose.bones)}
for im in bpy.data.images:
    res["images_total"]+=1
    if im.filepath and not os.path.exists(bpy.path.abspath(im.filepath)) and not im.packed_file:
        res["images_missing"].append(im.filepath)
    # packed check handled: if no filepath and no packed, internal
for act in bpy.data.actions:
    try: rng=(int(act.frame_range[0]),int(act.frame_range[1]))
    except: rng=None
    res["actions"].append({"name":act.name,"range":rng})
for o in bpy.data.objects:
    if o.type=='MESH' and o.data.shape_keys:
        res["shapekeys"][o.name]=len(o.data.shape_keys.key_blocks)
json.dump(res, open(out,'w'), indent=1)
print("WROTE",out, "meshes",len(res["objects"]),"arm",res["armatures"],"imgs",res["images_total"],"missing",len(res["images_missing"]),"actions",len(res["actions"]))
