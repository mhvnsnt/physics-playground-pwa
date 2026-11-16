#!/usr/bin/env python3
"""Low-memory BACK render, GPU variant v2 — Kimiko v151 fix (inside Blender).

Copy of render_lowmem_gpu_v2.py with the camera changed to the BACK
hips-focus view (the proof view for the v151 fix: buttocks jiggle +
spread + wet anus, from behind). Same surgery toggles; use
--surgery none (proven on Adri 143) so the cloth sims, Surface Deform
and shape keys survive untouched. White world + sun are ensured
regardless of surgery mode (bright plain background per Jay's rule).
Resolution 540x960, all scene frames by default.
Usage (Colab/Kaggle, Blender 5.2.0):
  blender -b v151-kiriko-v2jsc.blend --python render_lowmem_gpu_v2_back.py -- \
    --object "Kiriko Mesh" --outdir frames --frames 1,2,3 --surgery none \
    --resx 540 --resy 960 --samples 32 --denoise --log render_log.json
If --frames omitted, renders every scene frame (1-160).
"""
import argparse, json, os, resource, sys, time
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
ap = argparse.ArgumentParser()
ap.add_argument("--object", required=True)
ap.add_argument("--outdir", required=True)
ap.add_argument("--frames", default="")
ap.add_argument("--front", default="-Y")
ap.add_argument("--res", type=int, default=384)
ap.add_argument("--resx", type=int, default=540)
ap.add_argument("--resy", type=int, default=960)
ap.add_argument("--samples", type=int, default=24)
ap.add_argument("--denoise", action="store_true")
ap.add_argument("--device", default="GPU", choices=["GPU", "CPU"])
ap.add_argument("--log", default="render_log.json")
# --- bisect switches (v2) ---
ap.add_argument("--surgery", default="full", choices=["full", "none"])
ap.add_argument("--skip-mesh-removal", action="store_true")
ap.add_argument("--skip-subsurf", action="store_true")
ap.add_argument("--skip-img-scale", action="store_true")
ap.add_argument("--skip-gpencil", action="store_true")
ap.add_argument("--skip-world", action="store_true")
args = ap.parse_args(argv)


def mem(stage):
    """Print peak + current RSS (MB) so a killed run leaves a trace."""
    try:
        peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0
    except Exception:
        peak = -1
    cur = -1
    try:
        with open("/proc/self/status") as fh:
            for line in fh:
                if line.startswith("VmRSS:"):
                    cur = int(line.split()[1]) / 1024.0
                    break
    except Exception:
        pass
    print(f"MEM {stage} rss_mb={cur:.0f} maxrss_mb={peak:.0f}", flush=True)


def surgery_label():
    if args.surgery == "none":
        return "none"
    parts = ["full"]
    if args.skip_mesh_removal:
        parts.append("no-mesh-removal")
    if args.skip_subsurf:
        parts.append("no-subsurf")
    if args.skip_img_scale:
        parts.append("no-img-scale")
    if args.skip_gpencil:
        parts.append("no-gpencil")
    if args.skip_world:
        parts.append("no-world")
    return "+".join(parts)


print("SURGERY", surgery_label(), flush=True)
print("SCENE objects=%d images=%d" % (len(bpy.data.objects), len(bpy.data.images)), flush=True)
mem("loaded")

scene = bpy.context.scene
target = args.object.lower()

