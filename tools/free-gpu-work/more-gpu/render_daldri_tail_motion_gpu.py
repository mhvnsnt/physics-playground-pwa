"""Daldri twin-tail motion clip — GPU-ADAPTED COPY of render_daldri_tail_motion.py.
Changes vs the local script (only these three):
  1. Paths come from env vars TAIL_WORKDIR / TAIL_BLEND (default: current dir),
     so it runs on a GPU Studio instead of the VM's /home/hatch paths.
  2. Cycles renders on the GPU (device = "GPU" + CUDA devices enabled) —
     the local script hard-codes cycles.device = "CPU".
  3. Eevee path unchanged (Eevee is GPU by nature).
Everything else — toggles, motion authoring, checks, camera — is identical.

Loopable ~4 s video (96 frames @ 24 fps), back 3/4 view, clothes off.

Loads the COPY ~/workspace/daldri-work/daldri_tail_motion.blend (never the
original, never daldri_work.blend) — the authored keys are SAVED into the
copy, so the motion blend is itself a deliverable.

Usage (one Blender invocation):
  blender --background --python render_daldri_tail_motion.py -- <mode> [engine] [samples]
  mode:   probe  (renders stills at frames 1/25/49/73 to check sway direction)
          full   (renders frames 1..96 to PNG sequence, then caller encodes mp4)
  engine: eevee | cycles   (default eevee — fast; cycles fallback if eevee fails headless)
  samples: default 64 (cycles) / 64 (eevee samples)

Motion design (authored, NOT a retarget — the original has 0 actions):
  - Tail Master: gentle whole-tail sway +-5 deg, slight curl +-2 deg.
  - Tail.L / Tail.R chains: sway amplitude grows down the chain (8/10/12/10 deg),
    each segment lags the one above it by 8 frames (follow-through: tip lags base).
  - L and R are half a cycle out of phase (opposite sway, natural counter-motion).
  - Curl trails the sway by a quarter cycle, small (4-6 deg) — a soft whip, not a snap.
  - Loop: keys at frames 1..97, frame 97 == frame 1 values; frames 1..96 rendered.
  - Body: calm relaxed idle. Tiny breathing on the chest (+-0.5 deg), arms as saved
    (relaxed at her sides — the artist's rest pose, NOT a T-pose).

Outfit: same patched toggle method as render_daldri_back.py (rig toggles
keyframed at frame 1, verified from the evaluated depsgraph). Clothes OFF,
textured, hair on, feet on the floor, bright plain background.
"""
import bpy, sys, os, json, math
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
mode = argv[0] if len(argv) > 0 else "probe"
engine = argv[1] if len(argv) > 1 else "eevee"
samples = int(argv[2]) if len(argv) > 2 else 64
assert mode in ("probe", "full"), mode
assert engine in ("eevee", "cycles"), engine

WORKDIR = os.environ.get("TAIL_WORKDIR", os.getcwd())
COPY = os.environ.get("TAIL_BLEND", os.path.join(WORKDIR, "daldri_tail_motion.blend"))
OUTDIR = os.path.join(WORKDIR, "tail-motion")
FRAMES = os.path.join(OUTDIR, "frames")
os.makedirs(FRAMES, exist_ok=True)

CLOTHES = [
    "1.strapend.solid.002", "Apron", "Belt", "Belt handles", "Boots", "Bra",
    "Lazo left apron", "Leather gloves", "Panties.001",
    "Seamstress Neck", "Seamstress shirt", "Seamstress shoes",
    "Seamstress Skirt", "Seamstress Skirt.001", "Seamstress Skirt.002",
    "Seamstress soles", "Seamstress Stockings",
    "Shirt", "Shoes", "Skirt", "Stockings", "Straps", "Suela", "Top leather",
]
SEAMSTRESS_PIECES = [
    "Seamstress Neck", "Seamstress shirt", "Seamstress shoes",
    "Seamstress Skirt", "Seamstress Skirt.001", "Seamstress Skirt.002",
    "Seamstress soles", "Seamstress Stockings",
]
TOGGLES = {
    "Bone.005": {"1. Bra": (0, 0), "2. Shirt": (0, 2), "3. Panties": (0, 0),
                 "5. Skirt": (0, 2), "6. Socks": (0, 2), "7. Shoes": (0, 2)},
    "Bone.003": {"1. Top": (False, False), "2. Gloves": (False, False),
                 "3. Harness": (False, False), "4. Boots": (False, False)},
}
HELPER_PREFIXES = ("WGT-", "Gear Icon", "Hair Icon", "Harness Icon", "Nips Icon")
HELPER_NAMES = {"BézierCircle", "mouth shapekeys", "pussy curve",
                "NurbsPath.005", "NurbsPath.006", "metarig"}

