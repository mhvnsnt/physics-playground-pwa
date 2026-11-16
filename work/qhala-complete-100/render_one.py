import bpy, sys, time
blend, frame, out = sys.argv[-3], int(sys.argv[-2]), sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=blend)
sc=bpy.context.scene
sc.render.engine='CYCLES'; sc.cycles.samples=16; sc.cycles.use_denoising=True
sc.render.resolution_x=480; sc.render.resolution_y=640
sc.frame_set(frame); sc.render.filepath=out
t=time.time(); bpy.ops.render.render(write_still=True); print("FRAME",frame,"SECONDS",round(time.time()-t,1),"OUT",out)
