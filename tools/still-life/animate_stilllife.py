#!/usr/bin/env python3
"""Still-life animation: bring two still photos to life on Qhala (REFERENCE STAND-IN).

Opens a WORKING COPY of qhala_face.blend (never the original), keys one
72-frame looping authored animation (73rd frame duplicates frame 1):
breathing, torso rock, head sway + gaze, blinks, tongue curl/extend on
Qhala's real tongue chain, arm sway, finger flex, hip sway.
Renders front view + back view, bright plain background, Cycles CPU.
Qhala is NOT the character in the stills (no horned pink demon model
exists in the collection); she is a pose/motion reference stand-in only.
"""
import json, math, os, sys
import bpy
from mathutils import Vector

OUTDIR = os.path.expanduser("~/workspace/still-life-work/qhala_standin")
os.makedirs(OUTDIR, exist_ok=True)
log = {"standin": "Qhala (reference only, NOT the stills' character)",
       "bones_keyed": {}, "still": [], "renders": []}
scene = bpy.context.scene
scene.render.fps = 24

# Hide grease-pencil objects in memory only (they force a GPU context
# and abort headless Cycles with the libEGL error).
for ob in list(bpy.data.objects):
    if ob.type == "GREASEPENCIL":
        ob.hide_render = True
        ob.hide_viewport = True

arms = [o for o in bpy.data.objects if o.type == "ARMATURE"]
if not arms:
    print("STILLLIFE_NO_ARMATURE"); sys.exit(2)
arm = max(arms, key=lambda o: len(o.pose.bones))
log["armature"] = {"name": arm.name, "bones": len(arm.pose.bones)}
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode="POSE")
pb = arm.pose.bones
names = set(pb.keys())

def find(cands):
    for c in cands:
        if c in names:
            return c
    return None

def find_all(substrs):
    return sorted(n for n in names
                  if not "(drv)" in n.lower()
                  and any(s in n.lower() for s in substrs))

for b in pb:
    if "IK_FK" in b.keys():
        try: b["IK_FK"] = 1.0
        except Exception: pass

chest = find(["chest", "spine_fk.002", "spine.002", "torso"])
spine = find(["spine_fk", "spine", "torso"])
neck = find(["neck"])
head = find(["head"])
hips = find(["hips"])
jaw = find(["jaw", "jaw_master", "Jaw"])
upper = {s: find([f"upper_arm_fk{s}", f"upper_arm{s}"]) for s in (".L", ".R")}
fore = {s: find([f"forearm_fk{s}", f"forearm{s}"]) for s in (".L", ".R")}
hand = {s: find([f"hand_fk{s}", f"hand{s}"]) for s in (".L", ".R")}
eyeballs = [n for n in find_all(["eyeball", "eye_master"])
            if "lid" not in n.lower() and "brow" not in n.lower()
            and "lash" not in n.lower()]
# Tongue chain: DEF layer preferred, base->tip order by number.
tongue = sorted([n for n in find_all(["tongue"])
                 if "ik" not in n.lower() and "mch" not in n.lower()
                 and "hook" not in n.lower() and "socket" not in n.lower()],
                key=lambda n: (0 if n.startswith("DEF") else 1, n))
fingers = find_all(["finger", "thumb", "index", "middle", "ring", "pinky"])
log["tongue_bones"] = tongue[:20]
log["finger_bones_found"] = len(fingers)
for label, bn in [("chest", chest), ("spine", spine), ("neck", neck),
                  ("head", head), ("hips", hips), ("jaw", jaw)]:
    if not bn:
        log["still"].append(f"{label}: no bone found")

def key_bone(bn, frame, rot=None, loc=None):
    if bn is None or bn not in pb:
        return False
    b = pb[bn]; b.rotation_mode = "XYZ"
    if rot is not None:
        b.rotation_euler = rot
        b.keyframe_insert(data_path="rotation_euler", frame=frame)
    if loc is not None:
        b.location = loc
        b.keyframe_insert(data_path="location", frame=frame)
    return True

act = bpy.data.actions.new(name="STILLLIFE_loop_72")
if not arm.animation_data:
    arm.animation_data_create()
