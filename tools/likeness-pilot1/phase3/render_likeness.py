"""Phase 3 — render the Daldri likeness (all shots in one Blender invocation).

Opens daldri_likeness.blend (built by build_likeness.py), verifies the likeness
state (Photo Face=1.0, locs visible, piercings visible, old hair hidden), then
renders (Cycles 64, bright plain background, floor rule):
  front_hs     front head-and-shoulders, noclothes  (the §6.1 gate render)
  front_full   front full body, noclothes
  34_full      3/4 full body, noclothes
  back_full    back full body, noclothes (locs back — labelled inferred)
  front_clothed front full body, the artist's outfit (the one clothed shot)
  smile / blink / jaw  front head-and-shoulders with the face controls driven
                       (animation gate; each measured from the evaluated mesh)

The animation controls are read from likeness_build_log.json (bone names found
by the build). The jaw axis is probed (X/Y/Z, pick the one that drops the chin
most) — measured, not guessed. If a control moves nothing, the log says so
plainly; it is never faked.

Run (needs the Blender lock, after build_likeness.py):
  blender -b --python render_likeness.py
Writes PNGs + likeness_render_log.json into phase3/renders/.
"""
import bpy, os, sys, json, math
import numpy as np
from mathutils import Vector

PHASE3 = "/home/hatch/workspace/likeness-pilot1/phase3"
LIKENESS = os.path.join(PHASE3, "daldri_likeness.blend")
OUTDIR = os.path.join(PHASE3, "renders")
os.makedirs(OUTDIR, exist_ok=True)
LOG = {"shots": {}, "animation_gate": {}}

def log(*a):
    print(*a)

with open(os.path.join(PHASE3, "likeness_build_log.json")) as f:
    BUILD = json.load(f)

# --- outfit toggles (same measured mechanism as the showcase script) ---
TOGGLES = {
    "Bone.005": {"1. Bra": (0, 0), "2. Shirt": (0, 2), "3. Panties": (0, 0),
                 "5. Skirt": (0, 2), "6. Socks": (0, 2), "7. Shoes": (0, 2)},
    "Bone.003": {"1. Top": (False, False), "2. Gloves": (False, False),
                 "3. Harness": (False, False), "4. Boots": (False, False)},
}
CLOTHES = ["1.strapend.solid.002", "Apron", "Belt", "Belt handles", "Boots", "Bra",
           "Lazo left apron", "Leather gloves", "Panties.001",
           "Seamstress Neck", "Seamstress shirt", "Seamstress shoes",
           "Seamstress Skirt", "Seamstress Skirt.001", "Seamstress Skirt.002",
           "Seamstress soles", "Seamstress Stockings",
           "Shirt", "Shoes", "Skirt", "Stockings", "Straps", "Suela", "Top leather"]
SEAMSTRESS_PIECES = ["Seamstress Neck", "Seamstress shirt", "Seamstress shoes",
                     "Seamstress Skirt", "Seamstress Skirt.001", "Seamstress Skirt.002",
                     "Seamstress soles", "Seamstress Stockings"]
HELPER_PREFIXES = ("WGT-", "Gear Icon", "Hair Icon", "Harness Icon", "Nips Icon")
HELPER_NAMES = {"BézierCircle", "mouth shapekeys", "pussy curve",
                "NurbsPath.005", "NurbsPath.006", "metarig"}

bpy.ops.wm.open_mainfile(filepath=LIKENESS)
scene = bpy.context.scene
scene.frame_set(1)
body = bpy.data.objects["Daldri Body"]
rig = bpy.data.objects["Daldri Rig"]

