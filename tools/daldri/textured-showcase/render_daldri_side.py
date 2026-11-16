"""Daldri textured full-body showcase — clothes OFF by default, one clothed shot.
Loads the ORIGINAL Daldri_Final_2.02.blend as-is (never saves over it).
Cycles, bright plain background, full body head-to-toe, never cropped.

Usage (one shot per Blender invocation, fresh process each time):
  blender --background --python render_daldri_showcase.py -- <shot> [samples]
  shot: front_noclothes | 34_noclothes | front_clothed | back_noclothes | side_noclothes
  (this copy adds side_noclothes: same framing as the front shot, camera
  rotated 90 degrees around her — her LEFT side to camera, +X)
  samples: default 64 (modest, fits RAM; denoise ON)

Rules (Jay 2026-11-07 ~19:32): never show clay/untextured unless asked;
clothes OFF by default; one clothed shot too; full body, never cropped.

OUTFIT MECHANISM (measured 2026-11-08, probe_toggles2/3): a plain
hide_render = True does NOT hide garments in this file — every garment
object has a DRIVER on hide_render/hide_viewport, driven by numbered
custom properties on the rig's pose bones. The depsgraph re-evaluates the
drivers at render time and silently overwrites direct hide_render /
mod.show_render assignments (same trap as Pond 295's keyframed props).
The ONLY working control is the rig toggle itself: set the pose-bone
custom property AND keyframe it at frame 1 (set_prop_keyed method),
then verify by reading the EVALUATED hide_render before rendering.
Toggle values on Bone.005 are 3-state enums: 0 = off, 1 = alternate
variant, 2 = Seamstress variant. Bone.003 toggles are booleans.
The body Mask modifiers are ALSO driver-controlled (Mask <- Bone.003
"4. Boots", Mask.001 <- Bone.005 "6. Socks") — they follow the toggles
automatically; never set mod.show_render directly.
Non-clothing toggles (Eyes=2 glasses, Hair Style, Tails, Pointy ears)
are left exactly as the artist saved them.
"""
import bpy, sys, os, json, math
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
shot = argv[0]
samples = int(argv[1]) if len(argv) > 1 else 64
assert shot in ("front_noclothes", "34_noclothes", "front_clothed", "back_noclothes", "side_noclothes"), shot

ORIG = "/home/hatch/workspace/browser_downloads/sess-730209713/browser-download-20261103T170424.632030939Z-5-Daldri_Final_2.02_H9dlq2G.blend"
OUTDIR = "/home/hatch/workspace/daldri-work/textured-showcase"
os.makedirs(OUTDIR, exist_ok=True)

