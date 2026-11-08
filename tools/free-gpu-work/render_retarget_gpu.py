#!/usr/bin/env python3
"""Bright textured render of a baked retarget GLB, GPU variant.

For Adri's 361-375 retarget demos (see retarget-361-375/STATUS.md).
The old demo pipeline (video-mocap/render_demo.py) used BLENDER_WORKBENCH:
clay look on a dark-grey (58,58,58) background, no textures. This script
renders the SAME baked RETARGETED action with Cycles + the GLB's own
textures, bright white world + sun, full body in frame.

View: --view front puts the camera on the model's front (-Y side, the
side the old clay demos showed); --view back puts it on the +Y side
(the model's back). The retarget is a 2D-plane proxy, so the model
faces the render camera by construction; the view flag picks which
side of the body the camera sees.

GPU honesty (same rule as render_lowmem_gpu_v2.py): the log's
device_used MUST read GPU:CUDA/OPTIX/etc. If it reads CPU, the run is
NOT a GPU render — report that, do not claim the speedup.
Surgery defaults to none: Job 1 (Adri 143, Colab) proved surgery none
renders 153/153 frames at GPU:CUDA, 24.2 s/frame, while full surgery
died exit 137 nine times. Do not re-enable surgery without a bisect.

Usage (Kaggle/Colab, Blender 5.2.0):
  blender -b --python render_retarget_gpu.py -- \
    --glb job.glb --outdir frames --view back --sample 12 \
    --res 480 --samples 24 --denoise --log render_log.json
  --frames "1,5,9" renders those exact action frames instead of sampling.
  --frames 1 renders a single frame (smoke test).

Writes GPU_RENDER_LOG JSON with device_used, view, action, frames.
"""
import argparse, json, os, resource, sys, time
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
ap = argparse.ArgumentParser()
ap.add_argument("--glb", required=True)
ap.add_argument("--outdir", required=True)
ap.add_argument("--view", default="front", choices=["front", "back"])
ap.add_argument("--sample", type=int, default=12)
ap.add_argument("--frames", default="")
ap.add_argument("--res", type=int, default=480)
ap.add_argument("--samples", type=int, default=24)
ap.add_argument("--denoise", action="store_true")
ap.add_argument("--device", default="GPU", choices=["GPU", "CPU"])
ap.add_argument("--log", default="render_log.json")
args = ap.parse_args(argv)


def mem(stage):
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


print("GLB", args.glb, "VIEW", args.view, flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=args.glb)
print("SCENE objects=%d images=%d actions=%d"
      % (len(bpy.data.objects), len(bpy.data.images), len(bpy.data.actions)), flush=True)
mem("imported")

arm = next((o for o in bpy.data.objects if o.type == 'ARMATURE'), None)
action_name = None
if arm:
    if not arm.animation_data:
        arm.animation_data_create()
    ret = [a for a in bpy.data.actions if a.name.startswith("RETARGETED")]
    if not ret:
        print("ERROR: no RETARGETED action in", args.glb, flush=True)
        sys.exit(2)
    if len(ret) > 1:
        # A job GLB must carry exactly one RETARGETED action: picking
        # ret[0] silently could render the wrong clip (e.g. the v301
        # action that ships in Adri_motion.glb). Fail loudly instead.
        print("ERROR: %d RETARGETED actions in %s: %s — job GLB must "
              "contain exactly one" % (len(ret), args.glb,
                                       [a.name for a in ret]), flush=True)
        sys.exit(2)
    arm.animation_data.action = ret[0]
    action_name = ret[0].name
    print("ACTION", action_name, "range",
          tuple(round(x, 1) for x in ret[0].frame_range), flush=True)
else:
    print("ERROR: no armature in", args.glb, flush=True)
    sys.exit(2)

scene = bpy.context.scene
# Bright plain background — Jay's rule: bright, well-lit, plain, NO dark/moody.
world = bpy.data.worlds.new("BrightPlain")
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
bg.inputs["Strength"].default_value = 1.2
scene.world = world
scene.render.film_transparent = False
bpy.ops.object.light_add(type='SUN', location=(2, -2, 5))
bpy.context.active_object.data.energy = 3.0
bpy.ops.object.light_add(type='AREA', location=(-3, -3, 3))
bpy.context.active_object.data.energy = 500.0
bpy.ops.object.light_add(type='AREA', location=(3, 3, 3))
bpy.context.active_object.data.energy = 500.0
print("WORLD white + sun + 2 area lights", flush=True)
mem("after-world")

# Full-body camera, fitted to the mesh bbox at the action midpoint.
act = arm.animation_data.action
f0, f1 = int(act.frame_range[0]), int(act.frame_range[1])
scene.frame_set((f0 + f1) // 2)
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
mins = [1e9, 1e9, 1e9]
maxs = [-1e9, -1e9, -1e9]
for o in meshes:
    for c in o.bound_box:
        w = o.matrix_world @ Vector(c)
        for i in range(3):
            mins[i] = min(mins[i], w[i])
            maxs[i] = max(maxs[i], w[i])
cx, cy, cz = [(a + b) / 2 for a, b in zip(mins, maxs)]
size = max(maxs[i] - mins[i] for i in range(3))
side = -1.0 if args.view == "front" else 1.0
bpy.ops.object.camera_add(location=(cx, cy + side * size * 1.6, cz + size * 0.25))
cam = bpy.context.active_object
cam.data.lens = 40
direction = Vector((cx, cy, cz)) - cam.location
cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
scene.camera = cam
print("CAMERA", args.view, "at", tuple(round(x, 3) for x in cam.location),
      "centre", tuple(round(x, 3) for x in (cx, cy, cz)), "size", round(size, 3), flush=True)
mem("after-camera")

scene.render.engine = 'CYCLES'
scene.cycles.samples = args.samples
scene.cycles.use_denoising = args.denoise
scene.render.resolution_x = args.res
scene.render.resolution_y = args.res
scene.render.image_settings.file_format = 'PNG'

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

if args.frames:
    todo = [int(x) for x in args.frames.split(",")]
else:
    n = args.sample
    todo = sorted(set(int(f0 + (f1 - f0) * i / (n - 1)) for i in range(n)))
print("FRAMES_TODO", len(todo), todo, flush=True)
os.makedirs(args.outdir, exist_ok=True)
t0 = time.time()
rendered = []
for i, f in enumerate(todo):
    tf = time.time()
    scene.frame_set(f)
    scene.render.filepath = os.path.join(args.outdir, f"frame_{i:04d}.png")
    bpy.ops.render.render(write_still=True)
    rendered.append(f)
    print("RENDERED", f, "SECONDS", round(time.time() - tf, 1), flush=True)
    mem("after-frame-%d" % f)
log = {
    "glb": args.glb,
    "action": action_name,
    "view": args.view,
    "engine": "CYCLES",
    "device_requested": args.device,
    "device_used": used,
    "frames_requested": len(todo),
    "frames_rendered": len(rendered),
    "action_frames": rendered,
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
