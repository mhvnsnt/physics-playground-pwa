"""Render the Kiriko Hair Mesh alone (front + back) for visual inspection.
Usage:
  blender --background <blend> --python render_hair.py -- --outdir /path
EEVEE, bright background, hair mesh only.
"""
import bpy
import sys
import math
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
outdir = "/tmp"
for i, a in enumerate(argv):
    if a == "--outdir" and i + 1 < len(argv):
        outdir = argv[i + 1]

# hide everything except the hair mesh
hair = bpy.data.objects.get("Kiriko Hair Mesh")
for o in bpy.data.objects:
    o.hide_render = (o != hair)
    o.hide_viewport = (o != hair)

# render settings: EEVEE, bright
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.render.resolution_x = 540
scene.render.resolution_y = 960
scene.render.resolution_percentage = 100
scene.render.film_transparent = False
# bright world
world = bpy.data.worlds["World"]
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
bg.inputs[0].default_value = (0.9, 0.9, 0.9, 1.0)
bg.inputs[1].default_value = 1.0

# lights: sun + area
sun_data = bpy.data.lights.new("Sun", type="SUN")
sun_data.energy = 3.0
sun = bpy.data.objects.new("Sun", sun_data)
sun.rotation_euler = (math.radians(50), 0, math.radians(30))
scene.collection.objects.link(sun)
area_data = bpy.data.lights.new("Area", type="AREA")
area_data.energy = 200.0
area_data.shape = "DISK"
area_data.size = 1.0
area = bpy.data.objects.new("Area", area_data)
area.location = (0, -1.0, 2.5)
area.rotation_euler = (math.radians(20), 0, 0)
scene.collection.objects.link(area)

# camera from hair bbox centre
bb = [hair.matrix_world @ Vector(c) for c in hair.bound_box]
xs = [c.x for c in bb]; ys = [c.y for c in bb]; zs = [c.z for c in bb]
cx, cy, cz = (min(xs)+max(xs))/2, (min(ys)+max(ys))/2, (min(zs)+max(zs))/2
print("HAIR CENTRE", cx, cy, cz, "SIZE", max(xs)-min(xs), max(ys)-min(ys), max(zs)-min(zs))

cam_data = bpy.data.cameras.new("Cam")
cam_data.lens = 50
cam = bpy.data.objects.new("Cam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam

def look_at(obj, target):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()

# BACK view (camera on +Y, like the v151 body pass)
cam.location = (cx, cy + 0.85, cz + 0.05)
look_at(cam, (cx, cy, cz))
scene.render.filepath = outdir + "/hair_back.png"
bpy.ops.render.render(write_still=True)
print("RENDERED back ->", scene.render.filepath)

# FRONT view (camera on -Y, face side)
cam.location = (cx, cy - 0.85, cz + 0.05)
look_at(cam, (cx, cy, cz))
scene.render.filepath = outdir + "/hair_front.png"
bpy.ops.render.render(write_still=True)
print("RENDERED front ->", scene.render.filepath)
print("HAIR_RENDER_DONE")