if args.surgery == "full":
    # Stage 1 — mesh / light removal.
    if not args.skip_mesh_removal:
        n_lights = n_meshes = 0
        for name in [o.name for o in bpy.data.objects]:
            ob = bpy.data.objects.get(name)
            if ob is None:
                continue
            if ob.type == "LIGHT":
                bpy.data.objects.remove(ob)
                n_lights += 1
            elif ob.type == "MESH" and not (
                    ob.name == args.object or "eyelash" in ob.name.lower()
                    or "eyebrow" in ob.name.lower()):
                bpy.data.objects.remove(ob)
                n_meshes += 1
        print("STRIP removed lights=%d meshes=%d objects_left=%d"
              % (n_lights, n_meshes, len(bpy.data.objects)), flush=True)
        mem("after-strip")
    else:
        print("STRIP skipped (--skip-mesh-removal)", flush=True)
    # Stage 2 — SUBSURF removal on kept meshes.
    if not args.skip_subsurf:
        n_sub = 0
        for ob in list(bpy.data.objects):
            if ob.type == "MESH":
                for m in list(ob.modifiers):
                    if m.type == "SUBSURF":
                        ob.modifiers.remove(m)
                        n_sub += 1
        print("SUBSURF removed=%d" % n_sub, flush=True)
        mem("after-subsurf")
    else:
        print("SUBSURF skipped (--skip-subsurf)", flush=True)
    # Stage 3 — hide grease-pencil objects.
    if not args.skip_gpencil:
        n_gp = 0
        for o in list(bpy.data.objects):
            if o.type == "GPENCIL":
                o.hide_render = True
                o.hide_viewport = True
                n_gp += 1
                print("HID GPENCIL", o.name, flush=True)
        print("GPENCIL hidden=%d" % n_gp, flush=True)
        mem("after-gpencil")
    else:
        print("GPENCIL skipped (--skip-gpencil)", flush=True)
    # Stage 4 — downscale packed images >1024 px (PRIME SUSPECT: each
    # scale() forces the image into a float pixel buffer).
    if not args.skip_img_scale:
        big = [im for im in bpy.data.images
               if (im.size[0] > 1024 or im.size[1] > 1024)]
        print("IMAGES total=%d over1024=%d" % (len(bpy.data.images), len(big)), flush=True)
        for img in big:
            print("IMG %s %dx%d -> scale" % (img.name, img.size[0], img.size[1]), flush=True)
            try:
                img.scale(min(1024, img.size[0]), min(1024, img.size[1]))
            except Exception as exc:
                print("IMG %s scale failed: %s" % (img.name, exc), flush=True)
        print("IMG scaled=%d" % len(big), flush=True)
        mem("after-img-scale")
    else:
        print("IMG-SCALE skipped (--skip-img-scale)", flush=True)
    # Stage 5 — white world + single sun.
    if not args.skip_world:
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
        print("WORLD white + sun added", flush=True)
        mem("after-world")
    else:
        print("WORLD skipped (--skip-world)", flush=True)
else:
    print("SURGERY none — scene untouched, camera + render only", flush=True)
# Bright plain background is Jay's rule and must not depend on surgery:
# ensure a white world + a sun exist (create if the blend has none).
if not args.skip_world:
    world = bpy.data.worlds.get("World") or bpy.data.worlds.new("World")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (1, 1, 1, 1)
    bg.inputs[1].default_value = 1.2
    if not any(o.type == "LIGHT" for o in bpy.data.objects):
        sun = bpy.data.lights.new("S", "SUN")
        sun.energy = 3.0
        so = bpy.data.objects.new("S", sun)
        scene.collection.objects.link(so)
        so.rotation_euler = (0.6, 0.2, 0.5)
    print("WORLD white + sun ensured (surgery-none path)", flush=True)

# BACK hips-focus camera (same math as render_clip_back.py --focus hips):
# model faces -Y, so the back camera sits on the +Y side, centred on the
# buttocks/hips (z ~ 0.98), framing ~1.25 m tall (knees to waist) so the
# side-to-side sway stays in frame. 50 mm lens.
import math as _math
ob = bpy.data.objects[args.object]
mw = ob.matrix_world
vs = [mw @ Vector(c) for c in ob.bound_box]
cx = sum(v.x for v in vs) / len(vs)
cy = sum(v.y for v in vs) / len(vs)
cz = 0.98
vfov = 2 * _math.atan(18.0 / 50.0)
dist = (1.25 * 1.18) / (2 * _math.tan(vfov / 2))
cam_data = bpy.data.cameras.new("Top15CamBack")
cam_data.lens = 50.0
cam = bpy.data.objects.new("Top15CamBack", cam_data)
scene.collection.objects.link(cam)
cam.location = (cx, cy + dist, cz)
cam.rotation_euler = (Vector((cx, cy, cz)) - cam.location).to_track_quat("-Z", "Y").to_euler()
scene.camera = cam
print("CAMERA Top15CamBack (hips) at", tuple(round(x, 4) for x in cam.location), flush=True)
mem("after-camera")
scene.render.engine = "CYCLES"
scene.cycles.samples = args.samples
scene.cycles.use_denoising = args.denoise
scene.render.resolution_x = args.resx
scene.render.resolution_y = args.resy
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
mem("after-probe")

os.makedirs(args.outdir, exist_ok=True)
todo = ([int(x) for x in args.frames.split(",")] if args.frames
        else list(range(scene.frame_start, scene.frame_end + 1)))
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
    mem("after-frame-%d" % f)
log = {
    "blend": bpy.data.filepath,
    "object": args.object,
    "engine": "CYCLES",
    "device_requested": args.device,
    "device_used": used,
    "surgery": surgery_label(),
    "camera": "Top15CamBack (hips, back)",
    "frames_requested": len(todo),
    "frames_rendered": len(rendered),
    "resolution": [args.resx, args.resy],
    "samples": args.samples,
    "denoise": bool(args.denoise),
    "total_seconds": round(time.time() - t0, 1),
    "seconds_per_frame": round((time.time() - t0) / max(1, len(rendered)), 2),
    "outdir": args.outdir,
}
with open(args.log, "w", encoding="utf-8") as fh:
    json.dump(log, fh, indent=2)
print("GPU_RENDER_LOG:", json.dumps(log), flush=True)
