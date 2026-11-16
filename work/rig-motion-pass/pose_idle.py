#!/usr/bin/env python3
"""Rig-motion pass (Job 2): relaxed arms + AUTHORED idle, own rig only.

Runs inside Blender 5.2 background. Opens a STAGED WORKING COPY (never an
original), finds that file's own armature(s), poses the arms down from
whatever rest pose the file has, and keys a 48-frame looping idle
(49th frame duplicates frame 1 for a closed loop):
  breathing (chest/spine) + hip sway/bob + opposite arm swing +
  forearm/hand follow + head sway/gaze + blink + expression shapekeys
  where the file actually has those bones/keys.

Nothing is invented: every bone/key the script touches is logged, and
every bone/part with no route in this file is logged under
"still_needs_authored_motion". No other character's rig is ever loaded.
No commercial file, no Mixamo clip. Motion here is AUTHORED (sine idle),
not a claimed mocap retarget. Existing CMU walk retargets for
Adri/Jessy/Kiriko live in walk-fix-2026-11-03/ and are NOT re-claimed here.

Usage (from run_rigmotion.sh, one Blender job at a time):
  blender -b -t 2 <working_copy.blend> --python pose_idle.py -- \
    --char adri --out <char>_rigmotion.blend --outdir <char-dir> \
    --res 384 --samples 24
Renders: relaxed_arms.png (frame 1, full body), idle.png (frame 17,
full body), expression.png (frame 33, head close-up), motion frames
f0001..f0048 (full body) -> assembled by run_rigmotion.sh with ffmpeg.
Bright plain white background, sun light, Cycles CPU only.
"""
import argparse, json, math, os, sys

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
ap = argparse.ArgumentParser()
ap.add_argument("--char", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--outdir", required=True)
ap.add_argument("--res", type=int, default=384)
ap.add_argument("--samples", type=int, default=24)
args = ap.parse_args(argv)

os.makedirs(args.outdir, exist_ok=True)
log = {"char": args.char, "armatures": [], "chosen_armature": None,
       "arm_bones_changed": [], "arm_direction_test": [],
       "bones_keyed": {}, "shapekeys_keyed": {},
       "still_needs_authored_motion": [], "actions_before": [],
       "wiggle_bones": "not-attempted", "loop_check": None,
       "renders": [], "notes": []}
scene = bpy.context.scene
scene.render.fps = 24
log["actions_before"] = [a.name for a in bpy.data.actions]

# --- Wiggle Bones: report availability only; do not bake in this pass.
try:
    bpy.ops.preferences.addon_enable(module="wiggle_bones")
    log["wiggle_bones"] = "addon enabled (not applied: idle is a short authored loop; wiggle bake is a separate tuned pass for jiggle bones, see report)"
except Exception as e:
    log["wiggle_bones"] = "addon not enabled in this session: %s (idle still keyed; wiggle is optional)" % e

# --- Armatures in THIS file only.
arms = [o for o in bpy.data.objects if o.type == "ARMATURE"]
for a in arms:
    log["armatures"].append({"name": a.name, "bones": len(a.pose.bones)})
if not arms:
    log["notes"].append("NO ARMATURE IN FILE - cannot pose; recorded, not faked")
    json.dump(log, open(os.path.join(args.outdir, "rigmotion_log.json"), "w"), indent=1)
    print("RIGMOTION_NO_ARMATURE")
    sys.exit(2)
# Drive armature = most pose bones (Qhala: qhala_rig 1463 vs metarig 774).
arm = max(arms, key=lambda o: len(o.pose.bones))
log["chosen_armature"] = {"name": arm.name, "bones": len(arm.pose.bones)}
if len(arms) > 1:
    log["notes"].append("Multiple armatures present; drive = largest. "
                        "If proof shows the mesh does not follow, the other "
                        "armature is the drive rig and must be re-run - see report.")
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode="POSE")
pb = arm.pose.bones
names = set(pb.keys())

def find(cands):
    """First candidate bone name present (exact), else None."""
    for c in cands:
        if c in names:
            return c
    return None

def find_all(substrs):
    out = []
    for n in names:
        ln = n.lower()
        if "(drv)" in ln:
            continue
        if any(s in ln for s in substrs):
            out.append(n)
    return sorted(out)

