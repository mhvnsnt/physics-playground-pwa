"""Adri face-keys FULL CYCLE render — all 146 face keys, one segment each.

Opens the WORKING COPY (never the original, never saves) and renders a
face close-up video: each key ramps 0->1, holds, ramps back to 0, in group
order (brows, eyes, cheeks, nose, jaw, mouth/lips, tongue, expressions,
head pose, other). Key names + timings are written to timings.json for the
ffmpeg drawtext label step.

Usage (only when the Blender lock is FREE and no Blender is running):
  blender --background --python render_adri_face_keys.py -- <route> [engine] [frames_per_key] [samples]
  route:  mutedrivers | rigprops   (decided by probe_adri_face.py)
  engine: eevee | cycles           (default eevee)
  frames_per_key: default 12 (4 ramp + 4 hold + 4 down) at 24 fps = 0.5 s/key
  samples: default 32

Layout: 24-frame neutral lead-in, then 146 x frames_per_key, then 12-frame
neutral tail. Total frames = 36 + 146 * frames_per_key (1788 at default).
Output: ~/workspace/adri-face-keys/frames/frame_####.png + timings.json.
"""
import bpy, os, sys, json, math, time
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
ROUTE = argv[0] if len(argv) > 0 else "mutedrivers"
ENGINE = argv[1] if len(argv) > 1 else "eevee"
FPK = int(argv[2]) if len(argv) > 2 else 12
SAMPLES = int(argv[3]) if len(argv) > 3 else 32
assert ROUTE in ("mutedriver", "mutedrivers", "rigprops"), ROUTE
ROUTE = "mutedrivers" if ROUTE == "mutedriver" else ROUTE
assert ENGINE in ("eevee", "cycles"), ENGINE
assert FPK >= 8, FPK

WORK = "/home/hatch/workspace/adri-face-keys/adri_face_keys.blend"
OUTDIR = "/home/hatch/workspace/adri-face-keys"
FRAMEDIR = os.path.join(OUTDIR, "frames")
KEYS_JSON = os.path.join(OUTDIR, "keys.json")
os.makedirs(FRAMEDIR, exist_ok=True)

FACE_MESHES = ["Adri Mesh", "Eyelashes"]  # visible meshes carrying face keys
ALL_KEY_MESHES = ["Adri Mesh", "Pastie", "Eyelashes", "Dress", "Necklace"]
CLOTHES_HIDE = ["Dress", "Bottom", "Pastie"]
LEAD_IN = 24
TAIL = 12
FPS = 24

keys_data = json.load(open(KEYS_JSON))
ORDERED = keys_data["ordered_keys"]
GROUPS = {g["name"]: g["keys"] for g in keys_data["groups"]}
assert len(ORDERED) == 146, len(ORDERED)

bpy.ops.wm.open_mainfile(filepath=WORK)
scene = bpy.context.scene
scene.render.fps = FPS
scene.frame_set(1)

rig = bpy.data.objects.get("Adri Rig")
if rig is None:
    raise RuntimeError("Adri Rig not found")

# --- hide clothes + helpers (verify from evaluated depsgraph later) ---
for name in CLOTHES_HIDE:
    o = bpy.data.objects.get(name)
    if o is not None:
        o.hide_render = True
for o in bpy.data.objects:
    if o.name.startswith(("WGT-", "Gear Icon", "Hair Icon")) or o.name in (
            "BézierCircle", "metarig"):
        o.hide_render = True

# --- face geometry: facing + face center from bones (same method as probe) ---
def bone_world_pos(bone_name):
    pb = rig.pose.bones.get(bone_name)
    return rig.matrix_world @ pb.head if pb is not None else None

eye_l = bone_world_pos("eye.L")
eye_r = bone_world_pos("eye.R")
ear_l = bone_world_pos("ear.L")
ear_r = bone_world_pos("ear.R")
chin = bone_world_pos("chin") or bone_world_pos("belowJaw")
if eye_l is None or eye_r is None:
    raise RuntimeError("eye bones not found — cannot aim the face camera")
eye_mid = (eye_l + eye_r) / 2.0
if ear_l is not None and ear_r is not None:
    forward = eye_mid - (ear_l + ear_r) / 2.0
    forward.z = 0.0
    forward.normalize()
