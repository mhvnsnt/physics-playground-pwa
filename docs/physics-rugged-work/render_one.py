import bpy
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/physics-rugged-work/kiriko_analhook_test.blend")
sc=bpy.context.scene
sc.render.engine='BLENDER_WORKBENCH'
sc.render.resolution_x=480; sc.render.resolution_y=480
sc.frame_start=16; sc.frame_end=16
sc.render.filepath="/home/hatch/workspace/physics-rugged-work/frames/test_frame16.png"
# hide heavy extras, keep body mesh, prop, camera, lights
keep={"Kiriko Mesh","Hook","AnalHook_Armature","PropRoot","Camera"}
for o in bpy.data.objects:
    if o.type=='MESH' and o.name not in keep:
        o.hide_render=True
print("rendering frame 16 workbench, kept:", keep)
bpy.ops.render.render(write_still=True)
print("done")
