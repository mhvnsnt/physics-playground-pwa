import bpy, time
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/qhala-complete-100/qhala_pass2_work.blend") if False else None
# Use pass2 work if it exists, else complete master with a simple pose? pass2 work was never saved (script died before save), so rebuild pose quickly is not possible here.
# Instead time a Cycles still of the complete master at rest, frame 1, 480x640, 16 samples.
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/qhala-complete-100/qhala_COMPLETE.blend")
sc=bpy.context.scene
sc.render.engine='CYCLES'; sc.cycles.samples=16; sc.cycles.use_denoising=True
sc.render.resolution_x=480; sc.render.resolution_y=640
sc.render.filepath="/home/hatch/workspace/qhala-complete-100/test_cycles.png"
t=time.time(); bpy.ops.render.render(write_still=True); print("CYCLES TEST SECONDS", time.time()-t)
