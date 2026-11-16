"""Daldri "New face" shape-key showcase — full body front + face close-ups.
Loads the ORIGINAL Daldri_Final_2.02.blend as-is (never saves over it).
Cycles, bright plain background, textured, hair ON, clothes OFF.

Usage (one shot per Blender invocation, fresh process each time):
  blender --background --python render_daldri_newface.py -- <shot> [samples]
  shot: front_newface | face_closeup_newface | face_closeup_current
  samples: default 64 (denoise ON)

Outfit mechanism (measured 2026-11-08): garments are DRIVER-controlled
via rig bone custom properties (value 2 = visible). The ONLY working
control is the rig toggle itself: set + keyframe at frame 1, then verify
the EVALUATED hide_render before rendering. Noclothes = all Bone.005 = 0,
all Bone.003 = False. Same method as render_daldri_showcase.py.

Shape-key mechanism (same trap family): the depsgraph re-evaluates at
render time, so the "New face" value is SET and KEYFRAMED at frame 1,
then verified from the EVALUATED mesh before rendering.
"""
import bpy, sys, os, json, math
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
shot = argv[0]
samples = int(argv[1]) if len(argv) > 1 else 64
assert shot in ("front_newface", "face_closeup_newface", "face_closeup_current"), shot
NEW_FACE_VALUE = 1.0 if shot != "face_closeup_current" else 0.0

ORIG = "/home/hatch/workspace/browser_downloads/sess-730209713/browser-download-20261103T170424.632030939Z-5-Daldri_Final_2.02_H9dlq2G.blend"
OUTDIR = "/home/hatch/workspace/daldri-work/textured-showcase"
os.makedirs(OUTDIR, exist_ok=True)