# Garment meshes (from inspect.json, measured). Hidden for clothes-off shots
# via the rig toggles below — NOT via hide_render (drivers overwrite it).
CLOTHES = [
    "1.strapend.solid.002", "Apron", "Belt", "Belt handles", "Boots", "Bra",
    "Lazo left apron", "Leather gloves", "Panties.001",
    "Seamstress Neck", "Seamstress shirt", "Seamstress shoes",
    "Seamstress Skirt", "Seamstress Skirt.001", "Seamstress Skirt.002",
    "Seamstress soles", "Seamstress Stockings",
    "Shirt", "Shoes", "Skirt", "Stockings", "Straps", "Suela", "Top leather",
]
# The 8 pieces of the artist's saved (Seamstress) outfit — visible by default.
SEAMSTRESS_PIECES = [
    "Seamstress Neck", "Seamstress shirt", "Seamstress shoes",
    "Seamstress Skirt", "Seamstress Skirt.001", "Seamstress Skirt.002",
    "Seamstress soles", "Seamstress Stockings",
]
# Rig outfit toggles: bone -> {prop: (off_value, clothed_value)}.
# Bone.005 enums: 0 off / 1 alternate variant / 2 Seamstress variant.
# Bone.003 booleans: False off / True on (alternate outfit pieces).
TOGGLES = {
    "Bone.005": {"1. Bra": (0, 0), "2. Shirt": (0, 2), "3. Panties": (0, 0),
                 "5. Skirt": (0, 2), "6. Socks": (0, 2), "7. Shoes": (0, 2)},
    "Bone.003": {"1. Top": (False, False), "2. Gloves": (False, False),
                 "3. Harness": (False, False), "4. Boots": (False, False)},
}
# Garment object -> (toggle bone, toggle prop, value that shows it).
# Used for the outfit-option JSON (the real wardrobe control).
GARMENT_TOGGLE = {
    "Bra": ("Bone.005", "1. Bra", 1),
    "Apron": ("Bone.005", "1. Bra", 3),
    "Lazo left apron": ("Bone.005", "1. Bra", 3),
    "Seamstress shirt": ("Bone.005", "2. Shirt", 2),
    "Seamstress Neck": ("Bone.005", "2. Shirt", 2),
    "Shirt": ("Bone.005", "2. Shirt", 1),
    "Panties.001": ("Bone.005", "3. Panties", True),
    "Seamstress Skirt": ("Bone.005", "5. Skirt", 2),
    "Seamstress Skirt.001": ("Bone.005", "5. Skirt", 2),
    "Seamstress Skirt.002": ("Bone.005", "5. Skirt", 2),
    "Skirt": ("Bone.005", "5. Skirt", 1),
    "Belt": ("Bone.005", "5. Skirt", 1),
    "Belt handles": ("Bone.005", "5. Skirt", 1),
    "Heart pin": ("Bone.005", "5. Skirt", 1),
    "Seamstress Stockings": ("Bone.005", "6. Socks", 2),
    "Stockings": ("Bone.005", "6. Socks", 1),
    "Seamstress shoes": ("Bone.005", "7. Shoes", 2),
    "Seamstress soles": ("Bone.005", "7. Shoes", 2),
    "Shoes": ("Bone.005", "7. Shoes", 1),
    "Top leather": ("Bone.003", "1. Top", True),
    "Leather gloves": ("Bone.003", "2. Gloves", True),
    "1.strapend.solid.002": ("Bone.003", "3. Harness", True),
    "Straps": ("Bone.003", "3. Harness", True),
    "Rings": ("Bone.003", "3. Harness", True),
    "Boots": ("Bone.003", "4. Boots", True),
    "Suela": ("Bone.003", "4. Boots", True),
}
# Rig-widget / helper objects that must never render (no drivers on these —
# a direct hide_render assignment works for them).
HELPER_PREFIXES = ("WGT-", "Gear Icon", "Hair Icon", "Harness Icon", "Nips Icon")
HELPER_NAMES = {"BézierCircle", "mouth shapekeys", "pussy curve",
                "NurbsPath.005", "NurbsPath.006", "metarig"}

log = {"shot": shot, "samples": samples, "original": ORIG}

bpy.ops.wm.open_mainfile(filepath=ORIG)
scene = bpy.context.scene
scene.frame_set(1)

# --- outfit toggles: THE clothes control (set + keyframe, 295 method) ---
def set_outfit_toggles(clothed):
    rig = bpy.data.objects["Daldri Rig"]
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    applied = {}
    for bone_name, props in TOGGLES.items():
        pb = rig.pose.bones[bone_name]
        for prop, (off_v, on_v) in props.items():
            v = on_v if clothed else off_v
            pb[prop] = v
            try:
                pb.keyframe_insert(data_path='["%s"]' % prop, frame=1)
            except Exception as e:
                print("KEYFRAME FAILED", bone_name, prop, e)
            applied["%s:%s" % (bone_name, prop)] = v
            print("TOGGLE", bone_name, prop, "=", v)
    bpy.context.view_layer.update()
    return applied

log["toggles_applied"] = set_outfit_toggles(shot == "front_clothed")

# --- inventory: images / packed ---
imgs = [(im.name, im.size[0], im.size[1], im.packed_file is not None)
        for im in bpy.data.images]
log["images_total"] = len(imgs)
log["images_with_data"] = sum(1 for _, w, h, _ in imgs if w > 0 and h > 0)
log["images_packed"] = sum(1 for *_, p in imgs if p)
print("IMAGES total", log["images_total"], "with_data", log["images_with_data"],
      "packed", log["images_packed"])

# --- body bbox (evaluated, after toggles so masks reflect the shot) ---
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

