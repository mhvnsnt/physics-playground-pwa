#!/usr/bin/env python3
"""Qhala lane render — RUNS INSIDE BLENDER ONLY, when the slot is free.
Opens a keyed out_blend, sets the bright plain scene (face_test.py pattern:
white world, sun + key/fill, Cycles limits for CPU speed, subsurf cap 1),
frames the full body with a bbox camera, renders 480x640 PNG, resume by
frame existence.
Usage:
  blender -b -t 2 -noaudio --python render_seq_qhala.py -- \
      <keyed_blend> <frames_dir> <start> <end>
"""
import bpy, math, os, sys, time
import mathutils

blend, outdir, start, end = sys.argv[-4], sys.argv[-3], int(sys.argv[-2]), int(sys.argv[-1])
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
sc.cycles.device = 'CPU'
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
# cap subsurf render levels to 1 (CPU speed; base meshes are dense)
for o in bpy.data.objects:
    if o.type == "MESH":
        for m in o.modifiers:
            if m.type == "SUBSURF" and m.render_levels > 1:
                m.render_levels = 1
sc.render.resolution_x = 480
sc.render.resolution_y = 640
sc.render.image_settings.file_format = 'PNG'

# --- camera: frame the full body (bbox of visible meshes) ---
# Union over sampled frames (1, quarters, end): the file opens on the last
# keyed frame, which may be a bend/crouch — a single-frame bbox could put
# the camera too close and crop raised arms on other frames.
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
# Aim plane: the BODY's frontal plane (y ~ 0, pelvis rest y -0.0085), NOT
# the bbox centre cy. The bbox Y depth is dominated by the tail swinging
# behind (max y 1.62 in 153), which pulled the look-at point +Y and put
# the model ~0.55 m closer to the camera than the design distance — feet
# cropped at the bottom in every test still. The camera distance is
# measured to the body plane, so the full height fits.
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
for fr in range(start, end + 1):
    out = os.path.join(outdir, f"frame_{fr:04d}.png")
    if os.path.exists(out):
        print("SKIP", fr, flush=True)
        continue
    sc.frame_set(fr)
    sc.render.filepath = out
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print("FRAME", fr, "SECONDS", round(time.time() - t, 1), flush=True)
print("SEQ_DONE", outdir, flush=True)
