import bpy, time
blend = "/home/hatch/workspace/qhala-frontback-work/qhala_armfix.blend"
bpy.ops.wm.open_mainfile(filepath=blend)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 32; sc.cycles.use_denoising = True
sc.render.resolution_x = 480; sc.render.resolution_y = 640
for cam, out in (("Qhala_Camera", "/home/hatch/workspace/qhala-frontback-work/armfix_front73.png"),
                 ("Qhala_Camera_Back", "/home/hatch/workspace/qhala-frontback-work/armfix_back73.png")):
    sc.camera = bpy.data.objects[cam]
    sc.frame_set(73); sc.render.filepath = out
    t = time.time(); bpy.ops.render.render(write_still=True)
    print("STILL", cam, 73, "SECONDS", round(time.time()-t, 1), "OUT", out, flush=True)
print("ARMFIX_STILLS_DONE", flush=True)
