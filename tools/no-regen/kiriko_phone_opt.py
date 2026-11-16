import bpy, os
path = "/home/hatch/workspace/real-model-demo-v2/_kiriko/Kiriko blacked/Kiriko Blacked.blend"
bpy.ops.wm.open_mainfile(filepath=path)
keep = {"Kiriko Mesh","Kiriko Hair Mesh","Kiriko Eyebrowns Mesh","Genesis 8 Female Eyelashes Mesh","Kiriko","Kiriko_RIGIFY"}
bpy.ops.object.select_all(action='DESELECT')
for o in bpy.data.objects:
    if o.name in keep: o.select_set(True)
out="/home/hatch/workspace/no-regen-work/kiriko_phone_opt.glb"
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=True, export_apply=False, export_yup=True, export_skins=True, export_animations=False, export_image_format='JPEG', export_draco_mesh_compression_enable=True)
print("EXPORTED_OPT", out, os.path.getsize(out))
