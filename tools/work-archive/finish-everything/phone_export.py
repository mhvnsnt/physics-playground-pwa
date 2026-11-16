import bpy, sys, json, os
argv = sys.argv[sys.argv.index("--")+1:]
src, outdir = argv[0], argv[1]
os.makedirs(outdir, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=src)
# Hide Rigify widget meshes (WGT-*) and weapon armatures from export, decimate character meshes to 0.5
for o in list(bpy.data.objects):
    if o.name.startswith("WGT-") or o.name.startswith("Carbine"):
        o.hide_set(True); o.hide_render=True
    if o.type=='MESH' and not o.name.startswith("WGT-"):
        # only decimate if it has polygons
        if len(o.data.polygons)>0:
            mod=o.modifiers.new(name="PhoneDecimate", type='DECIMATE'); mod.ratio=0.5
bpy.ops.object.select_all(action='DESELECT')
for o in bpy.data.objects:
    if not o.hide_get() and o.type in ('MESH','ARMATURE'):
        o.select_set(True)
out=os.path.join(outdir,"astra_phone.glb")
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_apply=True, export_selected=True)
print("PHONE_GLB_BYTES", os.path.getsize(out) if os.path.exists(out) else 0, out)
