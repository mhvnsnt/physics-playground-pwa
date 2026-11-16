import bpy
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/physics-rugged-work/kiriko_analhook_test.blend")
sc=bpy.context.scene
sc.render.engine='BLENDER_WORKBENCH'
sc.display.shading.type='MATERIAL'
sc.render.resolution_x=480; sc.render.resolution_y=480
bpy.ops.wm.save_mainfile()
print("workbench set")
