"""Adri face-keys PROBE — driver trap check + framing + timing.

Opens the WORKING COPY (never the original, never saves) and answers:
  1. What drives Adri's face keys? (driver expressions + variable targets)
  2. Does setting the RIG property move the face? (route A)
  3. Does muting the drivers + setting values directly move the face? (route B)
  4. Does the face ACTUALLY change in a rendered frame? (3 probe PNGs)
  5. How fast is one Eevee frame? (timing for the full 146-key cycle)

Usage (only when the Blender lock is FREE and no Blender is running):
  blender --background --python probe_adri_face.py
Writes probe/probe_report.json + probe/probe_neutral.png, probe_smile.png,
probe_jaw.png into ~/workspace/adri-face-keys/.
"""
import bpy, os, sys, json, math, time
from mathutils import Vector

WORK = "/home/hatch/workspace/adri-face-keys/adri_face_keys.blend"
OUTDIR = "/home/hatch/workspace/adri-face-keys/probe"
os.makedirs(OUTDIR, exist_ok=True)
BLENDER = "/home/hatch/workspace/blender/blender-5.2.0-linux-x64/blender"

SAMPLE_KEYS = ["facs_bs_MouthSmileLeft_div2", "facs_cbs_JawOpen_div2",
               "facs_bs_BrowInnerUpLeft_div2"]
FACE_MESHES = ["Adri Mesh", "Pastie", "Eyelashes", "Dress", "Necklace"]
CLOTHES_HIDE = ["Dress", "Bottom", "Pastie"]

report = {"working_copy": WORK, "sample_keys": SAMPLE_KEYS}

bpy.ops.wm.open_mainfile(filepath=WORK)
scene = bpy.context.scene
scene.frame_set(1)

# --- inventory ---
report["objects"] = [{"name": o.name, "type": o.type} for o in bpy.data.objects]
print("OBJECTS:", [(o["name"], o["type"]) for o in report["objects"]])
rig = bpy.data.objects.get("Adri Rig")
report["rig_found"] = rig is not None
if rig is None:
    raise RuntimeError("Adri Rig not found")
# rig custom properties (Diffeomorphic stores morph values here)
rig_props = [k for k in rig.keys() if not k.startswith("_")]
report["rig_custom_prop_count"] = len(rig_props)
report["rig_custom_props_sample"] = rig_props[:20]
report["rig_has_sample_key_props"] = {k: (k in rig) for k in SAMPLE_KEYS}
print("RIG custom props:", len(rig_props), "sample keys present:",
      report["rig_has_sample_key_props"])

# --- driver inspection on each sample key, each mesh carrying it ---
def driver_info(mesh_name, key_name):
    obj = bpy.data.objects.get(mesh_name)
    if obj is None or obj.type != "MESH" or not obj.data.shape_keys:
        return None
    kb = obj.data.shape_keys.key_blocks.get(key_name)
    if kb is None:
        return None
    drv = kb.driver
    if drv is None:
        return {"mesh": mesh_name, "key": key_name, "driver": None}
    info = {"mesh": mesh_name, "key": key_name, "driver": True,
            "expression": drv.expression, "muted": drv.mute,
            "variables": []}
    for v in drv.variables:
        for t in v.targets:
            info["variables"].append({
                "var": v.name, "type": t.id_type if hasattr(t, "id_type") else "?",
                "id": t.id.name if t.id else None,
                "data_path": t.data_path})
    return info

report["drivers"] = {}
for k in SAMPLE_KEYS:
    report["drivers"][k] = [driver_info(m, k) for m in FACE_MESHES]
    for d in report["drivers"][k]:
        print("DRIVER", d)

# --- hide_render drivers on clothing (do plain hides work?) ---
report["clothes_hide_drivers"] = {}
for name in CLOTHES_HIDE:
    o = bpy.data.objects.get(name)
    if o is None:
        report["clothes_hide_drivers"][name] = "MISSING"
        continue
    drv = o.driver_find("hide_render") if hasattr(o, "driver_find") else None
    report["clothes_hide_drivers"][name] = ("DRIVER" if drv else "none")
    print("CLOTHES", name, "hide_render driver:", report["clothes_hide_drivers"][name])

# --- helpers that must never render ---
hidden = []
for o in bpy.data.objects:
    if o.name.startswith(("WGT-", "Gear Icon", "Hair Icon")) or o.name in (
            "BézierCircle", "metarig"):
        o.hide_render = True
        hidden.append(o.name)
report["helpers_hidden"] = hidden