# FK mode for Rigify-style rigs (IK_FK custom props), as in prior walk work.
for b in pb:
    if "IK_FK" in b.keys():
        try:
            b["IK_FK"] = 1.0
        except Exception:
            pass

# --- Relaxed arms, measured, not assumed.
# Primary: Rigify FK upper_arm_fk.L/R. Fallbacks: generic upper_arm/shoulder.
L = ".L"; R = ".R"
upper = {}
for side in (L, R):
    upper[side] = find([f"upper_arm_fk{side}", f"upper_arm{side}",
                        f"shoulder{side}", f"arm{side}", f"UpperArm{side}"])
    # Pond-style names use .L/.R too; Daz-style uses _L/_R - try those last.
    if not upper[side]:
        sfx = "_L" if side == L else "_R"
        upper[side] = find([f"upper_arm{sfx}", f"shoulder{sfx}", f"arm{sfx}"])
fore = {}
for side in (L, R):
    fore[side] = find([f"forearm_fk{side}", f"forearm{side}", f"ForeArm{side}"])
    if not fore[side]:
        sfx = "_L" if side == L else "_R"
        fore[side] = find([f"forearm{sfx}", f"ForeArm{sfx}"])
hand = {}
for side in (L, R):
    hand[side] = find([f"hand_fk{side}", f"hand{side}"])
    if not hand[side]:
        sfx = "_L" if side == L else "_R"
        hand[side] = find([f"hand{sfx}"])

def arm_dir(bone_name):
    b = pb[bone_name]
    bpy.context.view_layer.update()
    h = arm.matrix_world @ b.head
    t = arm.matrix_world @ b.tail
    v = (t - h)
    if v.length:
        v.normalize()
    return tuple(round(x, 3) for x in v)

def set_rot(bone_name, euler):
    b = pb[bone_name]
    b.rotation_mode = "XYZ"
    b.rotation_euler = euler
    return b

# Adaptive sign test on Z (Rigify rest arms are horizontal; Z ~ +/-1.2
# drops them in prior Adri/Jessy work, +/-0.6 in prior Kiriko work).
# Try both signs, keep the one whose upper-arm direction points most down.
base_z = {}
for side in (L, R):
    bn = upper[side]
    if not bn:
        log["still_needs_authored_motion"].append(
            f"upper arm {side}: no upper_arm/shoulder bone found in this rig")
        continue
    rest = arm_dir(bn)
    best = None
    for cand in (1.2, -1.2, 0.6, -0.6):
        set_rot(bn, (0, 0, cand))
        d = arm_dir(bn)
        score = -d[2]  # most downward = largest score
        if best is None or score > best[0]:
            best = (score, cand, d)
    set_rot(bn, (0, 0, best[1]))
    base_z[side] = best[1]
    log["arm_direction_test"].append(
        {"bone": bn, "rest_dir": rest, "chosen_z": best[1],
         "final_dir": best[2]})
    log["arm_bones_changed"].append(
        {"bone": bn, "role": "upper arm relaxed", "rotation_z": best[1]})
for side in (L, R):
    if fore[side]:
        set_rot(fore[side], (0.30, 0, 0))
        log["arm_bones_changed"].append(
            {"bone": fore[side], "role": "forearm slight bend", "rotation_x": 0.30})
    else:
        log["still_needs_authored_motion"].append(
            f"forearm {side}: no forearm bone found")
    if hand[side]:
        set_rot(hand[side], (0.05, 0, 0))
        log["arm_bones_changed"].append(
            {"bone": hand[side], "role": "hand relaxed", "rotation_x": 0.05})

# --- Other body bones (only if present in THIS rig).
chest = find(["chest", "spine_fk.002", "spine.002", "torso"])
spine = find(["spine_fk", "spine", "torso"])
neck = find(["neck"])
head = find(["head"])
hips = find(["hips"])
pect = [find(["pectoral.L"]), find(["pectoral.R"])]
thigh = {s: find([f"thigh_fk{s}", f"thigh{s}"]) for s in (L, R)}
shin = {s: find([f"shin_fk{s}", f"shin{s}"]) for s in (L, R)}
eyeballs = find_all(["eyeball", "eye_master", "eye_track"])
# Narrow eyeball list: exclude eyelid/brow/eyelash bones.
eyeballs = [n for n in eyeballs
            if "lid" not in n.lower() and "brow" not in n.lower()
            and "lash" not in n.lower()]
