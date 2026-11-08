import bpy, sys, time
blend, frame, cam, out = sys.argv[-4], int(sys.argv[-3]), sys.argv[-2], sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=blend)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 32; sc.cycles.use_denoising = True
sc.render.resolution_x = 480; sc.render.resolution_y = 640
sc.camera = bpy.data.objects[cam]
sc.frame_set(frame); sc.render.filepath = out
t = time.time(); bpy.ops.render.render(write_still=True)
print("STILL", cam, frame, "SECONDS", round(time.time()-t, 1), "OUT", out, flush=True)