else:
    forward = Vector((0.0, -1.0, 0.0))
face_center = (eye_mid + chin) / 2.0 if chin is not None else eye_mid.copy()
print("FACE CENTER", tuple(face_center), "FACING", tuple(forward))

# --- drive setup ---
def meshes_with_key(key_name):
    out = []
    for m in ALL_KEY_MESHES:
        obj = bpy.data.objects.get(m)
        if (obj is not None and obj.type == "MESH" and obj.data.shape_keys
                and obj.data.shape_keys.key_blocks.get(key_name) is not None):
            out.append(m)
    return out

def find_key_driver(shape_keys, key_name):
    """Drivers live on the shape-keys animation data, NOT on the key block
    (ShapeKey has no .driver attribute in Blender 5.2): the driver FCurve
    has data_path == 'key_blocks["<name>"].value'. Returns it or None."""
    if shape_keys is None:
        return None
    ad = shape_keys.animation_data
    if ad is None:
        return None
    want = 'key_blocks["%s"].value' % key_name
    for fcu in ad.drivers:
        if fcu.data_path == want:
            return fcu
    return None

if ROUTE == "mutedrivers":
    muted_count = 0
    for k in ORDERED:
        for m in meshes_with_key(k):
            obj = bpy.data.objects[m]
            kb = obj.data.shape_keys.key_blocks[k]
            drv = find_key_driver(obj.data.shape_keys, k)
            if drv is not None and not drv.mute:
                drv.mute = True
                muted_count += 1
            kb.value = 0.0
    print("ROUTE mutedrivers: muted", muted_count, "drivers, all keys zeroed")
else:
    missing = [k for k in ORDERED if k not in rig]
    if missing:
        raise RuntimeError("ROUTE rigprops: %d keys have no rig prop, e.g. %r"
                           % (len(missing), missing[:5]))
    for k in ORDERED:
        rig[k] = 0.0
    print("ROUTE rigprops: all 146 rig props zeroed")

bpy.context.view_layer.update()

# --- render setup ---
if ENGINE == "eevee":
    scene.render.engine = "BLENDER_EEVEE"
    try:
        scene.eevee.taa_render_samples = SAMPLES
    except Exception as e:
        print("eevee samples set failed:", e)
else:
    scene.render.engine = "CYCLES"
    scene.cycles.samples = SAMPLES
    scene.cycles.device = "CPU"
    scene.cycles.use_denoising = True
    try:
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception as e:
        print("denoiser set failed:", e)
scene.render.resolution_x = 480
scene.render.resolution_y = 640
scene.render.resolution_percentage = 100
scene.render.use_simplify = True
scene.render.simplify_subdivision_render = 0
scene.render.simplify_subdivision = 0
scene.render.image_settings.file_format = "PNG"
scene.render.film_transparent = False

world = bpy.data.worlds.new("AdriFacePlain")
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
if bg:
    bg.inputs[0].default_value = (0.85, 0.85, 0.87, 1.0)
    bg.inputs[1].default_value = 1.0
scene.world = world

def add_area_light(name, loc, target, energy):
    ld = bpy.data.lights.new(name, type="AREA")
    ld.energy = energy
    ld.shape = "DISK"
    ld.size = 1.0
    lo = bpy.data.objects.new(name, ld)
    scene.collection.objects.link(lo)
    lo.location = loc
    d = target - lo.location
    lo.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return lo

add_area_light("FaceKeyLight",
               face_center + forward * 0.5 + Vector((0.35, 0.0, 0.35)),
               face_center, 900.0)
add_area_light("FaceFillLight",
               face_center + forward * 0.45 + Vector((-0.4, 0.0, 0.1)),
               face_center, 400.0)

