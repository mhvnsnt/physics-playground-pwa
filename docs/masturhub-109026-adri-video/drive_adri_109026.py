"""Phase 3 — Adri does MasturHub 109026, full length, with the Toybox prop.

Face driving reuses the PROVEN face-tongue proof (proof_drive_adri.py):
shape keys facs_* with div2 rule, lowerJaw bone eulerX 0.35*jawOpen,
eye.L/eye.R eulerZ 0.5*(lookL-lookR). Source blend is opened read-only and
NEVER saved back; this script saves only its own working blend.
Prop: DoggyDong_phone.glb, driven frame by frame from object_track.csv
(tip anchor + angle + out-of-plane tilt from foreshortening).

Usage (inside Blender):
  blender -b --python drive_adri_109026.py -- --start 155 --end 178 --samples 16 --tag test
Full run: --start 155 --end 2780 --samples 32 --tag full  (chunk by frame
existence; render writes PNGs, ffmpeg assembles the mp4 outside Blender).

Calibration (verify on the first test frames, adjust PX_M if wrong):
  Proof camera: 50 mm, 0.65 m from the face, 720x720.
  Analytic: view height at 0.65 m ~ 0.47 m -> 1 px ~ 0.00065 m (PX_M).
  Prop: length 0.257 m, local long axis = Y; tip = max-Y end.
Limits (stated, not hidden): head is static in this pass (the clip's head
motion is small selfie drift; face CSVs carry the expression); hands are
not driven in the test chunk (mostly out of frame in segment C); no depth
channel exists, so prop depth comes only from foreshortening (tilt).
"""
import bpy, csv, json, math, os, sys
from mathutils import Vector, Quaternion

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(name, default):
    for i, a in enumerate(argv):
        if a == name and i + 1 < len(argv):
            return argv[i + 1]
    return default

START = int(arg("--start", 155)); END = int(arg("--end", 178))
SAMPLES = int(arg("--samples", 16)); TAG = arg("--tag", "test")
WORK = "/home/hatch/workspace/masturhub-109026-adri-video"
SRC_BLEND = "/home/hatch/workspace/real-model-demo-v2/_adri/Adrii_v5.2.blend"
FOLDER = "/home/hatch/workspace/video-mocap/masturhub-109026"
PROP_GLB = "/home/hatch/workspace/gap-fill-work/stage/blender-exports/DoggyDong_phone.glb"
MESH_NAME = "Adri Mesh"; RIG_NAME = "Adri Rig"
PX_M = 0.00065  # metres per video pixel at the mouth depth (calibration, see header)
PROP_LEN = 0.257

KEYS = {
    "jawOpen": ["facs_cbs_JawOpen_div2"],
    "mouthPucker": ["facs_bs_MouthPucker_div2"],
    "browInnerUp": ["facs_bs_BrowInnerUpLeft_div2", "facs_bs_BrowInnerUpRight_div2"],
    "browOuterUpLeft": ["facs_BrowOuterUpLeft"],
    "browOuterUpRight": ["facs_BrowOuterUpRight"],
    "mouthSmileLeft": ["facs_bs_MouthSmileLeft_div2"],
    "mouthSmileRight": ["facs_bs_MouthSmileRight_div2"],
    "eyeBlinkLeft": ["facs_cbs_EyeBlinkLeft_div2"],
    "eyeBlinkRight": ["facs_cbs_EyeBlinkRight_div2"],
}
ALL_KEYS = sorted({k for v in KEYS.values() for k in v})
def key_value(kn, ark):
    return min(2.0, 2.0 * ark) if kn.endswith("_div2") else ark

def read_csv(name):
    with open(os.path.join(FOLDER, name), newline="") as fh:
        return {int(r["frame"]): r for r in csv.DictReader(fh)}

bs = read_csv("vface_blendshapes.csv")
obj = read_csv("object_track.csv")
pose = read_csv("vpose.csv")

bpy.ops.wm.open_mainfile(filepath=SRC_BLEND)
ob = bpy.data.objects[MESH_NAME]
rig = bpy.data.objects.get(RIG_NAME)
sk = ob.data.shape_keys
keys = {k.name: k for k in sk.key_blocks}
missing = [k for k in ALL_KEYS if k not in keys]
print("DRIVE missing keys:", missing)
if rig is not None and rig.animation_data is not None:
    print("DRIVE rig pre-existing action:",
          rig.animation_data.action.name if rig.animation_data.action else None)
    rig.animation_data.action = None
