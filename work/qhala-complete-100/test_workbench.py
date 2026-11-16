import bpy, time
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/qhala-complete-100/qhala_pass2_light.blend")
sc=bpy.context.scene
sc.render.engine='BLENDER_WORKBENCH'
sc.display.shading.type='SOLID'; sc.display.shading.color_type='TEXTURE'; sc.display.shading.show_backface_culling=False
sc.render.resolution_x=480; sc.render.resolution_y=640
sc.frame_set(37); sc.render.filepath="/home/hatch/workspace/qhala-complete-100/test_wb37.png"
t=time.time()
try:
    bpy.ops.render.render(write_still=True); print("WB SECONDS", round(time.time()-t,1))
except Exception as e:
    print("WB FAILED", e)
