import bpy, sys, os
argv = sys.argv[sys.argv.index("--")+1:]
src, outdir = argv[0], argv[1]
os.makedirs(outdir, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=src)
bpy.ops.object.select_all(action='DESELECT')
for o in bpy.data.objects:
    if o.name.startswith("WGT-") or o.name.startswith("Carbine") or "Carbine" in o.name:
        continue
    if o.type=='MESH':
        if len(o.data.polygons)>0:
            mod=o.modifiers.new(name="PhoneDecimate", type='DECIMATE'); mod.ratio=0.5
        o.select_set(True)
    elif o.type=='ARMATURE':
        o.select_set(True)
out=os.path.join(outdir,"astra_phone.glb")
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_apply=True, use_selection=True)
print("PHONE_GLB_BYTES", os.path.getsize(out) if os.path.exists(out) else 0, out)