arm.animation_data.action = act
keyed = {}
def note(cat, bn):
    if bn: keyed.setdefault(cat, []).append(bn)

N = 72
# Base pose: torso pitched forward (bent toward camera, Still B family),
# head raised back up toward camera, arms out/down (Still A family).
BASE = {"chest": (0.35, 0, 0), "spine": (0.15, 0, 0), "neck": (-0.15, 0, 0),
        "head": (-0.25, 0, 0), "jaw": (0.35, 0, 0)}
for f in range(1, N + 2):
    ph = 2 * math.pi * (f - 1) / N
    breath = 0.03 * math.sin(ph)
    sway = 0.08 * math.sin(ph)
    # Torso: forward pitch + breathing rock.
    if key_bone(chest, f, rot=(BASE["chest"][0] + breath, 0, 0.02 * math.sin(ph))):
        note("breathing/torso", chest)
    if spine and spine != chest:
        if key_bone(spine, f, rot=(BASE["spine"][0] + 0.015 * math.sin(ph), 0, 0)):
            note("breathing/torso", spine)
    if key_bone(neck, f, rot=(BASE["neck"][0] + 0.01 * math.sin(ph + 0.5), 0, 0)):
        note("head/neck", neck)
    # Head: up toward camera + slow sway + glance.
    if key_bone(head, f, rot=(BASE["head"][0] + 0.03 * math.sin(ph + 0.5),
                              0.05 * math.cos(ph), 0.03 * math.sin(ph))):
        note("head/neck", head)
    # Jaw held open (tongue-out mouth) with slight open/close.
    if jaw and key_bone(jaw, f, rot=(BASE["jaw"][0] + 0.05 * math.sin(ph + 0.3), 0, 0)):
        note("jaw", jaw)
    # Hips: rock side to side.
    if hips and key_bone(hips, f, loc=(0.015 * math.sin(ph), 0.01 * math.sin(ph), 0)):
        note("hip sway", hips)
    # Arms out/down with sway; forearms/hands follow.
    for side, sgn in ((".L", 1), (".R", -1)):
        if upper[side] and key_bone(upper[side], f, rot=(sgn * sway, 0, sgn * 0.9)):
            note("arm sway", upper[side])
        if fore[side] and key_bone(fore[side], f, rot=(0.30 + 0.05 * math.sin(ph + 0.6) * sgn, 0, 0)):
            note("forearm follow", fore[side])
        if hand[side] and key_bone(hand[side], f, rot=(0.05 + 0.04 * math.sin(ph + 0.9) * sgn, 0, 0)):
            note("hand follow", hand[side])
    # Tongue: progressive curl — tip moves more than base; extend/retract
    # oscillation so the tongue visibly curls, flicks and re-extends.
    for i, bn in enumerate(tongue):
        w = (i + 1) / max(1, len(tongue))
        if key_bone(bn, f, rot=(0.12 * w * math.sin(ph + 0.4) + 0.10 * w, 0.05 * w * math.cos(ph), 0)):
            note("tongue chain", bn)
    # Gaze.
    for bn in eyeballs:
        if key_bone(bn, f, rot=(0.03 * math.sin(ph + 0.3), 0.07 * math.cos(ph), 0)):
            note("gaze", bn)
    # Fingers: gentle flex/spread oscillation.
    for bn in fingers:
        if key_bone(bn, f, rot=(0.08 * math.sin(ph + 0.7), 0, 0)):
            note("finger flex", bn)
for cat, lst in keyed.items():
    log["bones_keyed"][cat] = sorted(set(lst))
if not fingers:
    log["still"].append("fingers: no finger/thumb bone found by name - fingers STILL")
if not tongue:
    log["still"].append("tongue: no tongue chain found - tongue STILL (mouth/jaw only)")

