import bpy, sys, os
argv=sys.argv[sys.argv.index("--")+1:]
BLEND, FRAME, OUTPATH = argv[0], int(argv[1]), argv[2]
bpy.ops.wm.open_mainfile(filepath=BLEND)
sc=bpy.context.scene
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=8
try: sc.cycles.use_denoising=False
except Exception: pass
sc.render.resolution_x=480; sc.render.resolution_y=480; sc.render.image_settings.file_format='PNG'
sc.frame_set(FRAME); sc.render.filepath=OUTPATH; bpy.ops.render.render(write_still=True)
print("ONE_DONE", FRAME, OUTPATH)
