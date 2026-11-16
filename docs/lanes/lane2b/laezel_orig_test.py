# Reproduction test: EXACT old-export route, but on the ORIGINAL file (unpruned).
# Same assignment as export_laezel2.py: Scene action -> BG3 Female Rig, frames 1-150, NONE images.
# If this GLB moves, the prune broke motion. If static, background evaluation cannot reproduce the old motion.
import bpy, os
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/real-model-demo-v2/_laezel/Lae'zel.blend")
rig = bpy.data.objects["BG3 Female Rig"]
act = bpy.data.actions.get("BG3 Female Rig.001|Scene")
if rig.animation_data is None: rig.animation_data_create()
rig.animation_data.action = act
print("ORIGTEST_ACTION", rig.animation_data.action.name, flush=True)
bpy.context.scene.frame_start, bpy.context.scene.frame_end = 1, 150
bpy.ops.export_scene.gltf(filepath="/home/hatch/workspace/lane2b-work/laezel_orig_test.glb", export_format='GLB', export_animations=True, export_force_sampling=True, export_frame_range=True, export_nla_strips=False, export_optimize_animation_size=True, export_image_format='NONE', export_morph=False, export_morph_normal=False, export_morph_tangent=False)
print("ORIGTEST_EXPORTED", os.path.getsize("/home/hatch/workspace/lane2b-work/laezel_orig_test.glb"), flush=True)
