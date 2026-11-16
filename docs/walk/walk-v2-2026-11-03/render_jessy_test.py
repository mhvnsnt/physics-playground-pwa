import bpy, os
OUT="/home/hatch/workspace/walk-v2-2026-11-03/jessy_frames"
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/walk-v2-2026-11-03/jessy_walk_v2.blend")
sc=bpy.context.scene
print("CAMERA", sc.camera.name if sc.camera else None, "ENGINE", sc.render.engine, "FRAME_END", sc.frame_end)
print("LIGHTS", [o.name for o in bpy.data.objects if o.type=='LIGHT'])
print("MESHES", [(o.name, o.hide_render) for o in bpy.data.objects if o.type=='MESH'][:20])
sc.render.engine='CYCLES'; sc.render.resolution_x=480; sc.render.resolution_y=640
sc.cycles.samples=8; sc.cycles.use_denoising=True
sc.render.image_settings.file_format='PNG'
for f in (1,26,52):
    sc.frame_set(f); sc.render.filepath=os.path.join(OUT,f"f{f:03d}.png"); bpy.ops.render.render(write_still=True)
    print("RENDERED", f)