# --- shape keys on the body: log values, zero clothing-related ones for clothes-off ---
clothing_key_names = []
if body.data.shape_keys:
    for kb in body.data.shape_keys.key_blocks:
        if kb.name != "Basis":
            print("SHAPEKEY", kb.name, kb.value)
            log.setdefault("shapekeys", {})[kb.name] = kb.value
            if any(w in kb.name.lower() for w in ("stocking", "bra", "harness", "pushup")):
                clothing_key_names.append(kb.name)
if shot != "front_clothed":
    for kb in body.data.shape_keys.key_blocks:
        if kb.name in clothing_key_names:
            kb.value = 0.0
            print("SHAPEKEY zeroed (clothes-off):", kb.name)
log["shapekeys_zeroed"] = clothing_key_names if shot != "front_clothed" else []

# --- mask modifiers on the body: LOG ONLY. They are driver-controlled
# (Mask <- Bone.003 "4. Boots", Mask.001 <- Bone.005 "6. Socks") and follow
# the toggles automatically — direct show_render assignment is overwritten.
mask_info = []
for mod in body.modifiers:
    if mod.type == "MASK":
        ev = mod.evaluated_get(deps) if hasattr(mod, "evaluated_get") else mod
        info = {"name": mod.name, "vertex_group": getattr(mod, "vertex_group", ""),
                "invert": getattr(mod, "invert_vertex_group", False),
                "show_render": mod.show_render}
        mask_info.append(info)
        print("MASK", info)
log["masks"] = mask_info

# --- default visibility of clothing meshes (what the artist saved as the outfit) ---
vis = {}
for name in CLOTHES:
    o = bpy.data.objects.get(name)
    if o is None:
        vis[name] = "MISSING"
        print("CLOTHES MISSING:", name)
    else:
        vis[name] = {"hide_render": o.hide_render, "hide_viewport": o.hide_viewport}
        print("CLOTHES", name, "hide_render=", o.hide_render)
log["clothes_default_visibility"] = vis

# --- hide helpers always (no drivers on these; direct assignment works) ---
hidden = []
for o in bpy.data.objects:
    if o.name.startswith(HELPER_PREFIXES) or o.name in HELPER_NAMES:
        o.hide_render = True
        hidden.append(o.name)
log["hidden_for_shot"] = hidden
print("HIDDEN helpers", len(hidden), "objects for", shot)

# --- VERIFY the outfit state from the EVALUATED depsgraph BEFORE rendering.
# If any garment is in the wrong state, fail loudly instead of rendering
# another wrong image (the previous script logged the hide but rendered
# the clothes anyway — only the rendered image is proof).
deps = bpy.context.evaluated_depsgraph_get()
if shot == "front_clothed":
    must_hide = [n for n in CLOTHES if n not in SEAMSTRESS_PIECES]
    must_show = list(SEAMSTRESS_PIECES)
else:
    must_hide = list(CLOTHES)
    must_show = []
evaluated_vis = {}
wrong = []
for name in CLOTHES:
    o = bpy.data.objects.get(name)
    if o is None:
        continue
    ev_hidden = o.evaluated_get(deps).hide_render
    evaluated_vis[name] = "hidden" if ev_hidden else "VISIBLE"
    if name in must_hide and not ev_hidden:
        wrong.append(name + " (should be hidden, is VISIBLE)")
    if name in must_show and ev_hidden:
        wrong.append(name + " (should be visible, is hidden)")
log["evaluated_visibility"] = evaluated_vis
print("EVALUATED VISIBILITY:", evaluated_vis)
if wrong:
    raise RuntimeError("OUTFIT TOGGLE CHECK FAILED — garments in wrong state: %r" % wrong)
print("OUTFIT CHECK PASSED for", shot)

# --- outfit option dump (measured from the file, for the wardrobe system) ---
def material_images(mat):
    out = []
    if mat and mat.use_nodes:
        for n in mat.node_tree.nodes:
            if n.type == "TEX_IMAGE" and n.image is not None:
                out.append({"image": n.image.name, "w": n.image.size[0],
                            "h": n.image.size[1],
                            "packed": n.image.packed_file is not None})
    return out

