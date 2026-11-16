"""Test ONE frame (21, poke hold) from a 3/4 side camera.
Pure 90 deg side hides a midline front poke behind the body's near side
(proven by two test frames: old = poker floating, fixed = red sliver only).
3/4 camera: target + (0.65, 0.65, 0.25) — side AND front, so the red ball
in the dent and the dent contour are both visible, poker not occluded.
If this frame shows clear contact, the full video uses this camera.
"""
import bpy
from mathutils import Vector
D = "/home/hatch/workspace/deformation-work/kiriko/v2_side"
bpy.ops.wm.open_mainfile(filepath=D + "/kiriko_poke_side_v2fixed.blend")
scene = bpy.context.scene
target = Vector((0.0, 0.2876, 1.0655))
cam_loc = target + Vector((0.65, 0.65, 0.25))
cam = bpy.data.objects["Cam_Belly_Side"]
cam.location = cam_loc
d = target - cam_loc
cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
scene.camera = cam
print("34 CAMERA", [round(x, 4) for x in cam_loc], "target", [round(x, 4) for x in target], flush=True)
# Old side BG plane would clutter the 3/4 view — hide it, add a plane facing the new camera.
old = bpy.data.objects.get("BG_Plane_Side")
if old:
    old.hide_render = True
bpy.ops.mesh.primitive_plane_add(size=4.0, location=target + Vector((-0.65, -0.65, 0.0)))
bg = bpy.context.active_object; bg.name = "BG_Plane_34"
bd = cam_loc - bg.location
bg.rotation_euler = bd.to_track_quat('Z', 'Y').to_euler()
bgmat = bpy.data.materials.new("BGWhite34")
bgmat.use_nodes = True
em = bgmat.node_tree.nodes.new("ShaderNodeEmission")
em.inputs["Color"].default_value = (1, 1, 1, 1); em.inputs["Strength"].default_value = 1.0
outn = bgmat.node_tree.nodes.get("Material Output")
bgmat.node_tree.links.new(em.outputs[0], outn.inputs[0])
bg.data.materials.append(bgmat)
# Area light at the camera, pointing at target.
area = bpy.data.objects.get("Area_Side")
if area:
    area.location = cam_loc + Vector((0, 0, 0.3))
    ad = target - area.location
    area.rotation_euler = ad.to_track_quat('-Z', 'Y').to_euler()
scene.render.engine = 'CYCLES'; scene.cycles.device = 'CPU'
scene.cycles.samples = 32
try:
    scene.cycles.use_denoising = True; scene.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception as e:
    print("denoiser failed", repr(e))
scene.cycles.use_adaptive_sampling = True
scene.render.resolution_x = 640; scene.render.resolution_y = 480
scene.render.film_transparent = False
scene.render.image_settings.file_format = 'PNG'
scene.frame_set(21)
scene.render.filepath = D + "/test_frame21_34.png"
bpy.ops.render.render(write_still=True)
print("TEST_34_DONE", flush=True)
# Save the 3/4 camera setup for the full run (only if the test frame checks out).
bpy.ops.wm.save_as_mainfile(filepath=D + "/kiriko_poke_side_34.blend")
print("SAVED_34_BLEND", flush=True)
