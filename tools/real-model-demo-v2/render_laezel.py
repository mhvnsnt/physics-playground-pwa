import bpy
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/real-model-demo-v2/_laezel/Lae'zel.blend")
keep = {"BG3 Female Rig", "BG3 Female", "BG3 Eye Moisture"}
for ob in list(bpy.data.objects):
    if ob.name not in keep:
        bpy.data.objects.remove(ob, do_unlink=True)
rig = bpy.data.objects["BG3 Female Rig"]
act = bpy.data.actions.get("BG3 Female Rig.001|Scene")
if rig.animation_data is None: rig.animation_data_create()
rig.animation_data.action = act
# neutral world, compositing off
world = bpy.data.worlds[0] if bpy.data.worlds else bpy.data.worlds.new("World")
bpy.context.scene.world = world
world.use_nodes = False
world.color = (0.5, 0.5, 0.55)
bpy.context.scene.use_nodes = False
# camera
bpy.ops.object.camera_add(location=(0, 1.2, 3.5), rotation=(1.35, 0, 0))
cam = bpy.context.active_object
bpy.context.scene.camera = cam
# light
bpy.ops.object.light_add(type='SUN', location=(3, 5, 4))
bpy.context.scene.render.engine = 'CYCLES'
bpy.context.scene.cycles.device = 'CPU'
bpy.context.scene.cycles.samples = 16
bpy.context.scene.render.resolution_x = 480
bpy.context.scene.render.resolution_y = 270
bpy.context.scene.render.fps = 30
bpy.context.scene.frame_start = 1
bpy.context.scene.frame_end = 60
bpy.context.scene.render.filepath = "/home/hatch/workspace/real-model-demo-v2/vframes2/frame_"
bpy.context.scene.render.image_settings.file_format = 'PNG'
import os
os.makedirs("/home/hatch/workspace/real-model-demo-v2/vframes2", exist_ok=True)
bpy.ops.render.render(animation=True)
print("RENDER_DONE")
