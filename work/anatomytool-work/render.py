import bpy
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/anatomytool-work/Z-Anatomy.blend")
keep=["Heart","Diaphragm","Sacrum","Urinary bladder","Spleen","Pancreas"]
for o in bpy.data.objects:
    o.hide_render = o.name not in keep
    o.hide_viewport = o.name not in keep
# camera front (looking along -Y? model front is -Y based on rectus at -0.082)
import mathutils
bpy.ops.object.camera_add(location=(0,-2.5,1.1), rotation=(math.radians(90),0,0) if False else (1.5708,0,0))
import math
cam=bpy.context.active_object
bpy.context.scene.camera=cam
bpy.context.scene.render.engine='BLENDER_WORKBENCH'
bpy.context.scene.render.resolution_x=800
bpy.context.scene.render.resolution_y=800
bpy.context.scene.render.image_settings.media_type='IMAGE'
bpy.context.scene.render.image_settings.file_format='PNG'
bpy.context.scene.render.filepath="/home/hatch/workspace/anatomytool-work/anatomy-demo.png"
bpy.context.scene.display.shading.type='SOLID'
bpy.ops.render.render(write_still=True)
print("rendered")
