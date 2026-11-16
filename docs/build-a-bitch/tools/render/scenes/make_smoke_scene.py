#!/usr/bin/env python3
"""Build the neutral smoke-test scene: primitives only, no characters.

Run INSIDE Blender:
  blender -b --python scenes/make_smoke_scene.py -- scenes/smoke.blend

Scene: ground plane, a cube, a smooth sphere and a cone with three plain
coloured materials, a sun + area light, and a camera that dollies/orbits
over 24 frames while the sphere rolls across the frame. Deliberately boring:
it exists to prove the pipeline (both engines, chunking, assembly) end to
end, not to be content.
"""
import math, os, sys

import bpy

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
out = argv[0] if argv else os.path.join(os.path.dirname(os.path.abspath(__file__)), "smoke.blend")

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.frame_start, scene.frame_end = 1, 24
scene.render.fps = 24
scene.render.resolution_x, scene.render.resolution_y = 640, 360

def mat(name, rgba):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = rgba
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.55
    return m

red = mat("SmokeRed", (0.72, 0.08, 0.05, 1))
teal = mat("SmokeTeal", (0.03, 0.42, 0.45, 1))
grey = mat("SmokeGrey", (0.5, 0.5, 0.52, 1))

bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0))
bpy.context.object.data.materials.append(grey)

bpy.ops.mesh.primitive_cube_add(size=1.6, location=(-1.8, 0.6, 0.8))
bpy.context.object.data.materials.append(red)

bpy.ops.mesh.primitive_cone_add(radius1=0.8, depth=1.8, location=(2.1, 0.8, 0.9))
bpy.context.object.data.materials.append(grey)

bpy.ops.mesh.primitive_uv_sphere_add(radius=0.65, location=(-3.4, -0.8, 0.65))
sphere = bpy.context.object
sphere.data.materials.append(teal)
for p in sphere.data.polygons:
    p.use_smooth = True
sphere.keyframe_insert("location", frame=1)
sphere.location.x = 3.4
sphere.rotation_euler.z = -4.0
sphere.keyframe_insert("location", frame=24)
sphere.keyframe_insert("rotation_euler", frame=24)

bpy.ops.object.light_add(type="SUN", location=(4, -3, 7))
bpy.context.object.data.energy = 3.0
bpy.ops.object.light_add(type="AREA", location=(-3, 3, 5))
bpy.context.object.data.energy = 600
bpy.context.object.data.shape = "DISK"
bpy.context.object.data.size = 4

world = bpy.data.worlds.new("SmokeWorld")
scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.75, 0.8, 0.88, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.7

bpy.ops.object.camera_add()
cam = bpy.context.object
scene.camera = cam
for frame, ang in ((1, -0.65), (24, 0.65)):
    scene.frame_set(frame)
    r = 8.5
    cam.location = (r * math.sin(ang), -r * math.cos(ang), 3.4)
    # look at the scene centre
    import mathutils
    direction = mathutils.Vector((0, 0, 0.7)) - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cam.keyframe_insert("location", frame=frame)
    cam.keyframe_insert("rotation_euler", frame=frame)

scene.frame_set(1)
os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out))
print(f"smoke scene saved -> {out}")
