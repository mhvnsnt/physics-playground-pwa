#!/usr/bin/env python3
"""Render face close-up frames from an applied blend (inside Blender).
Usage:
  blender -b <applied.blend> --python render_face.py -- \
    --object "Adri Mesh" --outdir frames --frames 1,368,443 --front -Y
If --frames omitted, renders every 3rd frame of the scene range.
Bright: white world + sun. Plain background. Cycles CPU, 480x480, 24 samples,
denoising on. Head location from the first armature's 'head' bone (any case);
falls back to the target mesh's top-front bound-box centre.
"""
import argparse, os, sys
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
ap = argparse.ArgumentParser()
ap.add_argument("--object", required=True)
ap.add_argument("--outdir", required=True)
ap.add_argument("--frames", default="")
ap.add_argument("--front", default="-Y")
args = ap.parse_args(argv)

ob = bpy.data.objects[args.object]
# head location
head_pos = None
for a in bpy.data.objects:
    if a.type != "ARMATURE":
        continue
    for b in a.pose.bones:
        if b.name.lower() == "head":
            head_pos = a.matrix_world @ b.head
            break
    if head_pos:
        break
if head_pos is None:
    # top of target mesh bounds, front-biased
    mw = ob.matrix_world
    vs = [mw @ Vector(c) for c in ob.bound_box]
    top = max(v.z for v in vs)
    head_pos = Vector((sum(v.x for v in vs) / len(vs), sum(v.y for v in vs) / len(vs), top - 0.08))
print("HEAD_POS", tuple(round(x, 4) for x in head_pos))

front = {"-Y": Vector((0, -1, 0)), "+Y": Vector((0, 1, 0)),
         "-X": Vector((-1, 0, 0)), "+X": Vector((1, 0, 0))}[args.front]
cam_loc = head_pos + front * 0.5 + Vector((0, 0, 0.03))
cam_data = bpy.data.cameras.new("FaceCam")
cam = bpy.data.objects.new("FaceCam", cam_data)
bpy.context.scene.collection.objects.link(cam)
cam.location = cam_loc
direction = head_pos - cam_loc
cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
bpy.context.scene.camera = cam

# bright plain background + sun
world = bpy.data.worlds["World"]
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs[0].default_value = (1, 1, 1, 1)
bg.inputs[1].default_value = 1.2
sun = bpy.data.lights.new("FaceSun", "SUN")
sun.energy = 3.0
sun_obj = bpy.data.objects.new("FaceSun", sun)
bpy.context.scene.collection.objects.link(sun_obj)
sun_obj.rotation_euler = (0.6, 0.2, 0.5)

scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 24
scene.cycles.use_denoising = True
scene.render.resolution_x = 480
scene.render.resolution_y = 480
scene.render.image_settings.file_format = "PNG"
os.makedirs(args.outdir, exist_ok=True)
if args.frames:
    todo = [int(x) for x in args.frames.split(",")]
else:
    todo = list(range(scene.frame_start, scene.frame_end + 1, 3))
for f in todo:
    scene.frame_set(f)
    scene.render.filepath = os.path.join(args.outdir, f"f{f:04d}.png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED", f)