log = {"mode": mode, "engine": engine, "samples": samples, "blend": COPY}

bpy.ops.wm.open_mainfile(filepath=COPY)
scene = bpy.context.scene
scene.frame_set(1)
rig = bpy.data.objects["Daldri Rig"]
print("RIG", rig.name, "pose bones", len(rig.pose.bones))

# --- outfit toggles: THE clothes control (set + keyframe at frame 1) ---
def set_outfit_toggles():
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    applied = {}
    for bone_name, props in TOGGLES.items():
        pb = rig.pose.bones[bone_name]
        for prop, (off_v, on_v) in props.items():
            pb[prop] = off_v
            try:
                pb.keyframe_insert(data_path='["%s"]' % prop, frame=1)
            except Exception as e:
                print("KEYFRAME FAILED", bone_name, prop, e)
            applied["%s:%s" % (bone_name, prop)] = off_v
            print("TOGGLE", bone_name, prop, "=", off_v)
    bpy.context.view_layer.update()
    return applied

log["toggles_applied"] = set_outfit_toggles()

# --- body bbox (evaluated, after toggles) ---
body = bpy.data.objects["Daldri Body"]
deps = bpy.context.evaluated_depsgraph_get()
bev = body.evaluated_get(deps)
bb = [bev.matrix_world @ Vector(c) for c in bev.bound_box]
mn = [min(p[i] for p in bb) for i in range(3)]
mx = [max(p[i] for p in bb) for i in range(3)]
log["body_bbox_min"] = mn
log["body_bbox_max"] = mx
log["body_height"] = mx[2] - mn[2]
print("BODY BBOX", mn, mx, "height", log["body_height"])

# --- zero clothing-related shape keys for clothes-off ---
if body.data.shape_keys:
    for kb in body.data.shape_keys.key_blocks:
        if kb.name != "Basis" and any(
                w in kb.name.lower() for w in ("stocking", "bra", "harness", "pushup")):
            kb.value = 0.0
            print("SHAPEKEY zeroed (clothes-off):", kb.name)

# --- hide helpers always ---
for o in bpy.data.objects:
    if o.name.startswith(HELPER_PREFIXES) or o.name in HELPER_NAMES:
        o.hide_render = True

# --- VERIFY outfit state from the EVALUATED depsgraph BEFORE rendering ---
deps = bpy.context.evaluated_depsgraph_get()
wrong = []
for name in CLOTHES:
    o = bpy.data.objects.get(name)
    if o is None:
        continue
    if not o.evaluated_get(deps).hide_render:
        wrong.append(name + " (should be hidden, is VISIBLE)")
if wrong:
    raise RuntimeError("OUTFIT TOGGLE CHECK FAILED: %r" % wrong)
print("OUTFIT CHECK PASSED — 0 garments visible")

# --- check for drivers on the tail bones (a driver would override keyframes) ---
TAIL_BONES = ["Tail Master", "Tail.L", "Tail.L.001", "Tail.L.002", "Tail.L.003",
              "Tail.R", "Tail.R.001", "Tail.R.002", "Tail.R.003"]
drivers_found = []
if rig.animation_data and rig.animation_data.drivers:
    for d in rig.animation_data.drivers:
        if any(tb in d.data_path for tb in TAIL_BONES):
            drivers_found.append(d.data_path)
            print("DRIVER on tail:", d.data_path)
log["tail_drivers"] = drivers_found

# --- tail motion authoring ---
# Rest axes: a pose bone's local Y runs along the bone (head->tail).
# Rotating about the local axis most aligned with armature Y (forward/back)
# moves the tip sideways (sway); the other horizontal local axis gives
# fore-aft curl. Compute per bone at runtime — never guess the axis.
def sway_curl_axes(pb):
    m = pb.bone.matrix_local
    x = Vector((m[0][0], m[1][0], m[2][0]))
    z = Vector((m[0][2], m[1][2], m[2][2]))
    y_axis = Vector((0.0, 1.0, 0.0))
    if abs(z.dot(y_axis)) >= abs(x.dot(y_axis)):
        return "z", "x"
    return "x", "z"

AXIS_IDX = {"x": 0, "y": 1, "z": 2}
TOTAL = 96          # frames, 24 fps = 4.0 s loop
KEY_FRAMES = [1, 13, 25, 37, 49, 61, 73, 85, 97]  # 97 == 1, closes the loop