if rig is not None:
    for b in rig.pose.bones:
        b.location = (0, 0, 0)
        b.rotation_quaternion = (1, 0, 0, 0)
        b.rotation_euler = (0, 0, 0)
        b.scale = (1, 1, 1)
if sk.animation_data and sk.animation_data.drivers:
    targets = {f'key_blocks["{n}"].value' for n in ALL_KEYS if n in keys}
    for dr in list(sk.animation_data.drivers):
        if dr.data_path in targets:
            sk.animation_data.drivers.remove(dr)
    print("DRIVE drivers removed for driven keys")

# --- scene: bright plain world, sun, proof-style face camera ---
scene = bpy.context.scene
world = scene.world or (bpy.data.worlds[0] if bpy.data.worlds else None)
world.use_nodes = True
nt = world.node_tree
for n in list(nt.nodes):
    nt.nodes.remove(n)
bg = nt.nodes.new("ShaderNodeBackground")
bg.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
bg.inputs["Strength"].default_value = 1.0
out = nt.nodes.new("ShaderNodeOutputWorld")
nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
head_pos = rig.matrix_world @ rig.pose.bones["head"].head if rig and "head" in rig.pose.bones else Vector((0, 0, 1.6))
def shape_disp(keyname):
    basis = sk.key_blocks["Basis"]; kb = sk.key_blocks[keyname]
    return [kb.data[i].co - basis.data[i].co for i in range(len(ob.data.vertices))]
d = shape_disp("facs_bs_MouthPucker_div2")
moved = [ob.data.vertices[i].co for i, v in enumerate(d) if v.length > 0.01]
lip_mean = Vector((sum(v.x for v in moved)/len(moved), sum(v.y for v in moved)/len(moved),
                   sum(v.z for v in moved)/len(moved)))
lip_world = ob.matrix_world @ lip_mean
front = lip_world - head_pos; front.z = 0.0
front = front.normalized() if front.length > 1e-6 else Vector((0, -1, 0))
print("SETUP head_pos:", tuple(round(c, 4) for c in head_pos),
      "lip_world:", tuple(round(c, 4) for c in lip_world), "front:", tuple(round(c, 3) for c in front))
cam_data = bpy.data.cameras.new("Cam109026"); cam_data.lens = 50.0
cam = bpy.data.objects.new("Cam109026", cam_data)
scene.collection.objects.link(cam)
cam.location = (head_pos + Vector((0, 0, 0.025))) + front * 0.65
face_centre = head_pos + Vector((0, 0, 0.025))
cam.rotation_euler = (face_centre - cam.location).to_track_quat("-Z", "Y").to_euler()
scene.camera = cam
sun = bpy.data.lights.new("Sun109026", "SUN"); sun.energy = 3.0
so = bpy.data.objects.new("Sun109026", sun); scene.collection.objects.link(so)
so.rotation_euler = (0.6, 0.2, 0.5)
for o in bpy.data.objects:
    if o.name.startswith("WGT-") or o.name.startswith("GZM_"):
        o.hide_render = True
# Head-only render memory reductions (proof render_prep): hide clothing
# meshes from the render; strip subsurf; downscale packed images >1024.
for name in ("Bottom", "Bottom.001", "Bra", "Dress", "Top", "Pantie"):
    o = bpy.data.objects.get(name)
    if o is not None:
        o.hide_render = True
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = SAMPLES
scene.cycles.use_denoising = True
scene.cycles.denoiser = "OPENIMAGEDENOISE"
scene.render.resolution_x = 720; scene.render.resolution_y = 720
scene.render.resolution_percentage = 100
scene.render.film_transparent = False
scene.render.image_settings.file_format = "PNG"
scene.render.fps = 30
scene.frame_start = 1
scene.frame_end = END - START + 1

# --- prop import + measure local tip/base ---
bpy.ops.import_scene.gltf(filepath=PROP_GLB)
prop = None
for o in bpy.context.selected_objects:
    if o.type == "MESH":
        prop = o; break
assert prop is not None, "prop import found no mesh"
# local tip = max-Y vertex, base = min-Y vertex (long axis = Y)
import numpy as np
vs = np.array([prop.matrix_world @ Vector(c) for c in prop.bound_box])
# use object-local bbox instead (matrix_world includes placement)
lb = [Vector(c) for c in prop.bound_box]
tip_local = max(lb, key=lambda v: v.y); base_local = min(lb, key=lambda v: v.y)
print("PROP", prop.name, "tip_local:", tuple(round(c, 3) for c in tip_local),
      "base_local:", tuple(round(c, 3) for c in base_local))