# Blinks via shapekeys where present.
for mesh in [o for o in bpy.data.objects if o.type == "MESH"]:
    if not mesh.data.shape_keys:
        continue
    if not mesh.data.shape_keys.animation_data:
        mesh.data.shape_keys.animation_data_create()
    for kb in mesh.data.shape_keys.key_blocks:
        ln = kb.name.lower()
        if "blink" in ln or "eyeclose" in ln or "eye_close" in ln or ("lid" in ln and "close" in ln):
            for f in range(1, N + 2):
                kb.value = 1.0 if f in (20, 56) else (0.5 if f in (19, 21, 55, 57) else 0.0)
                try: kb.keyframe_insert(data_path="value", frame=f)
                except Exception: pass
            log.setdefault("shapekeys_keyed", []).append(kb.name)

scene.frame_start = 1
scene.frame_end = N + 1
bpy.ops.object.mode_set(mode="OBJECT")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUTDIR, "qhala_stilllife.blend"))

# Bright plain render setup, Cycles CPU only.
for ob in list(bpy.data.objects):
    if ob.type == "LIGHT":
        bpy.data.objects.remove(ob, do_unlink=True)
for img in bpy.data.images:
    try:
        if img.size[0] > 1024 or img.size[1] > 1024:
            img.scale(min(1024, img.size[0]), min(1024, img.size[1]))
    except Exception:
        pass
world = bpy.data.worlds["World"]
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs[0].default_value = (1, 1, 1, 1)
bg.inputs[1].default_value = 1.2
sun_data = bpy.data.lights.new("STILL_SUN", "SUN"); sun_data.energy = 3.0
sun = bpy.data.objects.new("STILL_SUN", sun_data)
scene.collection.objects.link(sun); sun.rotation_euler = (0.6, 0.2, 0.5)

meshes = [o for o in bpy.data.objects if o.type == "MESH"]
all_vs = []
for o in meshes:
    mw = o.matrix_world
    all_vs += [mw @ Vector(c) for c in o.bound_box]
minv = Vector((min(v.x for v in all_vs), min(v.y for v in all_vs), min(v.z for v in all_vs)))
maxv = Vector((max(v.x for v in all_vs), max(v.y for v in all_vs), max(v.z for v in all_vs)))
center = (minv + maxv) / 2; height = maxv.z - minv.z

def make_cam(name, loc, target):
    cd = bpy.data.cameras.new(name); cd.lens = 50
    co = bpy.data.objects.new(name, cd)
    scene.collection.objects.link(co); co.location = loc
    co.rotation_euler = (target - loc).to_track_quat("-Z", "Y").to_euler()
    return co

dist = max(height * 1.6, 0.5)
front_cam = make_cam("STILL_FRONT_CAM",
                     Vector((center.x, center.y - dist, center.z + height * 0.05)), center)
back_cam = make_cam("STILL_BACK_CAM",
                    Vector((center.x, center.y + dist, center.z + height * 0.05)), center)
scene.render.engine = "CYCLES"; scene.cycles.device = "CPU"
scene.cycles.samples = 24; scene.cycles.use_denoising = True
scene.render.resolution_x = 384; scene.render.resolution_y = 384
scene.render.image_settings.file_format = "PNG"

def render_set(cam, subdir):
    d = os.path.join(OUTDIR, subdir); os.makedirs(d, exist_ok=True)
    scene.camera = cam
    for f in range(1, N + 1):
        scene.frame_set(f)
        scene.render.filepath = os.path.join(d, "f%04d.png" % f)
        bpy.ops.render.render(write_still=True)
        print("RENDERED", subdir, f, flush=True)
    return d

render_set(front_cam, "front_frames")
render_set(back_cam, "back_frames")
# Key stills from the video frames.
import shutil
for src, dst in [("front_frames/f0001.png", "front_f0001.png"),
                 ("front_frames/f0024.png", "front_f0024.png"),
                 ("front_frames/f0048.png", "front_f0048.png"),
                 ("back_frames/f0001.png", "back_f0001.png"),
                 ("back_frames/f0036.png", "back_f0036.png")]:
    p = os.path.join(OUTDIR, src)
    if os.path.exists(p):
        shutil.copy(p, os.path.join(OUTDIR, dst)); log["renders"].append(dst)
json.dump(log, open(os.path.join(OUTDIR, "stilllife_log.json"), "w"), indent=1)
print("STILLLIFE_DONE")