# hide clothes (plain hide; probe verifies from evaluated depsgraph below)
for name in CLOTHES_HIDE:
    o = bpy.data.objects.get(name)
    if o is not None:
        o.hide_render = True

# --- face geometry: facing direction + face center from bones ---
def bone_world_pos(bone_name):
    pb = rig.pose.bones.get(bone_name)
    if pb is None:
        return None
    return rig.matrix_world @ pb.head

eye_l = bone_world_pos("eye.L")
eye_r = bone_world_pos("eye.R")
ear_l = bone_world_pos("ear.L")
ear_r = bone_world_pos("ear.R")
chin = bone_world_pos("chin") or bone_world_pos("belowJaw")
head_bone = bone_world_pos("head") or bone_world_pos("DEF-head")
report["bone_positions"] = {
    "eye.L": list(eye_l) if eye_l else None,
    "eye.R": list(eye_r) if eye_r else None,
    "ear.L": list(ear_l) if ear_l else None,
    "ear.R": list(ear_r) if ear_r else None,
    "chin": list(chin) if chin else None,
    "head": list(head_bone) if head_bone else None}
print("BONES", report["bone_positions"])
if eye_l is None or eye_r is None:
    raise RuntimeError("eye bones not found — cannot aim the face camera")
eye_mid = (eye_l + eye_r) / 2.0
if ear_l is not None and ear_r is not None:
    ear_mid = (ear_l + ear_r) / 2.0
    forward = eye_mid - ear_mid
    forward.z = 0.0
    forward.normalize()
else:
    forward = Vector((0.0, -1.0, 0.0))
face_center = eye_mid.copy()
if chin is not None:
    face_center = (eye_mid + chin) / 2.0
report["face_center"] = list(face_center)
report["facing"] = list(forward)
print("FACE CENTER", tuple(face_center), "FACING", tuple(forward))

# --- displacement measurement helper ---
def neutral_coords(mesh_name):
    obj = bpy.data.objects[mesh_name]
    deps = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(deps)
    me = ev.to_mesh()
    coords = [ev.matrix_world @ v.co for v in me.vertices]
    ev.to_mesh_clear()
    return coords

def max_displacement(mesh_name, base_coords):
    obj = bpy.data.objects[mesh_name]
    deps = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(deps)
    me = ev.to_mesh()
    mx = 0.0
    tot = 0.0
    for i, v in enumerate(me.vertices):
        d = (ev.matrix_world @ v.co - base_coords[i]).length
        tot += d
        if d > mx:
            mx = d
    ev.to_mesh_clear()
    return mx, tot / max(1, len(base_coords))

def evaluated_key_value(mesh_name, key_name):
    obj = bpy.data.objects[mesh_name]
    deps = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(deps)
    kb = ev.data.shape_keys.key_blocks.get(key_name)
    return kb.value if kb else None

body = bpy.data.objects["Adri Mesh"]
base = neutral_coords("Adri Mesh")
report["mesh_verts"] = len(base)
print("NEUTRAL coords captured:", len(base), "verts")

# --- ROUTE A: drive via rig custom property (if it exists) ---
report["route_a"] = {}
for k in SAMPLE_KEYS:
    if k not in rig:
        report["route_a"][k] = {"applies": False, "reason": "no rig prop"}
        print("ROUTE A", k, "— no rig prop, skip")
        continue
    rig[k] = 1.0
    bpy.context.view_layer.update()
    ev_val = evaluated_key_value("Adri Mesh", k)
    mx, mean = max_displacement("Adri Mesh", base)
    report["route_a"][k] = {"applies": True, "rig_prop_set": 1.0,
                            "evaluated_key_value": ev_val,
                            "max_disp_m": mx, "mean_disp_m": mean}
    print("ROUTE A", k, "evaluated value:", ev_val, "max disp (m):", round(mx, 5))
    rig[k] = 0.0
    bpy.context.view_layer.update()