prop.rotation_mode = "QUATERNION"

# mouth anchor in video px (per-frame from vpose, fallback: median)
def mouth_px(f):
    r = pose.get(f)
    if r and r["detected"] == "1" and r["l_mouth_x"] and r["r_mouth_x"]:
        return ((float(r["l_mouth_x"]) + float(r["r_mouth_x"])) / 2 * 1280,
                (float(r["l_mouth_y"]) + float(r["r_mouth_y"])) / 2 * 720)
    return None
# reference mouth px: median over the chunk
mxs, mys = [], []
for f in range(START, END + 1):
    m = mouth_px(f)
    if m: mxs.append(m[0]); mys.append(m[1])
ref_mouth = (float(np.median(mxs)), float(np.median(mys))) if mxs else (640, 360)
print("REF mouth px:", ref_mouth)

# camera basis: world X = image right, world Z = image up (proof setup)
# track angle a (deg, image x-right, y-down) -> world dir (cos a, 0, -sin a)
# view direction (camera -> face) ~ -front
view_dir = -front

last_prop_pose = None
for vf in range(START, END + 1):
    sf = vf - START + 1
    scene.frame_set(sf)
    row = bs.get(vf)
    for k in ALL_KEYS:
        if k in keys:
            keys[k].value = 0.0
    if row and row["detected"] == "1":
        for ch, kns in KEYS.items():
            v = row.get(ch)
            if v in (None, ""):
                continue
            for kn in kns:
                if kn in keys:
                    keys[kn].value = key_value(kn, float(v))
    for kn in ALL_KEYS:
        if kn in keys:
            keys[kn].keyframe_insert("value", frame=sf)
    if rig is not None:
        jaw_v = float(row["jawOpen"]) if row and row.get("jawOpen") else 0.0
        rig.pose.bones["lowerJaw"].rotation_euler = (0.35 * jaw_v, 0, 0)
        rig.pose.bones["lowerJaw"].keyframe_insert("rotation_euler", frame=sf)
        def look(ch):
            return float(row[ch]) if row and row.get(ch) else 0.0
        look_l = max(look("eyeLookOutLeft"), look("eyeLookInRight"))
        look_r = max(look("eyeLookInLeft"), look("eyeLookOutRight"))
        rz = 0.5 * (look_l - look_r)
        for bn in ("eye.L", "eye.R"):
            rig.pose.bones[bn].rotation_euler = (0, 0, rz)
            rig.pose.bones[bn].keyframe_insert("rotation_euler", frame=sf)
    # --- prop ---
    orow = obj.get(vf)
    if orow and orow["visible"] == "1":
        mx, my = mouth_px(vf) or ref_mouth
        # tip target: lip anchor + tracked tip-mouth offset (px -> m)
        dx = (float(orow["tip_x"]) - mx) * PX_M
        dy = (float(orow["tip_y"]) - my) * PX_M
        # image x -> world X; image y (down) -> world -Z
        tip_target = lip_world + Vector((dx, 0, -dy))
        a = math.radians(float(orow["angle_deg"]))
        dir_world = Vector((math.cos(a), 0, -math.sin(a)))
        # out-of-plane tilt from foreshortening
        apparent = float(orow["length_px"]) * PX_M
        ratio = min(1.0, apparent / PROP_LEN)
        tilt = math.acos(max(-1.0, min(1.0, ratio)))
        # tilt about the in-plane perpendicular axis (view x dir_world)
        perp = view_dir.cross(dir_world)
        if perp.length < 1e-6:
            perp = Vector((1, 0, 0))
        perp.normalize()
        q_align = Vector((0, 1, 0)).rotation_difference(dir_world)
        q_tilt = Quaternion(perp, tilt)
        q = q_tilt @ q_align
        loc = tip_target - (q @ tip_local)
        prop.location = loc
        prop.rotation_quaternion = q
        last_prop_pose = (loc.copy(), q.copy())
    elif last_prop_pose is not None:
        # occlusion gap: hold last good pose, never invent motion
        prop.location, prop.rotation_quaternion = last_prop_pose
    prop.keyframe_insert("location", frame=sf)
    prop.keyframe_insert("rotation_quaternion", frame=sf)

os.makedirs(os.path.join(WORK, "frames"), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(WORK, f"adri_109026_{TAG}.blend"))
print(f"DRIVE_DONE tag={TAG} frames {START}-{END} saved",
      os.path.join(WORK, f"adri_109026_{TAG}.blend"))