if not eyeballs:
    log["still_needs_authored_motion"].append(
        "gaze: no eyeball bone found (blink/expression via shapekeys only, if present)")
for label, bn in [("chest", chest), ("spine", spine), ("neck", neck),
                  ("head", head), ("hips", hips)]:
    if not bn:
        log["still_needs_authored_motion"].append(f"{label}: no bone found")

def key_bone(bn, frame, rot=None, loc=None):
    if bn is None or bn not in pb:
        return False
    b = pb[bn]
    b.rotation_mode = "XYZ"
    if rot is not None:
        b.rotation_euler = rot
        b.keyframe_insert(data_path="rotation_euler", frame=frame)
    if loc is not None:
        b.location = loc
        b.keyframe_insert(data_path="location", frame=frame)
    return True

# --- AUTHORED idle action, 49 frames (49 == 1, closed loop).
act = bpy.data.actions.new(name="RIGMOTION_idle_48")
if not arm.animation_data:
    arm.animation_data_create()
arm.animation_data.action = act
keyed = {}
def note(cat, bn):
    if bn:
        keyed.setdefault(cat, []).append(bn)

N = 48
for f in range(1, N + 2):
    ph = 2 * math.pi * (f - 1) / N
    breath = 0.03 * math.sin(ph)
    sway = 0.10 * math.sin(ph)
    # Breathing + upper body.
    if key_bone(chest, f, rot=(breath, 0, 0.01 * math.sin(ph))):
        note("breathing/upper-body", chest)
    if spine and spine != chest:
        if key_bone(spine, f, rot=(0.015 * math.sin(ph), 0, 0)):
            note("breathing/upper-body", spine)
    if key_bone(neck, f, rot=(0.01 * math.sin(ph + 0.5), 0, 0)):
        note("breathing/upper-body", neck)
    if key_bone(head, f, rot=(0.02 * math.sin(ph + 0.5), 0.02 * math.cos(ph), 0)):
        note("head sway/gaze-bone", head)
    # Hip sway + bob (small; feet stay planted, this is not a walk).
    if hips:
        if key_bone(hips, f, loc=(0.012 * math.sin(ph), 0.008 * math.sin(ph), 0)):
            note("hip sway/bob", hips)
    # Arms: opposite swing, forearms/hands follow with lag.
    for side, sgn in ((L, 1), (R, -1)):
        if upper[side]:
            z = base_z.get(side, 0)
            if key_bone(upper[side], f, rot=(sgn * sway, 0, z)):
                note("arm swing (opposite)", upper[side])
        if fore[side]:
            if key_bone(fore[side], f,
                        rot=(0.30 + 0.06 * math.sin(ph + 0.6) * sgn, 0, 0)):
                note("forearm follow", fore[side])
        if hand[side]:
            if key_bone(hand[side], f, rot=(0.05 + 0.04 * math.sin(ph + 0.9) * sgn, 0, 0)):
                note("hand follow", hand[side])
    # Pectoral lag (secondary motion, clamped).
    for bn in pect:
        if bn and key_bone(bn, f, rot=(max(-0.08, min(0.08, -0.05 * math.sin(ph - 0.4))), 0, 0)):
            note("pectoral lag (secondary)", bn)
    # Legs: sway only, tiny, so feet do not slide.
    for side, sgn in ((L, 1), (R, -1)):
        if thigh[side] and key_bone(thigh[side], f, rot=(0.02 * math.sin(ph) * sgn, 0, 0)):
            note("leg sway only (not a walk)", thigh[side])
        if shin[side] and key_bone(shin[side], f, rot=(-0.02 * math.sin(ph) * sgn, 0, 0)):
            note("leg sway only (not a walk)", shin[side])
    # Gaze bones (small, both eyes together).
    for bn in eyeballs:
        if key_bone(bn, f, rot=(0.03 * math.sin(ph + 0.3), 0.06 * math.cos(ph), 0)):
            note("gaze (eyeball bones)", bn)
