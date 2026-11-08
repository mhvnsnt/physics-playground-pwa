#!/usr/bin/env python3
"""Low-memory face render, GPU variant v2 — BISECT instrument (inside Blender).

Fix for the Kaggle Adri 143 kill: every run of v1 (render_lowmem_gpu.py)
died exit 137 (SIGKILL) ~60 s after starting, right after the rig driver
warnings, before any frame rendered — while a plain single-frame CUDA
render of the same job.blend with the scene's DEFAULT camera completed
in 23.12 s. Ruled out: OptiX, denoiser, session age. Remaining suspects:
the script's scene surgery and/or the close-up camera "C".

v2 is v1 with the surgery broken into toggleable stages + a memory
print (MEM) after every stage, so a killed run still leaves a trace of
WHERE memory spiked. All v1 arguments are unchanged; the new flags only
ADD bisect switches. Defaults reproduce v1 exactly (full surgery).

Surgery stages (what each does, and why it exists):
  1. mesh/light removal — the big memory saver on the 7.7 GB local VM:
     drops every mesh except the target + eyelashes/eyebrows, and all
     lights (a single sun is added later). On Kaggle (13 GB system RAM)
     this may be unnecessary — and each bpy.data.objects.remove() forces
     a depsgraph rebuild that re-evaluates the rig's drivers.
  2. SUBSURF removal — stops render-time subdivision of kept meshes.
     Cheap; kept for parity.
  3. GPENCIL hide — no-op in this blend (no grease-pencil objects exist).
  4. img.scale() — downscales packed images >1024 px. PRIME SUSPECT:
     scaling forces each packed image into a float pixel buffer
     (a 4096x4096 RGBA float image is ~256 MB); locally the script was
     seen stuck 13+ min in setup doing mesh stripping + image downscale.
  5. white world + sun — bright plain background per Jay's rule. Cheap.

Bisect flags (single-frame tests, cheapest first — see KAGGLE-JOB1-FIX-HANDOFF.md):
  (a) --surgery none                        no surgery at all
  (b) --surgery full --skip-subsurf         surgery minus SUBSURF removal
  (c) --surgery full --skip-mesh-removal    surgery minus mesh/light removal
  (d) --surgery full                        full surgery (v1 parity)
  (e) --surgery full --skip-mesh-removal --skip-img-scale
                                             isolates img.scale()
Camera "C" (head close-up, 0.5 m) is kept in EVERY variant — the face
framing is the whole point of this video. If (a) dies while the plain
default-camera test lives, the camera is the killer: STOP and report,
do not silently switch cameras.

Usage (Kaggle, Blender 5.2.0) — same as v1, plus bisect flags:
  blender -b job.blend --python render_lowmem_gpu_v2.py -- \
    --object "Adri Mesh" --outdir frames --frames 1 --front=-Y \
    --res 384 --samples 24 --denoise --log render_log.json
If --frames omitted, renders every 3rd scene frame (153 frames, 1-457).
Writes the same GPU_RENDER_LOG JSON as v1, plus "surgery" + "camera".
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
print("CAMERA C at", tuple(round(x, 4) for x in cam.location), flush=True)
mem("after-camera")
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
mem("after-probe")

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
    mem("after-frame-%d" % f)
log = {
    "blend": bpy.data.filepath,
    "object": args.object,
    "engine": "CYCLES",
    "device_requested": args.device,
    "device_used": used,
    "surgery": surgery_label(),
    "camera": "C",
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
