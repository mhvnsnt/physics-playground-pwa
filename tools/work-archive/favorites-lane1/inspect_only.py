import bpy, sys, os, json
argv=sys.argv[sys.argv.index("--")+1:]
blend, outdir=argv[0], argv[1]
os.makedirs(outdir, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=blend)
stats={}
stats["armatures"]=[{"name":a.name,"bones":len(a.bones)} for a in bpy.data.armatures]
stats["meshes"]=[{"name":m.name,"verts":len(m.vertices),"polys":len(m.polygons)} for m in bpy.data.meshes]
stats["materials"]=[m.name for m in bpy.data.materials]
stats["images"]=[{"name":im.name,"size":list(im.size),"packed":bool(im.packed_file),"filepath":im.filepath} for im in bpy.data.images]
stats["actions"]=[{"name":a.name,"frame_range":list(a.frame_range)} for a in bpy.data.actions]
stats["objects"]=[{"name":o.name,"type":o.type} for o in bpy.data.objects]
stats["shape_keys"]={m.name:[k.name for k in m.shape_keys.key_blocks] for m in bpy.data.meshes if m.shape_keys}
with open(os.path.join(outdir,"inspect.json"),"w") as f: json.dump(stats,f,indent=2)
print("INSPECT_DONE", len(stats["meshes"]), len(stats["armatures"]), len(stats["images"]), len(stats["actions"]))