option = {"name": "Daldri Original Outfit", "source": "Daldri_Final_2.02.blend",
          "creator": "Daldri (SmutBase)", "licence": "CC BY-NC-ND 4.0",
          "pieces": [], "hidden_by_default": [],
          "rig_toggles": {
              "Bone.005": {"1. Bra": "0 off / 1 bra / 3 apron set",
                           "2. Shirt": "0 off / 1 alternate shirt / 2 Seamstress shirt",
                           "3. Panties": "False off / True on",
                           "5. Skirt": "0 off / 1 alternate skirt+belt / 2 Seamstress skirt",
                           "6. Socks": "0 off / 1 alternate stockings / 2 Seamstress stockings",
                           "7. Shoes": "0 off / 1 alternate shoes / 2 Seamstress shoes"},
              "Bone.003": {"1. Top": "False off / True top leather",
                           "2. Gloves": "False off / True leather gloves",
                           "3. Harness": "False off / True harness straps + rings",
                           "4. Boots": "False off / True boots + soles"}},
          "toggles_for_this_shot": log["toggles_applied"]}
for name in CLOTHES:
    o = bpy.data.objects.get(name)
    if o is None:
        continue
    entry = {"mesh": name, "verts": len(o.data.vertices) if o.type == "MESH" else 0,
             "materials": [], "visible_by_default": not vis[name].get("hide_render", True)
             if isinstance(vis[name], dict) else False}
    if name in GARMENT_TOGGLE:
        bone, prop, show_v = GARMENT_TOGGLE[name]
        entry["rig_toggle"] = {"bone": bone, "prop": prop, "show_value": show_v,
                               "value_for_this_shot": log["toggles_applied"].get("%s:%s" % (bone, prop))}
    for slot in o.material_slots:
        m = slot.material
        entry["materials"].append({"material": m.name if m else None,
                                   "images": material_images(m)})
    if entry["visible_by_default"]:
        option["pieces"].append(entry)
    else:
        option["hidden_by_default"].append(entry)
with open(os.path.join(OUTDIR, "daldri_outfit_option.json"), "w") as f:
    json.dump(option, f, indent=2)
print("OUTFIT OPTION pieces visible by default:", len(option["pieces"]),
      "hidden by default:", len(option["hidden_by_default"]))
log["outfit_pieces_visible"] = [p["mesh"] for p in option["pieces"]]
log["outfit_pieces_hidden"] = [p["mesh"] for p in option["hidden_by_default"]]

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

# --- ground plane at feet level (floor rule: she stands ON the floor, never floats) ---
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

# --- camera: full body, head to toe, never cropped ---
cam = scene.camera
if cam is None:
    cam_data = bpy.data.cameras.new("ShowcaseCam")
    cam = bpy.data.objects.new("ShowcaseCam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
cam.data.lens = 50.0
target = Vector((0.0, 0.0, (mn[2] + mx[2]) / 2.0))
radius = 6.5
if shot.startswith("front"):
    cam.location = (0.0, -radius, 1.7)
elif shot.startswith("back"):  # back view: 180 degrees around Z from front
    cam.location = (0.0, radius, 1.7)
elif shot.startswith("side"):  # side view: 90 degrees around Z — her LEFT side (+X) to camera
    cam.location = (radius, 0.0, 1.7)
else:  # 3/4 view, 35 degrees around Z
    a = math.radians(35.0)
    cam.location = (radius * math.sin(a), -radius * math.cos(a), 1.7)
d = target - cam.location
cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
log["camera_location"] = list(cam.location)
log["camera_target"] = list(target)
print("CAMERA", shot, tuple(cam.location), "target", tuple(target))

outpath = os.path.join(OUTDIR, {
    "front_noclothes": "daldri_fullbody_front_noclothes.png",
    "34_noclothes": "daldri_fullbody_34_noclothes.png",
    "front_clothed": "daldri_fullbody_front_clothed.png",
    "back_noclothes": "daldri_fullbody_back_noclothes.png",
    "side_noclothes": "daldri_fullbody_side_noclothes.png",
}[shot])
scene.render.filepath = outpath
print("RENDERING", shot, "->", outpath, "samples", samples)
bpy.ops.render.render(write_still=True)
print("DONE", shot, outpath, "exists", os.path.exists(outpath),
      "bytes", os.path.getsize(outpath) if os.path.exists(outpath) else 0)
with open(os.path.join(OUTDIR, f"daldri_showcase_log_{shot}.json"), "w") as f:
    json.dump(log, f, indent=2)
print("LOG written")
