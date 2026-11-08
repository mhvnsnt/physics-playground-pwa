import bpy
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/live-menu-fixed-demo/work/laezel_full_ready.blend")
sc=bpy.context.scene
print("CAMERA", sc.camera.name if sc.camera else None, flush=True)
print("MAXIMG", max(max(i.size) for i in bpy.data.images), "NIMG", len(bpy.data.images), flush=True)
sc.render.engine='CYCLES'; sc.cycles.samples=8; sc.cycles.device='CPU'; sc.render.resolution_x=480; sc.render.resolution_y=480
sc.render.image_settings.file_format='PNG'
sc.render.filepath="/home/hatch/workspace/live-menu-fixed-demo/work/laezel_textured_full.png"
bpy.ops.render.render(write_still=True)
print("LAEZEL_RENDER_DONE", flush=True)
