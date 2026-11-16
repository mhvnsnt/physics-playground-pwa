import bpy, os
OUT="/home/hatch/workspace/walk-fix-2026-11-03/adri"
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT,"adri_walk.blend"))
sc=bpy.context.scene
print("CAMERA", sc.camera.name if sc.camera else None)
for o in bpy.data.objects:
    if o.name.startswith('WGT'):
        try: o.hide_render=True
        except Exception: pass
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=8
try: sc.cycles.use_denoising=False
except Exception: pass
sc.render.resolution_x=480; sc.render.resolution_y=480
sc.render.image_settings.file_format='PNG'
os.makedirs(os.path.join(OUT,"frames"), exist_ok=True)
for f in range(1, sc.frame_end+1):
    sc.frame_set(f); sc.render.filepath=os.path.join(OUT,"frames",f"f{f:03d}.png"); bpy.ops.render.render(write_still=True); print("FRAME_DONE", f, flush=True)
print("RENDER_DONE", sc.frame_end)
