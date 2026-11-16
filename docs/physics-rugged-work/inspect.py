import bpy, json, math
def dump(path, out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    try:
        bpy.ops.wm.open_mainfile(filepath=path)
    except Exception as e:
        json.dump({"error": str(e), "path": path}, open(out,"w"), indent=2); return
    data={"path":path,"objects":[],"armatures":{},"meshes":{}}
    for o in bpy.data.objects:
        d={"name":o.name,"type":o.type,"dims":[round(x,4) for x in o.dimensions],"loc":[round(x,4) for x in o.location]}
        if o.type=='ARMATURE' and o.data:
            d["bones"]=len(o.data.bones)
            d["bone_names"]=[b.name for b in o.data.bones][:20]
            data["armatures"][o.name]={"bones":len(o.data.bones),"names":[b.name for b in o.data.bones]}
        if o.type=='MESH' and o.data:
            d["verts"]=len(o.data.vertices); d["polys"]=len(o.data.polygons)
            d["shapekeys"]=[k.name for k in o.data.shape_keys.key_blocks] if o.data.shape_keys else []
            d["modifiers"]=[(m.type,m.name) for m in o.modifiers]
            data["meshes"][o.name]={"verts":len(o.data.vertices),"shapekeys":d["shapekeys"],"modifiers":d["modifiers"]}
        if o.type=='EMPTY':
            d["empty_display"]=o.empty_display_type
        data["objects"].append(d)
    json.dump(data, open(out,"w"), indent=2)
    print("wrote", out, len(data["objects"]), "objects")
dump("/home/hatch/workspace/browser_downloads/sess-1062573267/browser-download-20261103T175113.252892865Z-0-AnalHook_V1.0.0.blend", "/home/hatch/workspace/physics-rugged-work/analhook_inspect.json")
dump("/home/hatch/workspace/real-model-demo-v2/_kiriko/Kiriko blacked/Kiriko Blacked.blend", "/home/hatch/workspace/physics-rugged-work/kiriko_inspect.json")
