import bpy, sys, mathutils
argv=sys.argv[sys.argv.index("--")+1:]
blend, out = argv[0], argv[1]
bpy.ops.wm.open_mainfile(filepath=blend)
for o in bpy.data.objects:
    if o.type=='MESH' and (o.name.startswith('WGT-') or o.name.startswith('WGT_') or o.name.endswith('.Shape')):
        o.hide_render=True
sc=bpy.context.scene
print("CAMERA", sc.camera.name if sc.camera else None)
# Memory saver: cap texture resolution for this single frame (textures are mostly 4096px; 1024 keeps colour/detail, slashes RAM)
sc.render.use_simplify=True
sc.render.simplify_subdivision=0
try:
    sc.cycles.texture_limit='1024'
    print("TEXTURE_LIMIT", sc.cycles.texture_limit)
except Exception as e:
    print("TEXTURE_LIMIT_FAIL", e)
sc.render.engine='CYCLES'; sc.cycles.samples=8; sc.cycles.device='CPU'; sc.render.resolution_x=480; sc.render.resolution_y=480
sc.render.image_settings.file_format='PNG'
sc.render.filepath=out
bpy.ops.render.render(write_still=True)
print("LAEZEL_RENDER_DONE", out)
