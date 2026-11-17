"""Mae knee black-patch probe 10: airtight corrective-key test (patched blend).

Renders 120deg from the probe-4 side camera, two variants:
  1-live.png       keys live (control — knee_120 key at 1.0)
  2-nokeys.png     knee JCM key drivers DELETED + values forced to 0,
                   with the evaluated values PRINTED right before the
                   render (proving the keys are actually 0 in the render).
If the patch vanishes in variant 2, the knee_120 corrective key (sculpt
push up to 8 mm) is the cause — it punches the base through the tight
(1.2 mm) and the boot.
Usage: blender -b --factory-startup -noaudio --python probe_undie_knee10.py -- <PATCH_BLEND> <TOOLS_JSON> <OUT_DIR>
"""
import bpy, json, sys, os, math
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:]
PATCH_BLEND, TOOLS_JSON, OUT_DIR = argv
os.makedirs(OUT_DIR, exist_ok=True)
tools = json.load(open(TOOLS_JSON))
sys.path.insert(0, "/home/hatch/workspace/_ceiling-100-20261116/build/w17-knee-fix/tools/reference/docs/build-a-bitch/ceiling/w18/tools")
from corrective_toolkit import corrective_keys as ck

bpy.ops.wm.open_mainfile(filepath=PATCH_BLEND)
scene = bpy.context.scene
scene.render.engine = "BLENDER_WORKBENCH"
scene.display.shading.light = 'STUDIO'
scene.display.shading.color_type = 'TEXTURE'
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.image_settings.file_format = "PNG"
scene.render.film_transparent = False
for ob in list(bpy.data.objects):
    if ob.type == 'MESH' and len(ob.data.vertices) > 100000:
        bpy.data.objects.remove(ob, do_unlink=True)
bpy.ops.object.light_add(type='SUN', location=(2, -3, 5))
bpy.context.active_object.data.energy = 3.0

_fans = json.load(open(os.path.join(os.path.dirname(TOOLS_JSON), "mae-okyra-fans.json")))
arm = next((o for o in bpy.data.objects if o.type == 'ARMATURE' and o.name == _fans.get("armature", "")), None)
if arm is None:
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
base = bpy.data.objects["MaeOkyra_BaseModel"]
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

saved = ck._snapshot_pose(arm, bones)
for b in bones:
    pb = arm.pose.bones[b]
    pb.rotation_mode = "XYZ"
    rot = [0.0, 0.0, 0.0]
    rot["XYZ".index(axis)] = math.radians(sign * 120)
    pb.rotation_euler = tuple(rot)
ck._update()

def knee_key_values():
    out = {}
    if base.data.shape_keys:
        for kb in base.data.shape_keys.key_blocks:
            if "knee" in kb.name and "leg_stretch" in kb.name:
                out[kb.name] = round(kb.value, 3)
    return out

def render(tag):
    scene.render.filepath = os.path.join(OUT_DIR, tag + ".png")
    bpy.ops.render.render(write_still=True)
    print("PROBE10 rendered", tag, "knee keys at render:", knee_key_values())

render("1-live")

# delete the knee-key drivers outright + force values to 0
sk = base.data.shape_keys
knee_names = [kb.name for kb in sk.key_blocks if "knee" in kb.name and "leg_stretch" in kb.name]
print("PROBE10 knee keys:", knee_names)
for name in knee_names:
    try:
        sk.driver_remove('key_blocks["%s"].value' % name)
        print("PROBE10 removed driver for", name)
    except (RuntimeError, TypeError) as e:
        print("PROBE10 no driver to remove for", name, e)
    sk.key_blocks[name].value = 0.0
bpy.context.view_layer.update()
print("PROBE10 knee keys after delete+zero (pre-render):", knee_key_values())
render("2-nokeys")
ck._restore_pose(arm, saved)
print("PROBE10-DONE")