for cat, lst in keyed.items():
    log["bones_keyed"][cat] = sorted(set(lst))

# --- Shapekeys: blink + expression, only where the file has them.
def find_keys(mesh):
    if not mesh.data.shape_keys:
        return {}
    out = {}
    for kb in mesh.data.shape_keys.key_blocks:
        ln = kb.name.lower()
        if "blink" in ln or ("lid" in ln and "close" in ln) or "eyeclose" in ln or "eye_close" in ln:
            out.setdefault("blink", []).append(kb.name)
        elif "smile" in ln or "grin" in ln or ("mouth" in ln and "smile" in ln):
            out.setdefault("smile", []).append(kb.name)
        elif "jaw" in ln and "open" in ln:
            out.setdefault("jawOpen", []).append(kb.name)
        elif "brow" in ln and ("up" in ln or "raise" in ln):
            out.setdefault("browUp", []).append(kb.name)
    return out

sk_log = {}
for mesh in [o for o in bpy.data.objects if o.type == "MESH"]:
    found = find_keys(mesh)
    if not found:
        continue
    sk_log[mesh.name] = found
    if not mesh.data.shape_keys.animation_data:
        mesh.data.shape_keys.animation_data_create()
    # Keyframe via the key blocks themselves.
    for kb in mesh.data.shape_keys.key_blocks:
        kind = None
        for k, v in found.items():
            if kb.name in v:
                kind = k
        if kind is None:
            continue
        for f in range(1, N + 2):
            val = 0.0
            if kind == "blink":
                # ONE blink event per 48-frame (2 s) loop, profile MEASURED
                # from tracked eyeBlinkLeft/Right (see BLINK-MAP.md):
                # close ~0.05 s (frames 11->12), open ~0.13 s (frames
                # 12->16), total ~0.21 s vs measured median 0.167 s
                # (IQR 0.133-0.333 s). LOOP-RATE LIMIT, stated plainly:
                # a repeating 2 s loop blinks 30/min, above the measured
                # 16 events/min pooled rate — the loop format cannot hold
                # a 2.17 s median interval. The game driver (non-looping,
                # idle-life.js createBlinkDriver) uses the true measured
                # intervals; this template uses the measured closure
                # PROFILE only. Prior version blinked twice per loop
                # (60/min); this halves that toward measured.
                blink_keys = {11: 0.0, 12: 1.0, 13: 0.67, 14: 0.33,
                              15: 0.1, 16: 0.0}
                val = blink_keys.get(f, 0.0)
            elif kind == "smile":
                # Ramp 20->32 to 0.6, hold to 40, back to 0 at 49 (= frame 1).
                if 20 <= f <= 32:
                    val = 0.6 * (f - 20) / 12.0
                elif 33 <= f <= 40:
                    val = 0.6
                elif 41 <= f <= 48:
                    val = 0.6 * (49 - f) / 8.0
            elif kind == "jawOpen":
                if 24 <= f <= 40:
                    val = 0.25
            elif kind == "browUp":
                if 28 <= f <= 40:
                    val = 0.4
            kb.value = val
            try:
                kb.keyframe_insert(data_path="value", frame=f)
            except Exception:
                pass
log["shapekeys_keyed"] = sk_log
if not sk_log:
    log["still_needs_authored_motion"].append(
        "face shapekeys: no blink/smile/jaw/brow key found in any mesh - "
        "face motion then depends on face bones only (see bones_keyed); "
        "if neither exists, face is STILL in this pass and needs authored morphs")
# Fingers: report honestly, do not fake.
fingers = find_all(["finger", "thumb", "index", "middle", "ring", "pinky"])
if not fingers:
    log["still_needs_authored_motion"].append(
        "fingers: no finger/thumb bone found by name in this rig - fingers STILL")
else:
    log["notes"].append("finger bones present (not keyed in this idle pass): %s"
                        % fingers[:20])

scene.frame_start = 1
scene.frame_end = N + 1

