import bpy, sys, json, os
path = sys.argv[sys.argv.index("--")+1]
out = sys.argv[sys.argv.index("--")+2]
bpy.ops.wm.open_mainfile(filepath=path)
res={"file":path,"size":os.path.getsize(path),"objects":[],"armatures":[],"materials":[],"images":[],"actions":[]}
for ob in bpy.data.objects:
    d={"name":ob.name,"type":ob.type}
    if ob.type=='ARMATURE': d["bones"]=len(ob.data.bones)
    if ob.type=='MESH': d["verts"]=len(ob.data.vertices); d["polys"]=len(ob.data.polygons); d["mats"]=[m.name if m else None for m in ob.data.materials]
    res["objects"].append(d)
for m in bpy.data.materials:
    res["materials"].append({"name":m.name,"use_nodes":m.use_nodes})
for im in bpy.data.images:
    res["images"].append({"name":im.name,"packed":bool(im.packed_file),"size":list(im.size),"has_data":bool(im.has_data),"source":im.source,"filepath":im.filepath})
for act in bpy.data.actions:
    try: fr=list(act.frame_range)
    except: fr=[0,0]
    # count fcurves
    n=0
    try:
        for layer in act.layers:
            for strip in layer.strips:
                for cb in strip.channelbags: n+=len(cb.fcurves)
    except Exception as e: n=-1
    res["actions"].append({"name":act.name,"frame_range":fr,"fcurves":n})
json.dump(res, open(out,'w'), indent=1)
print("DONE", len(res["objects"]), len(res["materials"]), len(res["images"]), len(res["actions"]))
for a in res["actions"]: print("ACT",a)
for im in res["images"][:30]: print("IMG",im)
