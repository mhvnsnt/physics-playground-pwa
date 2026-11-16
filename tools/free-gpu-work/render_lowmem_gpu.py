#!/usr/bin/env python3
"""Low-memory face render, GPU variant (inside Blender) — for the free-GPU route.

Same proven pipeline as render_lowmem_egl.py (strip to target mesh +
eyelashes/eyebrows, remove SUBSURF, downscale packed images to <=1024,
single sun + white world, head close-up camera), except Cycles runs on
the GPU when one is found (CUDA/OPTIX/HIP/METAL/ONEAPI probe, first
backend with a real device wins) and writes an honest JSON log stating
which device actually rendered. If no GPU is found it logs
"device_used": "CPU" and still renders — the caller must NOT claim a
GPU render in that case.

Usage (Kaggle / Colab, Blender 5.2.0):
  blender -b job.blend --python render_lowmem_gpu.py -- \
    --object "Adri Mesh" --outdir frames --frames 1,368,442 --front=-Y \
    --res 384 --samples 24 --denoise --log render_log.json
If --frames omitted, renders every 3rd scene frame.
Head location from the first armature's 'head' bone (any case).
"""
import argparse, json, os, sys, time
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
ap.add_argument("--device", default="GPU", choices=["GPU", "CPU"])
ap.add_argument("--log", default="render_log.json")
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
# Hide grease-pencil objects (they force a GPU context on GPU-less VMs;
# harmless on a real GPU, kept for parity with the local script).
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
scene.cycles.samples = args.samples
scene.cycles.use_denoising = args.denoise
scene.render.resolution_x = args.res
scene.render.resolution_y = args.res
scene.render.image_settings.file_format = "PNG"

# --- GPU probe: first backend with a real device wins; never lie ---
used = "CPU"
if args.device == "GPU":
    try:
        cprefs = bpy.context.preferences.addons["cycles"].preferences
        for backend in ("CUDA", "OPTIX", "HIP", "METAL", "ONEAPI"):
            try:
                cprefs.compute_device_type = backend
            except Exception:
                continue
            try:
                cprefs.get_devices()
            except Exception:
                continue
            gpus = [d for d in cprefs.devices if d.type != "CPU"]
            if gpus:
                for d in gpus:
                    d.use = True
                scene.cycles.device = "GPU"
                used = "GPU:" + backend
                print("GPU_DEVICE", backend, [d.name for d in gpus], flush=True)
                break
    except Exception as exc:
        print("GPU probe failed, falling back to CPU:", exc, flush=True)
if used == "CPU":
    scene.cycles.device = "CPU"
    print("GPU_DEVICE none — rendering on CPU", flush=True)

os.makedirs(args.outdir, exist_ok=True)
todo = ([int(x) for x in args.frames.split(",")] if args.frames
        else list(range(scene.frame_start, scene.frame_end + 1, 3)))
print("FRAMES_TODO", len(todo), todo[:5], "...", todo[-3:] if len(todo) > 5 else "", flush=True)
t0 = time.time()
rendered = []
for f in todo:
    tf = time.time()
    scene.frame_set(f)
    scene.render.filepath = os.path.join(args.outdir, f"f{f:04d}.png")
    bpy.ops.render.render(write_still=True)
    rendered.append(f)
    print("RENDERED", f, "SECONDS", round(time.time() - tf, 1), flush=True)
log = {
    "blend": bpy.data.filepath,
    "object": args.object,
    "engine": "CYCLES",
    "device_requested": args.device,
    "device_used": used,
    "frames_requested": len(todo),
    "frames_rendered": len(rendered),
    "resolution": [args.res, args.res],
    "samples": args.samples,
    "denoise": bool(args.denoise),
    "total_seconds": round(time.time() - t0, 1),
    "seconds_per_frame": round((time.time() - t0) / max(1, len(rendered)), 2),
    "outdir": args.outdir,
}
with open(args.log, "w", encoding="utf-8") as fh:
    json.dump(log, fh, indent=2)
print("GPU_RENDER_LOG:", json.dumps(log), flush=True)
