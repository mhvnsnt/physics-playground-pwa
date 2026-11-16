#!/usr/bin/env python3
"""Qhala back-view render, GPU variant — RUNS INSIDE BLENDER ONLY.
GPU twin of ~/workspace/qhala-life-mocap/render_seq_qhala_back.py:
same bright plain scene (white world, sun + key/fill, Cycles limits,
subsurf cap 1), same bbox full-body camera from the BACK (+Y side),
same 480x640 PNG output, resume by frame existence — except Cycles
runs on the GPU when one is found (CUDA/OPTIX/HIP/METAL/ONEAPI probe)
and writes an honest JSON log. If no GPU is found it logs
"device_used": "CPU" and still renders — never claim a GPU render then.

Usage (Kaggle / Colab, Blender 5.2.0):
  blender -b --python render_seq_qhala_back_gpu.py -- \
      v153_qhala.blend frames_back 1561 1800 --log render_log.json
Blender frames 1561-1800 = source frames 1560-1799 (8.0 s window).
"""
import bpy, json, math, os, sys, time
import mathutils

raw = sys.argv[sys.argv.index("--") + 1:]
blend, outdir, start, end = raw[0], raw[1], int(raw[2]), int(raw[3])
log_path = "render_log.json"
if "--log" in raw:
    log_path = raw[raw.index("--log") + 1]
bpy.ops.wm.open_mainfile(filepath=blend)
sc = bpy.context.scene

# --- bright plain scene (face_test.py setup_bright_scene) ---
world = bpy.data.worlds.new("QhalaBrightBack")
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
bg.inputs["Color"].default_value = (1, 1, 1, 1)
bg.inputs["Strength"].default_value = 1.0
sc.world = world
sc.render.film_transparent = False
sc.render.engine = 'CYCLES'
sc.cycles.samples = 32
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4
sc.cycles.diffuse_bounces = 2
sc.cycles.glossy_bounces = 2
sc.cycles.transmission_bounces = 0
sc.cycles.volume_bounces = 0
try:
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
except Exception:
    pass
try:
    sc.render.use_persistent_data = True
except Exception:
    pass
if "QhalaSunBack" not in bpy.data.objects:
    sun = bpy.data.objects.new("QhalaSunBack", bpy.data.lights.new("QhalaSunBack", "SUN"))
    sun.data.energy = 3.0
    sun.rotation_euler = (math.radians(30), 0, math.radians(20))
    sc.collection.objects.link(sun)
    for name, loc, energy in (("QhalaKeyBack", (2.0, -3.0, 2.5), 400),
                              ("QhalaFillBack", (-2.0, -2.5, 1.5), 250)):
        li = bpy.data.lights.new(name, "AREA")
        li.energy = energy
        li.shape = "DISK"
        li.size = 1.5
        ob = bpy.data.objects.new(name, li)
        ob.location = loc
        ob.rotation_euler = (math.radians(60), 0, 0)
        sc.collection.objects.link(ob)
# cap subsurf render levels to 1 (base meshes are dense)
for o in bpy.data.objects:
    if o.type == "MESH":
        for m in o.modifiers:
            if m.type == "SUBSURF" and m.render_levels > 1:
                m.render_levels = 1
sc.render.resolution_x = 480
sc.render.resolution_y = 640
sc.render.image_settings.file_format = 'PNG'

# --- GPU probe: first backend with a real device wins; never lie ---
used = "CPU"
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
            sc.cycles.device = "GPU"
            used = "GPU:" + backend
            print("GPU_DEVICE", backend, [d.name for d in gpus], flush=True)
            break
except Exception as exc:
    print("GPU probe failed, falling back to CPU:", exc, flush=True)
if used == "CPU":
    sc.cycles.device = "CPU"
    print("GPU_DEVICE none — rendering on CPU", flush=True)

# --- camera: frame the full body (bbox of visible meshes) ---
deps = bpy.context.evaluated_depsgraph_get()
mins = [1e9] * 3
maxs = [-1e9] * 3
sample_frames = sorted(set([1, max(1, sc.frame_end // 4),
                            max(1, sc.frame_end // 2),
                            max(1, 3 * sc.frame_end // 4), sc.frame_end]))
for sfr in sample_frames:
    sc.frame_set(sfr)
    deps = bpy.context.evaluated_depsgraph_get()
    for o in bpy.data.objects:
        if o.type == "MESH" and not o.hide_render:
            ev = o.evaluated_get(deps)
            for c in ev.bound_box:
                wv = o.matrix_world @ mathutils.Vector(c)
                for i in range(3):
                    mins[i] = min(mins[i], wv[i])
                    maxs[i] = max(maxs[i], wv[i])
print("BBOX_SAMPLES", sample_frames, "mins", [round(v, 3) for v in mins],
      "maxs", [round(v, 3) for v in maxs], flush=True)
cx = (mins[0] + maxs[0]) / 2
cz = (mins[2] + maxs[2]) / 2
height = maxs[2] - mins[2]
cam_data = bpy.data.cameras.new("QhalaCamBack")
cam_data.lens = 50
cam = bpy.data.objects.new("QhalaCamBack", cam_data)
sc.collection.objects.link(cam)
sc.camera = cam
vfov = 2 * math.atan(18.0 / 50.0)
dist = (height * 1.25) / (2 * math.tan(vfov / 2))
cam.location = (cx, dist, cz)
direction = mathutils.Vector((cx, 0.0, cz)) - cam.location
cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
print("CAM", list(cam.location), "dist", round(dist, 3),
      "bbox_z", round(mins[2], 3), round(maxs[2], 3), flush=True)

os.makedirs(outdir, exist_ok=True)
t0 = time.time()
rendered = 0
for fr in range(start, end + 1):
    out = os.path.join(outdir, f"frame_{fr:04d}.png")
    if os.path.exists(out):
        print("SKIP", fr, flush=True)
        continue
    sc.frame_set(fr)
    sc.render.filepath = out
    tf = time.time()
    bpy.ops.render.render(write_still=True)
    rendered += 1
    print("FRAME", fr, "SECONDS", round(time.time() - tf, 1), flush=True)
log = {
    "blend": bpy.data.filepath,
    "view": "back",
    "engine": "CYCLES",
    "device_used": used,
    "frames_requested": f"{start}-{end}",
    "frames_rendered": rendered,
    "resolution": [480, 640],
    "samples": 32,
    "denoise": True,
    "total_seconds": round(time.time() - t0, 1),
    "seconds_per_frame": round((time.time() - t0) / max(1, rendered), 2),
    "outdir": outdir,
}
with open(log_path, "w", encoding="utf-8") as fh:
    json.dump(log, fh, indent=2)
print("GPU_RENDER_LOG:", json.dumps(log), flush=True)
print("SEQ_DONE", outdir, flush=True)