def sine_val(frame, amp_deg, phase_offset):
    return amp_deg * math.sin(2.0 * math.pi * (frame - 1) / TOTAL + phase_offset)

def key_bone(pb, sway_amp, curl_amp, phase_offset, sway_axis, curl_axis):
    pb.rotation_mode = "XYZ"
    for f in KEY_FRAMES:
        e = [0.0, 0.0, 0.0]
        e[AXIS_IDX[sway_axis]] = math.radians(
            sine_val(f, sway_amp, phase_offset))
        e[AXIS_IDX[curl_axis]] = math.radians(
            sine_val(f, curl_amp, phase_offset - math.pi / 2.0))
        pb.rotation_euler = e
        pb.keyframe_insert(data_path="rotation_euler", frame=f)
    print("KEYED", pb.name, "sway_amp", sway_amp, "curl_amp", curl_amp,
          "phase", round(phase_offset, 2), "axes sway/curl", sway_axis, curl_axis)

axes_log = {}
# Tail Master: whole-tail gentle sway
pb = rig.pose.bones["Tail Master"]
sa, ca = sway_curl_axes(pb)
axes_log["Tail Master"] = (sa, ca)
key_bone(pb, 5.0, 2.0, 0.0, sa, ca)
# Chains: amplitude grows down the chain, each segment lags 8 frames.
CHAIN_SWAY = [8.0, 10.0, 12.0, 10.0]
CHAIN_CURL = [4.0, 5.0, 6.0, 5.0]
LAG_FRAMES = [0, 8, 16, 24]
for side, side_phase in (("L", 0.0), ("R", math.pi)):
    for i, seg in enumerate(["", ".001", ".002", ".003"]):
        name = "Tail.%s%s" % (side, seg)
        pb = rig.pose.bones[name]
        sa, ca = sway_curl_axes(pb)
        axes_log[name] = (sa, ca)
        lag_phase = -2.0 * math.pi * LAG_FRAMES[i] / TOTAL
        key_bone(pb, CHAIN_SWAY[i], CHAIN_CURL[i],
                 side_phase + lag_phase, sa, ca)
log["tail_axes"] = {k: list(v) for k, v in axes_log.items()}

# Breathing: tiny chest pitch, one slow breath per loop.
chest = rig.pose.bones.get("chest")
if chest is not None:
    chest.rotation_mode = "XYZ"
    sa, ca = sway_curl_axes(chest)
    # pitch = rotation about the local axis most aligned with armature X
    m = chest.bone.matrix_local
    x = Vector((m[0][0], m[1][0], m[2][0]))
    z = Vector((m[0][2], m[1][2], m[2][2]))
    x_axis = Vector((1.0, 0.0, 0.0))
    pitch_axis = "z" if abs(z.dot(x_axis)) >= abs(x.dot(x_axis)) else "x"
    for f in KEY_FRAMES:
        e = [0.0, 0.0, 0.0]
        e[AXIS_IDX[pitch_axis]] = math.radians(
            0.5 * math.sin(2.0 * math.pi * (f - 1) / TOTAL))
        chest.rotation_euler = e
        chest.keyframe_insert(data_path="rotation_euler", frame=f)
    print("KEYED chest breathing, pitch axis", pitch_axis)
    log["chest_pitch_axis"] = pitch_axis

# --- VERIFY the motion is live (keys not overridden): tail-tip world pos
# must actually move across the loop, and the Tail mesh bbox must change.
def tail_tip_world(bone_name):
    pb = rig.pose.bones[bone_name]
    return rig.matrix_world @ pb.tail

tip_log = {}
for f in (1, 25, 49, 73, 97):
    scene.frame_set(f)
    bpy.context.view_layer.update()
    tip_log[f] = {
        "L": [round(v, 4) for v in tail_tip_world("Tail.L.003")],
        "R": [round(v, 4) for v in tail_tip_world("Tail.R.003")],
    }
    print("TIP f%d L" % f, tip_log[f]["L"], "R", tip_log[f]["R"])
log["tail_tip_world"] = tip_log
spread_L = max(tip_log[f]["L"][0] for f in tip_log) - min(tip_log[f]["L"][0] for f in tip_log)
spread_R = max(tip_log[f]["R"][0] for f in tip_log) - min(tip_log[f]["R"][0] for f in tip_log)
print("TIP X SPREAD L", round(spread_L, 4), "R", round(spread_R, 4))
log["tip_x_spread_L"] = spread_L
log["tip_x_spread_R"] = spread_R
if spread_L < 0.02 or spread_R < 0.02:
    raise RuntimeError("MOTION CHECK FAILED — tail tips barely move (spread L %.4f R %.4f); "
                       "keys may be overridden by drivers" % (spread_L, spread_R))
