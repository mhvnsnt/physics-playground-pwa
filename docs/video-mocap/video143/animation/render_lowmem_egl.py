#!/usr/bin/env python3
"""Low-memory face render (inside Blender) — for OOM-prone working copies.
Strips to the target mesh + eyelashes/eyebrows if present, removes SUBSURF,
downscales packed images to <=1024, single sun + white world, Cycles CPU.
Usage:
  blender -b -t 2 <applied.blend> --python render_lowmem.py -- \
    --object "Kiriko Mesh" --outdir frames --frames 1,368,443 --front=-Y \
    --res 384 --samples 24 --denoise
If --frames omitted, renders every 3rd scene frame.
Head location from the first armature's 'head' bone (any case).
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
ap.add_argument("--res", type=int, default=384)
ap.add_argument("--samples", type=int, default=24)
ap.add_argument("--denoise", action="store_true")
args = ap.parse_args(argv)

scene = bpy.context.scene
target = args.object.lower()
for name in [o.name for o in bpy.data.objects]:
    ob = bpy.data.objects.get(name)
    if ob is None:
        continue
    if ob.type == "LIGHT":
        bpy.data.objects.remove(ob)
    elif ob.type == "MESH" and not (
            ob.name == args.object or "eyelash" in ob.name.lower()
            or "eyebrow" in ob.name.lower()):
        bpy.data.objects.remove(ob)
    elif ob.type == "MESH":
        for m in list(ob.modifiers):
            if m.type == "SUBSURF":
                ob.modifiers.remove(m)
# EGL fix: hide grease-pencil objects in memory only (they force a GPU context
# and trigger the libEGL abort on this GPU-less VM). Original blend untouched.
for o in list(bpy.data.objects):
    if o.type == "GPENCIL":
        o.hide_render = True
        o.hide_viewport = True
        print("HID GPENCIL", o.name, flush=True)
for img in bpy.data.images:
    try:
        if img.size[0] > 1024 or img.size[1] > 1024:
            img.scale(min(1024, img.size[0]), min(1024, img.size[1]))
    except Exception:
        pass
world = bpy.data.worlds["World"]
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs[0].default_value = (1, 1, 1, 1)
bg.inputs[1].default_value = 1.2
sun = bpy.data.lights.new("S", "SUN")
sun.energy = 3.0
so = bpy.data.objects.new("S", sun)
scene.collection.objects.link(so)
so.rotation_euler = (0.6, 0.2, 0.5)
ob = bpy.data.objects[args.object]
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
    mw = ob.matrix_world
    vs = [mw @ Vector(c) for c in ob.bound_box]
    head_pos = Vector((sum(v.x for v in vs) / len(vs),
                       sum(v.y for v in vs) / len(vs),
                       max(v.z for v in vs) - 0.08))
print("HEAD_POS", tuple(round(x, 4) for x in head_pos), flush=True)
front = {"-Y": Vector((0, -1, 0)), "+Y": Vector((0, 1, 0)),
         "-X": Vector((-1, 0, 0)), "+X": Vector((1, 0, 0))}[args.front]
cam_data = bpy.data.cameras.new("C")
cam = bpy.data.objects.new("C", cam_data)
scene.collection.objects.link(cam)
cam.location = head_pos + front * 0.5 + Vector((0, 0, 0.03))
cam.rotation_euler = (head_pos - cam.location).to_track_quat("-Z", "Y").to_euler()
scene.camera = cam
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = args.samples
scene.cycles.use_denoising = args.denoise
scene.render.resolution_x = args.res
scene.render.resolution_y = args.res
scene.render.image_settings.file_format = "PNG"
os.makedirs(args.outdir, exist_ok=True)
todo = ([int(x) for x in args.frames.split(",")] if args.frames
        else list(range(scene.frame_start, scene.frame_end + 1, 3)))
for f in todo:
    scene.frame_set(f)
    scene.render.filepath = os.path.join(args.outdir, f"f{f:04d}.png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED", f, flush=True)
