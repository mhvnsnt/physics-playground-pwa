import bpy, sys, json, os
# args after --
argv = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
src, outdir = argv[0], argv[1]
os.makedirs(outdir, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=src)
objs=[]
total_verts=0; total_tris=0; arm_bones=0
for o in bpy.data.objects:
    info={"name":o.name,"type":o.type}
    if o.type=='MESH':
        me=o.data; v=len(me.vertices); tris=sum(len(p.vertices)-2 for p in me.polygons)
        info.update({"verts":v,"tris":tris,"materials":len(me.materials)})
        total_verts+=v; total_tris+=tris
    if o.type=='ARMATURE':
        info.update({"bones":len(o.data.bones)}); arm_bones+=len(o.data.bones)
    objs.append(info)
# select all for export
bpy.ops.object.select_all(action='SELECT')
out=os.path.join(outdir, os.path.splitext(os.path.basename(src))[0]+".glb")
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_apply=True)
report={"source":src,"objects":objs,"total_mesh_verts":total_verts,"total_mesh_tris":total_tris,"total_armature_bones":arm_bones,"glb":out,"glb_bytes":os.path.getsize(out) if os.path.exists(out) else 0}
print("INSPECT_JSON:"+json.dumps(report))
with open(os.path.join(outdir,"inspect.json"),"w") as f: json.dump(report,f,indent=2)