print("MOTION CHECK PASSED — tails move")

# Save the authored motion into the copy (the motion blend is a deliverable).
bpy.ops.wm.save_mainfile()
print("SAVED motion blend:", COPY)

# --- render setup ---
if engine == "cycles":
    scene.render.engine = "CYCLES"
    scene.cycles.samples = samples
    scene.cycles.device = "GPU"
    # Enable the GPU for Cycles (the local script hard-codes CPU).
    prefs = bpy.context.preferences.addons.get("cycles")
    if prefs is not None:
        cprefs = prefs.preferences
        cprefs.compute_device_type = "CUDA"
        for dev in cprefs.devices:
            dev.use = True
        print("CYCLES GPU devices:", [(d.name, d.use) for d in cprefs.devices])
    scene.cycles.use_denoising = True
    try:
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception as e:
        print("denoiser set failed:", e)
else:
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.eevee.taa_render_samples = samples
scene.render.resolution_x = 480
scene.render.resolution_y = 640
scene.render.resolution_percentage = 100
scene.render.use_simplify = True
scene.render.simplify_subdivision_render = 0
scene.render.simplify_subdivision = 0
scene.render.use_persistent_data = False
scene.render.image_settings.file_format = "PNG"
scene.render.film_transparent = False
scene.render.fps = 24
scene.frame_start = 1
scene.frame_end = TOTAL

world = bpy.data.worlds.new("DaldriPlain")
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
if bg:
    bg.inputs[0].default_value = (0.85, 0.85, 0.87, 1.0)
    bg.inputs[1].default_value = 1.0
scene.world = world
for o in bpy.data.objects:
    if o.type == "LIGHT":
        try:
            o.data.energy = max(o.data.energy, 800.0)
        except Exception:
            pass

floor_z = mn[2]
bpy.ops.mesh.primitive_plane_add(size=20.0, location=(0.0, 0.0, floor_z))
floor = bpy.context.active_object
floor.name = "ShowcaseFloor"
mat = bpy.data.materials.new("ShowcaseFloorMat")
mat.use_nodes = True
bsdf = mat.node_tree.nodes.get("Principled BSDF")
if bsdf:
    bsdf.inputs["Base Color"].default_value = (0.78, 0.78, 0.80, 1.0)
    bsdf.inputs["Roughness"].default_value = 1.0
floor.data.materials.append(mat)
print("FLOOR at z=", floor_z)
log["floor_z"] = floor_z

# --- camera: full body back 3/4, head to toe, both tails visible ---
cam = scene.camera
if cam is None:
    cam_data = bpy.data.cameras.new("ShowcaseCam")
    cam = bpy.data.objects.new("ShowcaseCam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
cam.data.lens = 50.0
target = Vector((0.0, 0.0, (mn[2] + mx[2]) / 2.0))
radius = 6.5
a = math.radians(35.0)
cam.location = (radius * math.sin(a), radius * math.cos(a), 1.7)
d = target - cam.location
cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
log["camera_location"] = list(cam.location)
log["camera_target"] = list(target)
print("CAMERA back 3/4", tuple(cam.location), "target", tuple(target))

if mode == "probe":
    for f in (1, 25, 49, 73):
        scene.frame_set(f)
        outpath = os.path.join(OUTDIR, "probe_f%03d.png" % f)
        scene.render.filepath = outpath
        print("PROBE RENDER frame", f, "->", outpath)
        bpy.ops.render.render(write_still=True)
        print("PROBE DONE frame", f, "exists", os.path.exists(outpath),
              "bytes", os.path.getsize(outpath) if os.path.exists(outpath) else 0)
else:
    scene.render.filepath = os.path.join(FRAMES, "frame_####.png")
    print("RENDERING animation frames 1..%d -> %s" % (TOTAL, FRAMES))
    bpy.ops.render.render(animation=True)
    done = sorted(fn for fn in os.listdir(FRAMES) if fn.endswith(".png"))
    print("FRAMES rendered:", len(done), "first", done[:1], "last", done[-1:])
    log["frames_rendered"] = len(done)

with open(os.path.join(OUTDIR, "daldri_tail_motion_log_%s.json" % mode), "w") as f:
    json.dump(log, f, indent=2)
print("LOG written — mode", mode, "engine", engine)
