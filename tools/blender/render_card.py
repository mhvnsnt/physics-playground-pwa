import bpy, sys, math
argv = sys.argv[sys.argv.index("--") + 1:]
blend, out = argv[0], argv[1]
bpy.ops.wm.open_mainfile(filepath=blend)
# Hide widgets and armature gizmo meshes, keep body/hair/eyes/clothes
for o in bpy.data.objects:
    if o.name.startswith("WGT-") or o.name.startswith("WGT_"):
        o.hide_render = True
# Fit camera to the COMBINED bbox of all visible character meshes (not one mesh:
# for Adri the largest mesh is hair, for Jessy a single-mesh fit cropped the body).
import mathutils
from mathutils import Vector
mins = Vector((1e9, 1e9, 1e9)); maxs = Vector((-1e9, -1e9, -1e9)); found = False
for o in bpy.data.objects:
    if o.type != 'MESH' or o.name.startswith("WGT") or o.hide_render:
        continue
    try:
        for corner in o.bound_box:
            w = o.matrix_world @ Vector(corner)
            mins.x = min(mins.x, w.x); mins.y = min(mins.y, w.y); mins.z = min(mins.z, w.z)
            maxs.x = max(maxs.x, w.x); maxs.y = max(maxs.y, w.y); maxs.z = max(maxs.z, w.z)
        found = True
    except Exception as e:
        print("BBOX SKIP", o.name, e)
print("COMBINED BBOX", mins, maxs, "found", found)
if found:
    centre = (mins + maxs) / 2
    size = maxs - mins
    # Height only: a ground disc / wide hair can inflate X/Y and shrink the
    # character in frame. Height is the true character scale here.
    h = max(size.z, 0.5)
    print("CENTRE", centre, "SIZE", size)
    cam_data = bpy.data.cameras.new("CardCam")
    cam = bpy.data.objects.new("CardCam", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    cam.location = (centre.x, centre.y - h*1.9, centre.z + h*0.25)
    direction = centre - cam.location
    cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = 50
    cam.data.clip_start = 0.01
    cam.data.clip_end = 100
# Lights: keep existing, add sun if none
if not any(o.type == 'LIGHT' for o in bpy.data.objects):
    bpy.ops.object.light_add(type='SUN', location=(2, -2, 5))
    bpy.ops.object.light_add(type='AREA', location=(-2, -2, 3))
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 32
scene.cycles.device = 'CPU'
scene.render.resolution_x = 1080
scene.render.resolution_y = 1080
scene.render.resolution_percentage = 100
scene.render.film_transparent = False
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = out
# grey studio background
world = bpy.data.worlds.new("CardWorld") if not bpy.data.worlds else bpy.data.worlds[0]
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
if bg: bg.inputs[0].default_value = (0.12, 0.13, 0.16, 1.0)
scene.world = world
try:
    bpy.ops.render.render(write_still=True)
    print("RENDER OK", out)
except Exception as e:
    print("RENDER FAIL", e)
    # fallback workbench
    scene.render.engine = 'BLENDER_WORKBENCH'
    bpy.ops.render.render(write_still=True)
    print("RENDER WORKBENCH OK", out)
