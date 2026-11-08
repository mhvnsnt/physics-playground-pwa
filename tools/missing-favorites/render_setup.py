import bpy, math
from mathutils import Vector, Matrix
import mathutils

def look_at(obj, target, up=(0,0,1)):
    # Camera / light: -Z points at target, Y up-ish
    loc = obj.location
    direction = Vector(target) - loc
    rot = direction.to_track_quat('-Z', 'Y')
    obj.rotation_euler = rot.to_euler()

sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.samples = 128
sc.cycles.use_denoising = True
sc.cycles.device = 'CPU'
sc.render.resolution_x = 720
sc.render.resolution_y = 960
sc.render.resolution_percentage = 100
sc.render.film_transparent = False
sc.render.image_settings.file_format = 'PNG'

# Plain neutral world, no HDR garden
world = sc.world
world.use_nodes = True
nt = world.node_tree
for n in list(nt.nodes):
    nt.nodes.remove(n)
bg = nt.nodes.new('ShaderNodeBackground')
bg.inputs['Color'].default_value = (0.32, 0.32, 0.35, 1.0)
bg.inputs['Strength'].default_value = 1.0
out = nt.nodes.new('ShaderNodeOutputWorld')
nt.links.new(bg.outputs['Background'], out.inputs['Surface'])
print("WORLD set plain grey")

# Camera, front = -Y (face/eyes are at Y negative)
if 'Qhala_Camera' not in bpy.data.objects:
    cam_data = bpy.data.cameras.new('Qhala_Camera')
    cam = bpy.data.objects.new('Qhala_Camera', cam_data)
    bpy.context.collection.objects.link(cam)
else:
    cam = bpy.data.objects['Qhala_Camera']
cam.location = (0.0, -3.1, 1.05)
look_at(cam, (0.0, 0.0, 0.92))
cam.data.lens = 50
cam.data.type = 'PERSP'
sc.camera = cam
print("CAMERA", list(cam.location), list(cam.rotation_euler))

def add_sun(name, loc, target, energy, color=(1,1,1,1)):
    if name in bpy.data.objects:
        o = bpy.data.objects[name]
    else:
        o = bpy.data.objects.new(name, bpy.data.lights.new(name, 'SUN'))
        bpy.context.collection.objects.link(o)
    o.location = Vector(loc)
    look_at(o, target)
    o.data.energy = energy
    o.data.color = color[:3]
    return o

def add_area(name, loc, target, energy, size=1.5, color=(1,1,1,1)):
    if name in bpy.data.objects:
        o = bpy.data.objects[name]
    else:
        o = bpy.data.objects.new(name, bpy.data.lights.new(name, 'AREA'))
        bpy.context.collection.objects.link(o)
    o.location = Vector(loc)
    look_at(o, target)
    o.data.energy = energy
    o.data.size = size
    o.data.color = color[:3]
    return o

add_sun('Qhala_KeySun', (1.5, -3.0, 3.5), (0,0,0.9), 3.0)
add_sun('Qhala_RimSun', (-1.0, 3.0, 2.5), (0,0,1.0), 1.5, (0.8,0.9,1.0,1.0))
add_area('Qhala_Fill', (-1.8, -2.8, 1.6), (0,0,1.0), 400, 2.0)
add_area('Qhala_Front', (0.0, -2.8, 1.2), (0,0,1.0), 600, 2.0)
print("LIGHTS done")
bpy.ops.wm.save_mainfile()
print("SAVED with render setup")
