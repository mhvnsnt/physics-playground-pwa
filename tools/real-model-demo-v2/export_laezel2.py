import bpy
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/real-model-demo-v2/_laezel/Lae'zel.blend")
keep = {"BG3 Female Rig", "BG3 Female", "BG3 Eye Moisture"}
for ob in list(bpy.data.objects):
    if ob.name not in keep:
        bpy.data.objects.remove(ob, do_unlink=True)
for act in list(bpy.data.actions):
    if act.name != "BG3 Female Rig.001|Scene":
        bpy.data.actions.remove(act)
rig = bpy.data.objects["BG3 Female Rig"]
act = bpy.data.actions.get("BG3 Female Rig.001|Scene")
if rig.animation_data is None: rig.animation_data_create()
rig.animation_data.action = act
bpy.context.scene.frame_start, bpy.context.scene.frame_end = 1, 150
bpy.context.scene.render.fps = 30
bpy.ops.export_scene.gltf(filepath="/home/hatch/workspace/real-model-demo-v2/laezel_real.glb", export_format='GLB', export_animations=True, export_force_sampling=True, export_frame_range=True, export_nla_strips=False, export_optimize_animation_size=True, export_image_format='NONE', export_morph=False, export_morph_normal=False, export_morph_tangent=False)
print("EXPORTED2")
