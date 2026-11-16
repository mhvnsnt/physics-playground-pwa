import bpy, sys, json
argv=sys.argv[sys.argv.index("--")+1:]
out={}
for path in argv:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    arms=[o for o in bpy.data.objects if o.type=='ARMATURE']
    meshes=[o for o in bpy.data.objects if o.type=='MESH']
    info={"armatures":[(a.name,len(a.data.bones)) for a in arms],"meshes":[(m.name,len(m.data.vertices)) for m in meshes]}
    if arms:
        bones=[b.name for b in arms[0].data.bones]
        info["bones"]=bones
        # samples
        for kw in ["Finger","Thumb","Toe","Pectoral","Butt","Thigh","Shin","Foot","Shldr","Forearm","Hand","Collar","head","neck","spine","pelvis","hip"]:
            info[kw]=[b for b in bones if kw.lower() in b.lower()]
    out[path]=info
    print(json.dumps(info,indent=1)[:4000])
    for o in list(bpy.data.objects): bpy.data.objects.remove(o,do_unlink=True)
print("DONE")
