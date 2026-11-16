import bpy, sys, json, os
for src in sys.argv[sys.argv.index("--")+1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    try: bpy.ops.wm.open_mainfile(filepath=src)
    except Exception as e: print("OPEN_RAISED", os.path.basename(src), str(e)[:120], flush=True)
    imgs=[]
    for im in bpy.data.images:
        imgs.append({"name":im.name,"packed":bool(im.packed_file),"filepath":im.filepath,
                     "size":list(im.size) if im.size else None,"has_data":im.has_data,
                     "exists_on_disk":os.path.exists(bpy.path.abspath(im.filepath)) if im.filepath else False})
    mats=sum(1 for m in bpy.data.materials if m.users)
    print(json.dumps({"file":os.path.basename(src),"images":len(imgs),"materials":mats,
      "packed":sum(1 for i in imgs if i["packed"]),"missing_ext":sum(1 for i in imgs if i["filepath"] and not i["exists_on_disk"]),
      "sample":[i["name"] for i in imgs[:6]]}), flush=True)
