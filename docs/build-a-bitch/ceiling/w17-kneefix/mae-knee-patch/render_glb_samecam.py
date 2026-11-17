"""Render the FRESH GLB from the exact probe-4 side camera at 120deg,
to test whether the thin black sliver at the front-inner crease is
inherent to Mae's GLB skinning or specific to the tools blend.

Usage: blender -b --factory-startup -noaudio --python render_glb_samecam.py -- <GLB> <TOOLS_JSON> <OUT_PNG>
"""
import bpy, json, sys, os, math
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
GLB, TOOLS_JSON, OUT = argv
tools = json.load(open(TOOLS_JSON))
sys.path.insert(0, "/home/hatch/workspace/_ceiling-100-20261116/build/w17-knee-fix/tools/reference/docs/build-a-bitch/ceiling/w18/tools")
from corrective_toolkit import corrective_keys as ck

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
scene = bpy.context.scene
scene.render.engine = "BLENDER_WORKBENCH"
scene.display.shading.light = 'STUDIO'
scene.display.shading.color_type = 'TEXTURE'
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.image_settings.file_format = "PNG"
scene.render.film_transparent = False
bpy.ops.object.light_add(type='SUN', location=(2, -3, 5))
bpy.context.active_object.data.energy = 3.0

_fans = json.load(open(os.path.join(os.path.dirname(TOOLS_JSON), "mae-okyra-fans.json")))
arm = next((o for o in bpy.data.objects if o.type == 'ARMATURE' and o.name == _fans.get("armature", "")), None)
if arm is None:
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
j = tools["joints"]["knee"]
child, axis, sign = j["child"], j.get("bend_axis", "X"), j["bend_sign"]
follower = j.get("follower")
bones = [child] + ([follower] if follower else [])
pivot_w = arm.matrix_world @ arm.pose.bones[child].head
loc = (pivot_w.x + (1.0 if pivot_w.x >= 0 else -1.0) * 1.3 * 0.95,
       pivot_w.y + 1.3 * 0.1, pivot_w.z + 1.3 * 0.25)
bpy.ops.object.camera_add(location=loc)
cam = bpy.context.active_object
d = pivot_w - cam.location
cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
scene.camera = cam
print("GLB-CAM pivot:", tuple(round(v, 3) for v in pivot_w),
      "cam at:", tuple(round(v, 3) for v in loc))
for b in bones:
    pb = arm.pose.bones[b]
    pb.rotation_mode = "XYZ"
    rot = [0.0, 0.0, 0.0]
    rot["XYZ".index(axis)] = math.radians(sign * 120)
    pb.rotation_euler = tuple(rot)
ck._update()
scene.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print("GLB-CAM-DONE", OUT)