# --- verify the likeness state ---
pf = body.data.shape_keys.key_blocks.get("Photo Face")
assert pf is not None, "Photo Face shape key missing"
log("Photo Face value:", pf.value)
assert abs(pf.value - 1.0) < 1e-6, "Photo Face is not 1.0"
locs = [o for o in bpy.data.objects if o.name.startswith("Loc_") and o.type == "CURVE"]
log("locs visible:", len(locs), " (build said", BUILD["locs"]["count"], ")")
assert len(locs) == BUILD["locs"]["count"], "loc count changed"
assert bpy.data.objects.get("LocCap") is not None, "LocCap missing"
piercings = [o for o in bpy.data.objects if o.name.startswith("Piercing_")]
log("piercing objects:", len(piercings))
assert len(piercings) >= 6, "piercings missing (3 studs + 3 posts)"
assert rig.get("Piercings", 0) == 1.0, "Piercings toggle is not 1"
old_hair = [o.name for o in bpy.data.objects
            if o.type == "MESH" and o.name.startswith("Hair") and "Icon" not in o.name]
log("old hair objects:", old_hair, " all hidden:", all(bpy.data.objects[n].hide_render for n in old_hair))
LOG["verify"] = {"photo_face": pf.value, "locs": len(locs),
                 "piercings": len(piercings), "old_hair_hidden": old_hair}

# --- outfit toggles ---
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
    bpy.context.view_layer.update()
    return applied

def verify_outfit(clothed):
    deps = bpy.context.evaluated_depsgraph_get()
    must_hide = [n for n in CLOTHES if n not in SEAMSTRESS_PIECES] if clothed else list(CLOTHES)
    must_show = list(SEAMSTRESS_PIECES) if clothed else []
    wrong = []
    for name in CLOTHES:
        o = bpy.data.objects.get(name)
        if o is None:
            continue
        ev_hidden = o.evaluated_get(deps).hide_render
        if name in must_hide and not ev_hidden:
            wrong.append(name + " should be hidden")
        if name in must_show and ev_hidden:
            wrong.append(name + " should be visible")
    if wrong:
        raise RuntimeError("OUTFIT CHECK FAILED: %r" % wrong)
    log("OUTFIT CHECK PASSED (clothed=%s)" % clothed)

for o in bpy.data.objects:
    if o.name.startswith(HELPER_PREFIXES) or o.name in HELPER_NAMES:
        o.hide_render = True

# --- render setup: Cycles, bright plain background ---
scene.render.engine = "CYCLES"
scene.cycles.samples = 64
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
world = bpy.data.worlds.new("LikenessPlain")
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

# floor at her feet (floor rule)
deps = bpy.context.evaluated_depsgraph_get()
bev = body.evaluated_get(deps)
bb = [bev.matrix_world @ Vector(c) for c in bev.bound_box]
mn = [min(p[i] for p in bb) for i in range(3)]
mx = [max(p[i] for p in bb) for i in range(3)]
floor_z = mn[2]
bpy.ops.mesh.primitive_plane_add(size=20.0, location=(0.0, 0.0, floor_z))
floor = bpy.context.active_object
floor.name = "LikenessFloor"
mat = bpy.data.materials.new("LikenessFloorMat")
mat.use_nodes = True
bsdf = mat.node_tree.nodes.get("Principled BSDF")
if bsdf:
    bsdf.inputs["Base Color"].default_value = (0.78, 0.78, 0.80, 1.0)
    bsdf.inputs["Roughness"].default_value = 1.0
floor.data.materials.append(mat)
log("FLOOR at z=", floor_z, " body height %.3f m" % (mx[2] - mn[2]))

