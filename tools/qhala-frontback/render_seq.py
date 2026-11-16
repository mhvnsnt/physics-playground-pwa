import bpy, sys, time, os
blend, cam, outdir, start, end, step = sys.argv[-6], sys.argv[-5], sys.argv[-4], int(sys.argv[-3]), int(sys.argv[-2]), int(sys.argv[-1])
bpy.ops.wm.open_mainfile(filepath=blend)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 32; sc.cycles.use_denoising = True
sc.render.use_persistent_data = True
sc.render.resolution_x = 480; sc.render.resolution_y = 640
sc.render.image_settings.file_format = 'PNG'
sc.camera = bpy.data.objects[cam]
os.makedirs(outdir, exist_ok=True)
for fr in range(start, end+1, step):
    out = os.path.join(outdir, f"frame_{fr:04d}.png")
    if os.path.exists(out):
        print("SKIP", fr, flush=True); continue
    sc.frame_set(fr); sc.render.filepath = out
    t = time.time(); bpy.ops.render.render(write_still=True)
    print("FRAME", fr, "SECONDS", round(time.time()-t, 1), flush=True)
print("SEQ_DONE", cam, flush=True)