cam = scene.camera
if cam is None:
    cam_data = bpy.data.cameras.new("FaceCam")
    cam = bpy.data.objects.new("FaceCam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
cam.data.lens = 50.0
cam.location = face_center + forward * 0.7 + Vector((0.0, 0.0, 0.02))
d = face_center - cam.location
cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
print("CAMERA", tuple(cam.location), "target", tuple(face_center))

# --- verify clothes hidden in the EVALUATED depsgraph before keyframing ---
deps = bpy.context.evaluated_depsgraph_get()
for name in CLOTHES_HIDE:
    o = bpy.data.objects.get(name)
    if o is not None:
        ev_hidden = o.evaluated_get(deps).hide_render
        print("EVALUATED hide", name, ev_hidden)
        if not ev_hidden:
            raise RuntimeError("garment %s is VISIBLE in evaluated depsgraph" % name)

# --- keyframe the cycle ---
RAMP = FPK // 3  # 4 frames at FPK=12
HOLD = FPK - 2 * RAMP

def keyframe_key(key_name, frame, value):
    if ROUTE == "mutedrivers":
        for m in meshes_with_key(key_name):
            obj = bpy.data.objects[m]
            kb = obj.data.shape_keys.key_blocks[key_name]
            kb.value = value
            try:
                kb.keyframe_insert(data_path="value", frame=frame)
            except Exception as e:
                print("KEYFRAME FAILED", m, key_name, frame, e)
    else:
        rig[key_name] = value
        try:
            rig.keyframe_insert(data_path='["%s"]' % key_name, frame=frame)
        except Exception as e:
            print("KEYFRAME FAILED rig", key_name, frame, e)

timings = []
frame = LEAD_IN + 1  # first segment starts after the lead-in (frame 1-based)
for group in keys_data["groups"]:
    for key_name in group["keys"]:
        seg_start = frame
        keyframe_key(key_name, seg_start, 0.0)
        keyframe_key(key_name, seg_start + RAMP, 1.0)
        keyframe_key(key_name, seg_start + RAMP + HOLD, 1.0)
        keyframe_key(key_name, seg_start + FPK, 0.0)
        timings.append({"key": key_name, "group": group["name"],
                        "start_frame": seg_start,
                        "peak_frame": seg_start + RAMP,
                        "end_frame": seg_start + FPK})
        frame += FPK

TOTAL = LEAD_IN + 146 * FPK + TAIL
print("TOTAL FRAMES", TOTAL, "=", TOTAL / FPS, "seconds")
print("segments keyframed:", len(timings))

# --- GATE: evaluate the peak frame of the FIRST key and confirm it moves ---
first = timings[0]
scene.frame_set(first["peak_frame"])
bpy.context.view_layer.update()
deps = bpy.context.evaluated_depsgraph_get()
body = bpy.data.objects["Adri Mesh"]
ev = body.evaluated_get(deps)
kb = ev.data.shape_keys.key_blocks.get(first["key"])
ev_val = kb.value if kb else None
print("GATE first key", first["key"], "peak frame", first["peak_frame"],
      "evaluated value:", ev_val)
if ev_val is None or abs(ev_val - 1.0) > 0.05:
    raise RuntimeError("GATE FAILED — first key evaluates to %r, not 1.0. "
                       "The drive route does not work; do not render." % ev_val)
print("GATE PASSED — first key evaluates to 1.0 at its peak frame")

with open(os.path.join(OUTDIR, "timings.json"), "w") as f:
    json.dump({"route": ROUTE, "engine": ENGINE, "frames_per_key": FPK,
               "samples": SAMPLES, "fps": FPS, "lead_in": LEAD_IN,
               "tail": TAIL, "total_frames": TOTAL,
               "segments": timings}, f, indent=1)
print("TIMINGS written")

# --- render the sequence ---
scene.frame_start = 1
scene.frame_end = TOTAL
scene.render.filepath = os.path.join(FRAMEDIR, "frame_")
t0 = time.time()
bpy.ops.render.render(animation=True)
dt = time.time() - t0
done = sorted(f for f in os.listdir(FRAMEDIR) if f.endswith(".png"))
print("RENDER DONE: %d frames in %.1f s (%.2f s/f), dir %s"
      % (len(done), dt, dt / max(1, len(done)), FRAMEDIR))
with open(os.path.join(OUTDIR, "render_log.json"), "w") as f:
    json.dump({"route": ROUTE, "engine": ENGINE, "frames_per_key": FPK,
               "samples": SAMPLES, "total_frames": TOTAL,
               "frames_rendered": len(done), "seconds": round(dt, 1),
               "sec_per_frame": round(dt / max(1, len(done)), 3)}, f, indent=2)
print("RENDER LOG written — never saved the .blend")
