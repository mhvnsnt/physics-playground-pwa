import bpy, sys, os
argv=sys.argv[sys.argv.index("--")+1:]
FRAME=int(argv[0]); OUTPATH=argv[1]
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/walk-v2-2026-11-03/jessy_walk_v2.blend")
sc=bpy.context.scene
for o in bpy.data.objects:
    if o.name.startswith('WGT'):
        try: o.hide_render=True
        except Exception: pass
sc.render.engine='CYCLES'; sc.render.resolution_x=360; sc.render.resolution_y=480
sc.cycles.samples=6; sc.cycles.use_denoising=True
sc.render.image_settings.file_format='PNG'
sc.frame_set(FRAME); sc.render.filepath=OUTPATH; bpy.ops.render.render(write_still=True)
print("ONE_DONE", FRAME)
