import bpy, os
OUT="/home/hatch/workspace/walk-v2-2026-11-03/jessy_frames"
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/walk-v2-2026-11-03/jessy_walk_v2.blend")
sc=bpy.context.scene
for o in bpy.data.objects:
    if o.name.startswith('WGT'):
        try: o.hide_render=True
        except Exception: pass
sc.render.engine='CYCLES'; sc.render.resolution_x=480; sc.render.resolution_y=640
sc.cycles.samples=8; sc.cycles.use_denoising=True
sc.render.image_settings.file_format='PNG'
for f in range(1,52,2):
    p=os.path.join(OUT,f"f{f:03d}.png")
    if os.path.exists(p): print("SKIP", f); continue
    sc.frame_set(f); sc.render.filepath=p; bpy.ops.render.render(write_still=True)
    print("RENDERED", f, flush=True)
print("JESSY_FULL_DONE")
