import bpy, json, os, sys
def info(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    try:
        bpy.ops.wm.open_mainfile(filepath=path)
    except Exception as e:
        return {"path":path,"error":str(e)}
    out={"path":path,"size":os.path.getsize(path),"objects":[]}
    for o in bpy.data.objects:
        d={"name":o.name,"type":o.type,"dims":list(o.dimensions) if hasattr(o,'dimensions') else None,
           "loc":list(o.location),"hide":o.hide_get() if hasattr(o,'hide_get') else None,
           "parent":o.parent.name if o.parent else None}
        if o.type=='MESH':
            m=o.data; d.update({"verts":len(m.vertices),"polys":len(m.polygons),"mats":len(m.materials),
              "shapekeys":[k.name for k in m.shape_keys.key_blocks] if m.shape_keys else [],
              "vgroups":len(o.vertex_groups),"modifiers":[(md.type,md.name) for md in o.modifiers]})
        if o.type=='ARMATURE':
            a=o.data; d.update({"bones":len(a.bones),"pose_bones":len(o.pose.bones),
              "bone_names":[b.name for b in a.bones][:400]})
        if o.type=='EMPTY':
            d.update({"empty_type":o.empty_display_type})
        out["objects"].append(d)
    out["images"]=[(i.name,i.size[:],i.packed_file is not None) for i in bpy.data.images]
    out["materials"]=[m.name for m in bpy.data.materials]
    out["actions"]=[a.name for a in bpy.data.actions]
    out["armatures"]={a.name:len(a.bones) for a in bpy.data.armatures}
    return out
res={}
for label,path in [("kiriko",os.path.expanduser("~/workspace/real-model-demo-v2/_kiriko/Kiriko blacked/Kiriko Blacked.blend")),
 ("analhook",os.path.expanduser("~/workspace/browser_downloads/sess-1062573267/browser-download-20261103T175113.252892865Z-0-AnalHook_V1.0.0.blend"))]:
    res[label]=info(path)
    print("====",label,"objects:",len(res[label].get("objects",[])))
    for o in res[label].get("objects",[]):
        print(o)
    print("armatures:",res[label].get("armatures"),"actions:",res[label].get("actions"),"images:",len(res[label].get("images",[])))
with open(os.path.expanduser("~/workspace/lane12-physics-rugged-test/work/inspect.json"),"w") as f:
    json.dump(res,f,indent=1,default=str)
