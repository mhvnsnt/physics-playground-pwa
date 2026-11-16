#!/usr/bin/env python3
"""Fix pass for the still-life stand-in renders.

Problems found in the first render (checked visually, frames f0024 front
and f0036 back):
1. Arms read as a T-pose: upper-arm Z was keyed at +/-0.9, which puts the
   arms horizontal. Fix: scale upper-arm Z keyframes to +/-0.25 so the
   arms hang down at the sides with a slight outward angle.
2. Background was the original scene environment (garden), not plain
   white: the source world node tree was not a plain Background node.
   Fix: build a brand-new white world and assign it.
3. Character rendered tiny: the old camera distance used the full mesh
   bbox (inflated by tail/hair/extras). Fix: frame from armature bones
   (head top to ankle bottom) instead.

Opens the SAVED blend (action already keyed), edits only the arm Z
f-curves, re-does world + cameras, re-renders front + back + one head
close-up still. Qhala remains a REFERENCE STAND-IN ONLY, not the
stills' character.
"""
import json, os
import bpy
from mathutils import Vector

OUTDIR = os.path.expanduser("~/workspace/still-life-work/qhala_standin")
log = {"fix": "arm Z 0.9 -> 0.25, new white world, bone-based framing",
       "arm_bones_scaled": [], "renders": []}
scene = bpy.context.scene
scene.render.fps = 24

for ob in list(bpy.data.objects):
    if ob.type == "GREASEPENCIL":
        ob.hide_render = True
        ob.hide_viewport = True

arms = [o for o in bpy.data.objects if o.type == "ARMATURE"]
arm = max(arms, key=lambda o: len(o.pose.bones))
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode="POSE")
pb = arm.pose.bones

# --- 1. Scale upper-arm Z keyframes in the keyed action.
act = None
if arm.animation_data and arm.animation_data.action:
    act = arm.animation_data.action
if act is None:
    for a in bpy.data.actions:
        if "STILLLIFE" in a.name:
            act = a; break
if act is not None:
    for fc in act.fcurves:
        if "rotation_euler" in fc.data_path and fc.array_index == 2:
            bn = fc.data_path.split('"')[1] if '"' in fc.data_path else ""
            if "upper_arm" in bn.lower():
                for kp in fc.keyframe_points:
                    kp.co.y *= (0.25 / 0.9)
                    kp.handle_left.y *= (0.25 / 0.9)
                    kp.handle_right.y *= (0.25 / 0.9)
                log["arm_bones_scaled"].append(bn)
    log["action"] = act.name
else:
    log["action"] = "NOT FOUND - arms not fixed, aborting render would fake it"
    json.dump(log, open(os.path.join(OUTDIR, "fix_log.json"), "w"), indent=1)
    print("FIX_NO_ACTION"); raise SystemExit(2)

# --- 2. Brand-new white world.
world = bpy.data.worlds.new("STILL_WHITE_WORLD")
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs[0].default_value = (1, 1, 1, 1)
bg.inputs[1].default_value = 1.2
scene.world = world

# --- 3. Bone-based framing: head top to ankle bottom.
bpy.context.view_layer.update()
def bone_world(name_subs):
    for n in pb:
        ln = n.name.lower()
        if any(s in ln for s in name_subs) and "ik" not in ln and "mch" not in ln:
            return arm.matrix_world @ n.head
    return None

head_top = None
for n in pb:
    if n.name.lower() in ("head",) or n.name.lower().endswith("head"):
        head_top = arm.matrix_world @ n.head
        break
ankle = bone_world(["ankle", "foot"])
hips_pos = bone_world(["hips", "pelvis"])
if head_top is None or ankle is None:
    print("FIX_NO_BONES"); raise SystemExit(2)
height = head_top.z - ankle.z
center = Vector(((head_top.x + ankle.x) / 2, (head_top.y + ankle.y) / 2,
                 (head_top.z + ankle.z) / 2))
log["framing"] = {"height": round(height, 3),
                  "center": [round(c, 3) for c in center]}

# Remove old render cameras (keep everything else).
for ob in list(bpy.data.objects):
    if ob.type == "CAMERA":
        bpy.data.objects.remove(ob, do_unlink=True)

def make_cam(name, loc, target):
    cd = bpy.data.cameras.new(name); cd.lens = 50
    co = bpy.data.objects.new(name, cd)
    scene.collection.objects.link(co); co.location = loc
    co.rotation_euler = (target - loc).to_track_quat("-Z", "Y").to_euler()
    return co

dist = max(height * 1.15, 0.5)
front_cam = make_cam("FIX_FRONT_CAM",
                     Vector((center.x, center.y - dist, center.z + height * 0.05)),
                     center)
back_cam = make_cam("FIX_BACK_CAM",
                    Vector((center.x, center.y + dist, center.z + height * 0.05)),
                    center)
head_cam = make_cam("FIX_HEAD_CAM",
                    Vector((head_top.x, head_top.y - max(height * 0.45, 0.35),
                            head_top.z + 0.02)), head_top)
log["camera_distance"] = round(dist, 3)

bpy.ops.object.mode_set(mode="OBJECT")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUTDIR, "qhala_stilllife_fixed.blend"))

scene.render.engine = "CYCLES"; scene.cycles.device = "CPU"
scene.cycles.samples = 24; scene.cycles.use_denoising = True
scene.render.resolution_x = 384; scene.render.resolution_y = 384
scene.render.image_settings.file_format = "PNG"
scene.frame_start = 1; scene.frame_end = 73

def render_set(cam, subdir):
    d = os.path.join(OUTDIR, subdir); os.makedirs(d, exist_ok=True)
    scene.camera = cam
    for f in range(1, 73):
        scene.frame_set(f)
        scene.render.filepath = os.path.join(d, "f%04d.png" % f)
        bpy.ops.render.render(write_still=True)
        print("RENDERED", subdir, f, flush=True)
    return d

render_set(front_cam, "front_frames2")
render_set(back_cam, "back_frames2")
scene.camera = head_cam
scene.frame_set(24)
scene.render.filepath = os.path.join(OUTDIR, "expression_f0024.png")
bpy.ops.render.render(write_still=True)
log["renders"].append("expression_f0024.png")
json.dump(log, open(os.path.join(OUTDIR, "fix_log.json"), "w"), indent=1)
print("FIX_DONE")
