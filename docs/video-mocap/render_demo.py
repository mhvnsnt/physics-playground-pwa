#!/usr/bin/env python3
"""Render a short preview of a retargeted GLB: EEVEE, 480x480, sampled frames.
Usage (Blender): blender --background --python render_demo.py -- <glb> <out_png> <out_mp4_frames_dir>
Renders frame at 25%, 50%, 75% of action range as PNGs (first = thumbnail),
then ffmpeg (outside Blender) assembles them + a few more into mp4.
Inside Blender we render N=12 sampled frames to out dir as frame_####.png.
"""
import bpy, sys, os, math

argv = sys.argv[sys.argv.index("--") + 1:]
glb, outdir = argv[0], argv[1]
os.makedirs(outdir, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
arm = next((o for o in bpy.data.objects if o.type == 'ARMATURE'), None)
# Jay 2026-11-03 bright-lighting rule: bright, well-lit, plain background,
# subject clearly visible — NO dark/moody lighting unless Jay asks for it
# for that specific render. World = plain white, film NOT transparent.
world = bpy.data.worlds.new("BrightPlain")
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
bg.inputs["Strength"].default_value = 1.0
bpy.context.scene.world = world
bpy.context.scene.render.film_transparent = False
# lights
bpy.ops.object.light_add(type='SUN', location=(2, -2, 5))
sun = bpy.context.active_object; sun.data.energy = 3.0
bpy.ops.object.light_add(type='AREA', location=(-3, -3, 3))
area = bpy.context.active_object; area.data.energy = 500.0
bpy.ops.object.light_add(type='AREA', location=(3, 3, 3))
area2 = bpy.context.active_object; area2.data.energy = 500.0
# camera fitted to meshes bbox
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
mins = [1e9, 1e9, 1e9]; maxs = [-1e9, -1e9, -1e9]
for o in meshes:
    for c in o.bound_box:
        w = o.matrix_world @ __import__('mathutils').Vector(c)
        for i in range(3):
            mins[i] = min(mins[i], w[i]); maxs[i] = max(maxs[i], w[i])
cx, cy, cz = [(a + b) / 2 for a, b in zip(mins, maxs)]
size = max(maxs[i] - mins[i] for i in range(3))
bpy.ops.object.camera_add(location=(cx, cy - size * 1.6, cz + size * 0.3))
cam = bpy.context.active_object
cam.data.lens = 40
# point camera at centre
import mathutils
direction = mathutils.Vector((cx, cy, cz)) - cam.location
cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
bpy.context.scene.camera = cam
scene = bpy.context.scene
scene.render.engine = 'BLENDER_WORKBENCH'
scene.render.resolution_x = 480; scene.render.resolution_y = 480
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = os.path.join(outdir, "frame_")
# action range — pick the RETARGETED action explicitly when the GLB also
# carries a source clip (Lae'zel Scene, Adri AUTHORED_idle_60); otherwise the
# demo could render the wrong clip.
if arm:
    if not arm.animation_data:
        arm.animation_data_create()
    ret = [a for a in bpy.data.actions if a.name.startswith("RETARGETED")]
    if ret:
        arm.animation_data.action = ret[0]
if arm and arm.animation_data and arm.animation_data.action:
    act = arm.animation_data.action
    f0, f1 = int(act.frame_range[0]), int(act.frame_range[1])
else:
    f0, f1 = scene.frame_start, scene.frame_end
n = 12
frames = sorted(set(int(f0 + (f1 - f0) * i / (n - 1)) for i in range(n)))
print("DEMO_FRAMES", frames, "range", f0, f1)
for i, fr in enumerate(frames):
    scene.frame_set(fr)
    scene.render.filepath = os.path.join(outdir, f"frame_{i:04d}.png")
    bpy.ops.render.render(write_still=True)
print("DEMO_DONE", outdir)
