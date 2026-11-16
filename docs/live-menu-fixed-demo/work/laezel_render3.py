import bpy, sys
argv=sys.argv[sys.argv.index("--")+1:]
blend, out = argv[0], argv[1]
bpy.ops.wm.open_mainfile(filepath=blend)
for o in bpy.data.objects:
    if o.type=='MESH' and (o.name.startswith('WGT-') or o.name.startswith('WGT_') or o.name.endswith('.Shape')):
        o.hide_render=True
sc=bpy.context.scene
print("CAMERA", sc.camera.name if sc.camera else None, flush=True)
# Downscale big textures in memory before render: 4096px textures are the RAM spike.
# This keeps colour/detail at 1024px for a 480px frame; original file untouched.
scaled=0
for img in bpy.data.images:
    try:
        w,h=img.size
        if w>1024 or h>1024:
            nw=int(w*1024/max(w,h)); nh=int(h*1024/max(w,h))
            img.scale(nw,nh); scaled+=1
    except Exception as e:
        print("SCALE_SKIP", img.name, e, flush=True)
print("SCALED_IMAGES", scaled, flush=True)
sc.render.engine='CYCLES'; sc.cycles.samples=8; sc.cycles.device='CPU'; sc.render.resolution_x=480; sc.render.resolution_y=480
sc.render.image_settings.file_format='PNG'
sc.render.filepath=out
bpy.ops.render.render(write_still=True)
print("LAEZEL_RENDER_DONE", out, flush=True)