# --- ROUTE B: mute drivers on ALL meshes carrying the key, set value directly ---
report["route_b"] = {}
muted = []  # (obj, key) muted — restored at the end (we never save anyway)
for k in SAMPLE_KEYS:
    for m in FACE_MESHES:
        obj = bpy.data.objects.get(m)
        if obj is None or obj.type != "MESH" or not obj.data.shape_keys:
            continue
        kb = obj.data.shape_keys.key_blocks.get(k)
        if kb is None:
            continue
        if kb.driver is not None and not kb.driver.mute:
            kb.driver.mute = True
            muted.append((m, k))
        kb.value = 1.0
    bpy.context.view_layer.update()
    ev_val = evaluated_key_value("Adri Mesh", k)
    mx, mean = max_displacement("Adri Mesh", base)
    report["route_b"][k] = {"evaluated_key_value": ev_val,
                            "max_disp_m": mx, "mean_disp_m": mean,
                            "meshes_muted": [m for m, kk in muted if kk == k]}
    print("ROUTE B", k, "evaluated value:", ev_val, "max disp (m):", round(mx, 5))
    # reset values (drivers stay muted for the renders below)
    for m in FACE_MESHES:
        obj = bpy.data.objects.get(m)
        if obj is None or obj.type != "MESH" or not obj.data.shape_keys:
            continue
        kb = obj.data.shape_keys.key_blocks.get(k)
        if kb is not None:
            kb.value = 0.0
    bpy.context.view_layer.update()

# --- render setup: Eevee first, Cycles fallback if Eevee cannot run headless ---
def setup_engine_eevee():
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    try:
        scene.eevee.taa_render_samples = 32
    except Exception as e:
        print("eevee samples set failed:", e)

def setup_engine_cycles(samples=32):
    scene.render.engine = "CYCLES"
    scene.cycles.samples = samples
    scene.cycles.device = "CPU"
    scene.cycles.use_denoising = True
    try:
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception as e:
        print("denoiser set failed:", e)

setup_engine_eevee()
report["engine_tried_first"] = "BLENDER_EEVEE_NEXT"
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

# key + fill area lights, aimed at the face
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

key_loc = face_center + forward * 0.5 + Vector((0.35, 0.0, 0.35))
fill_loc = face_center + forward * 0.45 + Vector((-0.4, 0.0, 0.1))
add_area_light("FaceKeyLight", key_loc, face_center, 900.0)
add_area_light("FaceFillLight", fill_loc, face_center, 400.0)
print("LIGHTS added")

# camera: face close-up, ~0.7 m out along the facing direction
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
report["camera_location"] = list(cam.location)
report["camera_target"] = list(face_center)
print("CAMERA", tuple(cam.location), "target", tuple(face_center))

# verify clothes really hidden in the EVALUATED depsgraph
deps = bpy.context.evaluated_depsgraph_get()
for name in CLOTHES_HIDE:
    o = bpy.data.objects.get(name)
    if o is not None:
        print("EVALUATED hide", name, o.evaluated_get(deps).hide_render)

def set_key_all_meshes(key_name, value):
    for m in FACE_MESHES:
        obj = bpy.data.objects.get(m)
        if obj is None or obj.type != "MESH" or not obj.data.shape_keys:
            continue
        kb = obj.data.shape_keys.key_blocks.get(key_name)
        if kb is not None:
            kb.value = value

def zero_all_sample_keys():
    for k in SAMPLE_KEYS:
        set_key_all_meshes(k, 0.0)
    bpy.context.view_layer.update()

# --- probe renders (route B values, drivers muted) ---
timings = {}
for label, key_name in (("neutral", None),
                        ("smile", "facs_bs_MouthSmileLeft_div2"),
                        ("jaw", "facs_cbs_JawOpen_div2")):
    zero_all_sample_keys()
    if key_name:
        set_key_all_meshes(key_name, 1.0)
        bpy.context.view_layer.update()
    scene.frame_set(1)
    outpath = os.path.join(OUTDIR, "probe_%s.png" % label)
    scene.render.filepath = outpath
    t0 = time.time()
    try:
        bpy.ops.render.render(write_still=True)
    except Exception as e:
        print("EEVEE RENDER FAILED:", e)
        setup_engine_cycles(32)
        report["engine_fallback"] = "CYCLES 32 samples (Eevee failed headless)"
        print("FALLING BACK TO CYCLES")
        bpy.ops.render.render(write_still=True)
    dt = time.time() - t0
    timings[label] = {"seconds": round(dt, 2),
                      "exists": os.path.exists(outpath),
                      "bytes": os.path.getsize(outpath) if os.path.exists(outpath) else 0}
    print("PROBE RENDER", label, "->", outpath, "%.1fs" % dt, timings[label])
report["probe_render_timings"] = timings
zero_all_sample_keys()

with open(os.path.join(OUTDIR, "probe_report.json"), "w") as f:
    json.dump(report, f, indent=2)
print("PROBE REPORT written")
print(json.dumps({"route_a": report["route_a"], "route_b": report["route_b"],
                  "timings": timings}, indent=1))