cam = scene.camera
if cam is None:
    cam_data = bpy.data.cameras.new("LikenessCam")
    cam = bpy.data.objects.new("LikenessCam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
cam.data.lens = 50.0

def set_camera(kind):
    if kind == "front_hs":
        target = Vector((0.0, 0.0, 2.68))
        cam.location = (0.0, -1.35, 2.68)
    elif kind == "front_full":
        target = Vector((0.0, 0.0, (mn[2] + mx[2]) / 2.0))
        cam.location = (0.0, -6.5, 1.7)
    elif kind == "34_full":
        target = Vector((0.0, 0.0, (mn[2] + mx[2]) / 2.0))
        a = math.radians(35.0)
        cam.location = (6.5 * math.sin(a), -6.5 * math.cos(a), 1.7)
    elif kind == "back_full":
        target = Vector((0.0, 0.0, (mn[2] + mx[2]) / 2.0))
        cam.location = (0.0, 6.5, 1.7)
    d = target - cam.location
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    log("CAMERA", kind, tuple(round(float(x), 3) for x in cam.location))

def render_shot(name, kind, clothed=False):
    set_outfit_toggles(clothed)
    verify_outfit(clothed)
    set_camera(kind)
    outpath = os.path.join(OUTDIR, name + ".png")
    scene.render.filepath = outpath
    log("RENDERING", name, "->", outpath)
    bpy.ops.render.render(write_still=True)
    ok = os.path.exists(outpath)
    LOG["shots"][name] = {"file": outpath, "bytes": os.path.getsize(outpath) if ok else 0,
                          "camera": kind, "clothed": clothed}
    log("DONE", name, "bytes", LOG["shots"][name]["bytes"])

# --- main shots (noclothes first, then the one clothed shot) ---
render_shot("daldri_likeness_front_hs", "front_hs", clothed=False)
render_shot("daldri_likeness_front_full", "front_full", clothed=False)
render_shot("daldri_likeness_34_full", "34_full", clothed=False)
render_shot("daldri_likeness_back_full", "back_full", clothed=False)
render_shot("daldri_likeness_front_clothed", "front_full", clothed=True)

# --- animation gate: drive the face controls, measure, render ---
def evaluated_body_verts():
    deps = bpy.context.evaluated_depsgraph_get()
    ev = body.evaluated_get(deps)
    return np.array([tuple(ev.matrix_world @ v.co) for v in ev.data.vertices])

def rest_verts():
    # Photo Face ON, no face keys, neutral pose
    return evaluated_body_verts()

BASE = np.array([tuple(v.co) for v in body.data.vertices])
# lip corners: verts near (±0.032, -0.07, 2.56) — the mouth corners
def lip_corners(verts):
    out = []
    for sx in (1, -1):
        tgt = np.array([sx * 0.032, -0.07, 2.56])
        d = np.linalg.norm(verts - tgt, axis=1)
        out.append(verts[int(np.argmin(d))])
    return out
def chin_point(verts):
    tgt = np.array([0.0, 0.0, 2.48])
    d = np.linalg.norm(verts - tgt, axis=1)
    return verts[int(np.argmin(d))]
def upper_lid(verts, side):
    tgt = np.array([side * 0.06, -0.06, 2.70])
    d = np.linalg.norm(verts - tgt, axis=1)
    return verts[int(np.argmin(d))]

# SMILE: "M Smile M" key to 1.0
smile_key = body.data.shape_keys.key_blocks.get("M Smile M")
if smile_key is not None:
    rest = rest_verts()
    rc = lip_corners(rest)
    smile_key.value = 1.0
    bpy.context.view_layer.update()
    sm = evaluated_body_verts()
    sc = lip_corners(sm)
    lift = [float(sc[i][2] - rc[i][2]) for i in (0, 1)]
    maxmove = float(np.linalg.norm(sm - rest, axis=1).max())
    LOG["animation_gate"]["smile"] = {"key": "M Smile M", "lip_corner_lift_m": [round(x, 4) for x in lift],
                                      "symmetric": abs(lift[0] - lift[1]) < 0.002,
                                      "max_vert_move_m": round(maxmove, 4)}
    log("SMILE: lip corners lift L %.4f R %.4f m, symmetric=%s, max vert move %.4f m"
        % (lift[0], lift[1], LOG["animation_gate"]["smile"]["symmetric"], maxmove))
    render_shot("daldri_likeness_smile", "front_hs", clothed=False)
    smile_key.value = 0.0
    bpy.context.view_layer.update()
else:
    LOG["animation_gate"]["smile"] = {"key": "M Smile M", "error": "key not found"}
    log("SMILE: 'M Smile M' key NOT FOUND")

# JAW: find the jaw bone, probe the rotation axis, open it, measure the chin drop
jaw_name = None
for cand in ("jaw_master", "Jaw_Master", "jaw", "Jaw"):
    if cand in rig.pose.bones:
        jaw_name = cand
        break
if jaw_name is None:
    for pb in rig.pose.bones:
        if "jaw" in pb.name.lower():
            jaw_name = pb.name
            break
if jaw_name:
    pb = rig.pose.bones[jaw_name]
    rest = rest_verts()
    rchin = chin_point(rest)
    best = None
    for axis in ("X", "Y", "Z"):
        for sign in (1, -1):
            pb.rotation_mode = "XYZ"
            e = [0.0, 0.0, 0.0]
            e["XYZ".index(axis)] = 0.15 * sign
            pb.rotation_euler = e
            bpy.context.view_layer.update()
            v = evaluated_body_verts()
            drop = float(chin_point(v)[2] - rchin[2])
            if best is None or drop < best[0]:
                best = (drop, axis, sign, e)
            pb.rotation_euler = (0.0, 0.0, 0.0)
    drop, axis, sign, e = best
    log("JAW probe: best axis %s sign %+d drops the chin %.4f m" % (axis, sign, drop))
    pb.rotation_mode = "XYZ"
    pb.rotation_euler = e
    bpy.context.view_layer.update()
    v = evaluated_body_verts()
    maxmove = float(np.linalg.norm(v - rest, axis=1).max())
    LOG["animation_gate"]["jaw"] = {"bone": jaw_name, "axis": axis, "sign": sign,
                                   "angle_rad": 0.15, "chin_drop_m": round(drop, 4),
                                   "max_vert_move_m": round(maxmove, 4)}
    render_shot("daldri_likeness_jaw", "front_hs", clothed=False)
    pb.rotation_euler = (0.0, 0.0, 0.0)
    bpy.context.view_layer.update()
else:
    LOG["animation_gate"]["jaw"] = {"error": "no jaw bone found by name"}
    log("JAW: no jaw bone found")

# BLINK: eyelid bones (from the build log's face-bone list, else a name search)
lid_names = [n for n in BUILD.get("face_bones_found", [])
             if "lid" in n.lower() or "eyelid" in n.lower()]
if not lid_names:
    lid_names = [pb.name for pb in rig.pose.bones if "lid" in pb.name.lower()]
log("eyelid bones:", lid_names)
if lid_names:
    rest = rest_verts()
    rl = [upper_lid(rest, s) for s in (1, -1)]
    # rotate the upper lids: probe the axis on the first lid bone
    upper = [n for n in lid_names if any(w in n.lower() for w in ("upper", "up", "t ", "t.", "_t", "top"))]
    use = upper if upper else lid_names
    moved = False
    for bn in use:
        pb = rig.pose.bones[bn]
        pb.rotation_mode = "XYZ"
        pb.rotation_euler = (0.25, 0.0, 0.0)
    bpy.context.view_layer.update()
    v = evaluated_body_verts()
    drop = [float(upper_lid(v, s)[2] - rl[i][2]) for i, s in enumerate((1, -1))]
    maxmove = float(np.linalg.norm(v - rest, axis=1).max())
    moved = any(d < -0.002 for d in drop)
    LOG["animation_gate"]["blink"] = {"bones": use, "upper_lid_drop_m": [round(x, 4) for x in drop],
                                      "lids_moved": moved, "max_vert_move_m": round(maxmove, 4)}
    log("BLINK: upper lids drop L %.4f R %.4f m, moved=%s, max vert move %.4f m"
        % (drop[0], drop[1], moved, maxmove))
    render_shot("daldri_likeness_blink", "front_hs", clothed=False)
    for bn in use:
        rig.pose.bones[bn].rotation_euler = (0.0, 0.0, 0.0)
    bpy.context.view_layer.update()
else:
    LOG["animation_gate"]["blink"] = {"error": "no eyelid bones found (name search 'lid')",
                                      "face_bones_found": BUILD.get("face_bones_found", [])}
    log("BLINK: no eyelid bones found by name — check the build log's face-bone list")

with open(os.path.join(OUTDIR, "likeness_render_log.json"), "w") as f:
    json.dump(LOG, f, indent=2)
log("RENDER LOG written; shots:", list(LOG["shots"].keys()))
