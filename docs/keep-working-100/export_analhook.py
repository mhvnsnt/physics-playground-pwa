import bpy, os
src="/home/hatch/workspace/browser_downloads/sess-1062573267/browser-download-20261103T175113.252892865Z-0-AnalHook_V1.0.0.blend"
out="/home/hatch/workspace/keep-working-100/exports/AnalHook_phone.glb"
bpy.ops.wm.open_mainfile(filepath=src)
for o in list(bpy.data.objects):
    if o.name.startswith("WGT") or o.name.startswith("WDGT"):
        bpy.data.objects.remove(o, do_unlink=True)
print("REMAINING", [(o.type, o.name) for o in bpy.data.objects])
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_yup=True, export_apply=True, export_materials='EXPORT', use_selection=False)
print("EXPORTED", out, os.path.getsize(out))