CLOTHES = [
    "1.strapend.solid.002", "Apron", "Belt", "Belt handles", "Boots", "Bra",
    "Lazo left apron", "Leather gloves", "Panties.001",
    "Seamstress Neck", "Seamstress shirt", "Seamstress shoes",
    "Seamstress Skirt", "Seamstress Skirt.001", "Seamstress Skirt.002",
    "Seamstress soles", "Seamstress Stockings",
    "Shirt", "Shoes", "Skirt", "Stockings", "Straps", "Suela", "Top leather",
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

log = {"shot": shot, "samples": samples, "original": ORIG,
       "new_face_value": NEW_FACE_VALUE}

bpy.ops.wm.open_mainfile(filepath=ORIG)
scene = bpy.context.scene
scene.frame_set(1)

# --- outfit toggles: set + keyframe at frame 1, noclothes ---
rig = bpy.data.objects["Daldri Rig"]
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
log["toggles_applied"] = applied

# --- "New face" shape key: set + UNMUTE + keyframe at frame 1 ---
# MEASURED 2026-11-08: "New face" ships MUTED (mute=True) in the file,
# so value=1.0 alone renders pixel-identical to 0.0 (verified by image
# diff: max 1.0/255). Unmuting is in-memory only, never saved.
body = bpy.data.objects["Daldri Body"]
kb = body.data.shape_keys.key_blocks.get("New face")
assert kb is not None, "New face shape key NOT FOUND on Daldri Body"
kb.value = NEW_FACE_VALUE
kb.mute = False
try:
    kb.keyframe_insert(data_path="value", frame=1)
    kb.keyframe_insert(data_path="mute", frame=1)
except Exception as e:
    print("SHAPEKEY KEYFRAME FAILED", e)
print("SHAPEKEY New face =", NEW_FACE_VALUE, "mute =", kb.mute)
log["new_face_set"] = NEW_FACE_VALUE
log["new_face_mute"] = kb.mute
# zero clothing-related keys (clothes-off)
for k in body.data.shape_keys.key_blocks:
    if k.name != "Basis" and any(w in k.name.lower()
                                 for w in ("stocking", "bra", "harness", "pushup")):
        k.value = 0.0
        print("SHAPEKEY zeroed (clothes-off):", k.name)
bpy.context.view_layer.update()

# --- body bbox (evaluated, after toggles so masks reflect the shot) ---
deps = bpy.context.evaluated_depsgraph_get()
bev = body.evaluated_get(deps)
bb = [bev.matrix_world @ Vector(c) for c in bev.bound_box]
mn = [min(p[i] for p in bb) for i in range(3)]
mx = [max(p[i] for p in bb) for i in range(3)]
log["body_bbox_min"] = mn
log["body_bbox_max"] = mx
log["body_height"] = mx[2] - mn[2]
print("BODY BBOX", mn, mx, "height", log["body_height"])

# --- VERIFY the New face value + mute from the EVALUATED mesh ---
ev_body = body.evaluated_get(deps)
ev_kb = ev_body.data.shape_keys.key_blocks.get("New face") if ev_body.data.shape_keys else None
ev_val = ev_kb.value if ev_kb is not None else None
ev_mute = ev_kb.mute if ev_kb is not None else None
log["new_face_evaluated"] = ev_val
log["new_face_evaluated_mute"] = ev_mute
print("NEW FACE EVALUATED VALUE:", ev_val, "MUTE:", ev_mute)
if ev_val is None or abs(ev_val - NEW_FACE_VALUE) > 1e-6:
    raise RuntimeError("NEW FACE CHECK FAILED — evaluated value %r, wanted %r"
                       % (ev_val, NEW_FACE_VALUE))
if ev_mute:
    raise RuntimeError("NEW FACE CHECK FAILED — key is still MUTED in the evaluated mesh")
print("NEW FACE CHECK PASSED for", shot)

# --- VERIFY the outfit state from the EVALUATED depsgraph ---
wrong = []
for name in CLOTHES:
    o = bpy.data.objects.get(name)
    if o is None:
        continue
    if not o.evaluated_get(deps).hide_render:
        wrong.append(name + " (should be hidden, is VISIBLE)")
if wrong:
    raise RuntimeError("OUTFIT TOGGLE CHECK FAILED: %r" % wrong)
print("OUTFIT CHECK PASSED for", shot)

# --- hide helpers always (no drivers on these) ---
hidden = []
for o in bpy.data.objects:
    if o.name.startswith(HELPER_PREFIXES) or o.name in HELPER_NAMES:
        o.hide_render = True
        hidden.append(o.name)
log["hidden_for_shot"] = hidden

# --- render setup: Cycles, bright plain background, no dark lighting ---
scene.render.engine = "CYCLES"
scene.cycles.samples = samples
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
scene.render.use_persistent_data = False
scene.render.image_settings.file_format = "PNG"
scene.render.film_transparent = False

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

# --- ground plane at feet level (floor rule) ---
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

# --- camera ---
cam = scene.camera
if cam is None:
    cam_data = bpy.data.cameras.new("ShowcaseCam")
    cam = bpy.data.objects.new("ShowcaseCam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
cam.data.lens = 50.0
if shot == "front_newface":
    target = Vector((0.0, 0.0, (mn[2] + mx[2]) / 2.0))
    cam.location = (0.0, -6.5, 1.7)
else:
    # face close-up: aim at the head bone, ~1.1 m in front
    head_pos = None
    for pb in rig.pose.bones:
        if pb.name.lower() in ("head", "def-head"):
            head_pos = rig.matrix_world @ pb.head
            break
    if head_pos is None:
        head_pos = Vector((0.0, 0.0, mx[2] - 0.12))
    target = Vector((head_pos.x, head_pos.y, head_pos.z))
    cam.location = (head_pos.x, head_pos.y - 1.1, head_pos.z)
    print("HEAD POS", tuple(head_pos))
d = target - cam.location
cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
log["camera_location"] = list(cam.location)
log["camera_target"] = list(target)
print("CAMERA", shot, tuple(cam.location), "target", tuple(target))

outpath = os.path.join(OUTDIR, {
    "front_newface": "daldri_fullbody_front_newface.png",
    "face_closeup_newface": "daldri_face_closeup_newface.png",
    "face_closeup_current": "daldri_face_closeup_current.png",
}[shot])
scene.render.filepath = outpath
print("RENDERING", shot, "->", outpath, "samples", samples)
bpy.ops.render.render(write_still=True)
print("DONE", shot, outpath, "exists", os.path.exists(outpath),
      "bytes", os.path.getsize(outpath) if os.path.exists(outpath) else 0)
with open(os.path.join(OUTDIR, f"daldri_newface_log_{shot}.json"), "w") as f:
    json.dump(log, f, indent=2)
print("LOG written")
