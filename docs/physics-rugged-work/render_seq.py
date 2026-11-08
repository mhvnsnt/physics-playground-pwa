import bpy, math
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/physics-rugged-work/kiriko_analhook_test.blend")
sc=bpy.context.scene
sc.render.engine='BLENDER_WORKBENCH'
sc.render.resolution_x=480; sc.render.resolution_y=480
sc.frame_start=1; sc.frame_end=32; sc.render.fps=24
sc.render.filepath="/home/hatch/workspace/physics-rugged-work/frames/seq_"
sc.render.image_settings.file_format='PNG'
cam=bpy.data.objects.get("Camera")
cam.location=(1.0,-2.6,1.4); cam.rotation_euler=(math.radians(75),0,math.radians(20))
keep={"Kiriko Mesh","Hook","AnalHook_Armature","PropRoot","Camera"}
for o in bpy.data.objects:
    if o.type=='MESH' and o.name not in keep:
        o.hide_render=True
bpy.ops.render.render(animation=True)
print("sequence done")
