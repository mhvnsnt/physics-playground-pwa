import bpy, json, os, sys
path = "/home/hatch/workspace/real-model-demo-v2/_kiriko/Kiriko blacked/Kiriko Blacked.blend"
bpy.ops.wm.open_mainfile(filepath=path)
out={"file":path,"objects":[],"armatures":[],"actions":[],"meshes":[],"images":{"total":0,"packed":0,"missing":0,"names":[]}}
for o in bpy.data.objects:
    out["objects"].append({"name":o.name,"type":o.type,"parent":o.parent.name if o.parent else None})
    if o.type=='ARMATURE':
        pose=o.pose.bones if o.pose else []
        out["armatures"].append({"name":o.name,"bones":len(o.data.bones),"pose_bones":len(pose)})
    if o.type=='MESH':
        me=o.data
        mats=[m.name if m else None for m in me.materials]
        sk=list(me.shape_keys.key_blocks.keys()) if me.shape_keys else []
        out["meshes"].append({"name":o.name,"verts":len(me.vertices),"polys":len(me.polygons),"materials":mats,"shapekeys_count":len(sk),"shapekeys":sk[:30],"groups":len(o.vertex_groups)})
for a in bpy.data.actions:
    out["actions"].append({"name":a.name,"frame_range":list(a.frame_range)})
for im in bpy.data.images:
    out["images"]["total"]+=1
    if im.packed_file: out["images"]["packed"]+=1
    try:
        if im.filepath and not os.path.exists(bpy.path.abspath(im.filepath)) and not im.packed_file:
            out["images"]["missing"]+=1
    except Exception: pass
    out["images"]["names"].append(im.name)
out["collections"]=[c.name for c in bpy.data.collections]
out["total_verts"]=sum(m["verts"] for m in out["meshes"])
out["total_polys"]=sum(m["polys"] for m in out["meshes"])
with open("/home/hatch/workspace/no-regen-work/kiriko_full_check.json","w") as f: json.dump(out,f,indent=2)
print("KIRIKO_FULL_CHECK_DONE", out["total_verts"], out["total_polys"], len(out["armatures"]), len(out["actions"]), out["images"])