# Loop check: frame 1 vs frame 49 rotations for keyed bones.
def pose_snapshot(frame):
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    out = {}
    for bn in set(sum(keyed.values(), [])):
        if bn in pb:
            out[bn] = tuple(round(x, 4) for x in pb[bn].rotation_euler)
    return out
p1 = pose_snapshot(1)
p49 = pose_snapshot(N + 1)
diffs = []
for bn in p1:
    if bn in p49:
        diffs.append(max(abs(p1[bn][i] - p49[bn][i]) for i in range(3)))
log["loop_check"] = {"max_frame1_vs_frame49_rot_diff": max(diffs) if diffs else None,
                     "bones_compared": len(diffs)}

bpy.ops.object.mode_set(mode="OBJECT")
bpy.ops.wm.save_as_mainfile(filepath=args.out)
log["output_blend"] = args.out

# --- Bright plain render setup (Cycles CPU only).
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
sun_data = bpy.data.lights.new("RIG_SUN", "SUN")
sun_data.energy = 3.0
sun = bpy.data.objects.new("RIG_SUN", sun_data)
scene.collection.objects.link(sun)
sun.rotation_euler = (0.6, 0.2, 0.5)

meshes = [o for o in bpy.data.objects if o.type == "MESH"]
if not meshes:
    log["notes"].append("NO MESHES - no render possible")
    json.dump(log, open(os.path.join(args.outdir, "rigmotion_log.json"), "w"), indent=1)
    print("RIGMOTION_NO_MESH")
    sys.exit(2)
# Combined world bbox.
all_vs = []
for o in meshes:
    mw = o.matrix_world
    all_vs += [mw @ Vector(c) for c in o.bound_box]
minv = Vector((min(v.x for v in all_vs), min(v.y for v in all_vs), min(v.z for v in all_vs)))
maxv = Vector((max(v.x for v in all_vs), max(v.y for v in all_vs), max(v.z for v in all_vs)))
center = (minv + maxv) / 2
height = maxv.z - minv.z
# Head centre: head bone if present, else top 15% of bbox.
head_pos = None
if head and head in pb:
    bpy.context.view_layer.update()
    head_pos = arm.matrix_world @ pb[head].head
if head_pos is None:
    head_pos = Vector((center.x, center.y, maxv.z - 0.15 * height))

def make_cam(name, loc, target):
    cd = bpy.data.cameras.new(name)
    cd.lens = 50
    co = bpy.data.objects.new(name, cd)
    scene.collection.objects.link(co)
    co.location = loc
    co.rotation_euler = (target - loc).to_track_quat("-Z", "Y").to_euler()
    return co

dist = max(height * 1.6, 0.5)
body_cam = make_cam("RIG_BODY_CAM",
                    Vector((center.x, center.y - dist, center.z + height * 0.05)),
                    center)
head_cam = make_cam("RIG_HEAD_CAM",
                    Vector((head_pos.x, head_pos.y - max(height * 0.45, 0.3),
                            head_pos.z + 0.02)),
                    head_pos)
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = args.samples
scene.cycles.use_denoising = True
scene.render.resolution_x = args.res
scene.render.resolution_y = args.res
scene.render.image_settings.file_format = "PNG"

def render_to(cam, frame, path):
    scene.camera = cam
    scene.frame_set(frame)
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    log["renders"].append(path)
    print("RENDERED", path, flush=True)

render_to(body_cam, 1, os.path.join(args.outdir, "relaxed_arms.png"))
render_to(body_cam, 17, os.path.join(args.outdir, "idle.png"))
render_to(head_cam, 33, os.path.join(args.outdir, "expression.png"))
frame_dir = os.path.join(args.outdir, "motion_frames")
os.makedirs(frame_dir, exist_ok=True)
scene.camera = body_cam
for f in range(1, N + 1):
    scene.frame_set(f)
    scene.render.filepath = os.path.join(frame_dir, "f%04d.png" % f)
    bpy.ops.render.render(write_still=True)
    print("RENDERED_FRAME", f, flush=True)
log["motion_frames_dir"] = frame_dir
json.dump(log, open(os.path.join(args.outdir, "rigmotion_log.json"), "w"), indent=1)
print("RIGMOTION_DONE", args.char)
