"""Finish the Mae re-shoot after the full shoot OOM-killed at f0059.
Renders ONLY the elbow (9f) + hand (12f) segments, continuing the frame
numbering (elbow f0060-68, hand f0069-80). Same camera math, framing gate,
holds, and follower support as shoot_proof_kneefix.py; the walk (48f) +
knee (12f) frames are already on disk.
Usage: blender -b --factory-startup -noaudio --python shoot_finish.py -- \
    <MODEL> <TOOLS_BLEND> <TOOLS_JSON> <HANDS_GLB> <OUT_DIR> <START_IDX>
"""
import bpy, json, sys, os, math, time
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

argv = sys.argv[sys.argv.index("--") + 1:]
MODEL, TOOLS_BLEND, TOOLS_JSON, HANDS_GLB, OUT_DIR, START_IDX = argv[0], argv[1], argv[2], argv[3], argv[4], int(argv[5])
os.makedirs(OUT_DIR, exist_ok=True)
FR = os.path.join(OUT_DIR, "frames")
os.makedirs(FR, exist_ok=True)
tools = json.load(open(TOOLS_JSON))
sys.path.insert(0, "/home/hatch/workspace/_owner-fixes-20261117/stream-b")  # v2: current v1.3.4 toolkit
from corrective_toolkit import corrective_keys as ck
W, H, FPS = 1280, 720, 24
ENGINE = "workbench"
T0 = time.time()
GATES = {"engine": ENGINE, "resolution": [W, H], "fps": FPS, "removed_helpers": [], "framing": {}}


def log(msg):
    print("FINISH-SHOOT [%s] %s (%.0fs)" % (MODEL, msg, time.time() - T0), flush=True)


def setup_render():
    s = bpy.context.scene
    s.render.resolution_x = W
    s.render.resolution_y = H
    s.render.resolution_percentage = 100
    s.render.image_settings.file_format = "PNG"
    s.render.film_transparent = False
    w = bpy.data.worlds.new("ProofGrey")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.45, 0.45, 0.48, 1.0)
    w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
    s.world = w
    s.render.engine = "BLENDER_WORKBENCH"
    s.display.shading.light = 'STUDIO'
    s.display.shading.color_type = 'TEXTURE'
    return s


def clean_frame_gate():
    removed = []
    for ob in list(bpy.data.objects):
        if ob.type != 'MESH':
            continue
        name = ob.name
        if (name.startswith("cs_") or name.startswith("Icosphere")) \
                and not any(m.type == 'ARMATURE' for m in ob.modifiers):
            bpy.data.objects.remove(ob, do_unlink=True)
            removed.append(name)
        elif len(ob.data.vertices) > 100000:
            bpy.data.objects.remove(ob, do_unlink=True)
            removed.append(name + " (>100k hair/strand)")
    GATES["removed_helpers"].extend(removed)
    if removed:
        log("clean-frame gate removed: %s" % removed)
    return removed


def add_lights():
    bpy.ops.object.light_add(type='SUN', location=(2, -3, 5))
    sun = bpy.context.active_object
    sun.data.energy = 3.0
    sun.rotation_euler = (math.radians(50), 0, math.radians(30))
    bpy.ops.object.light_add(type='AREA', location=(-2, 2, 3))
    a = bpy.context.active_object
    a.data.energy = 400
    a.data.shape = 'DISK'
    a.data.size = 2.0
    bpy.ops.object.light_add(type='AREA', location=(2, 2, 2))
    r = bpy.context.active_object
    r.data.energy = 200
    r.data.shape = 'DISK'
    r.data.size = 1.5


def aim_camera(cam, target):
    d = target - cam.location
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


def frame_camera(target, dist, side=1.0, front=False, profile=False):
    ys = 1.0 if front else -1.0
    if profile:
        loc = (target.x + side * dist * 0.95, target.y + dist * 0.1, target.z + dist * 0.25)
    else:
        loc = (target.x + side * dist * 0.7, target.y + ys * dist * 0.7, target.z + dist * 0.25)
    bpy.ops.object.camera_add(location=loc)
    cam = bpy.context.active_object
    aim_camera(cam, target)
    bpy.context.scene.camera = cam
    return cam


def framing_gate(cam, target, points, tag, dist0):
    scene = bpy.context.scene
    dist = dist0
    for it in range(15):
        bpy.context.view_layer.update()
        worst = 0.0
        ok = True
        for p in points:
            v = world_to_camera_view(scene, cam, p)
            m = max(0.06 - v.x, v.x - 0.94, 0.06 - v.y, v.y - 0.94, -v.z)
            worst = max(worst, m)
            if m > 0:
                ok = False
        if ok:
            break
        direction = (cam.location - target)
        direction.normalize()
        dist *= 1.15
        cam.location = target + direction * dist
        aim_camera(cam, target)
    GATES["framing"][tag] = {"dist_start": round(dist0, 3), "dist_final": round(dist, 3),
                             "iterations": it + 1, "worst_margin_overflow": round(worst, 4), "pass": ok}
    log("framing gate %s: dist %.2f -> %.2f in %d iters, pass=%s" % (tag, dist0, dist, it + 1, ok))
    return dist


def armature_bbox(arm):
    pts = []
    for b in arm.data.bones:
        pts.append(arm.matrix_world @ b.head_local)
        pts.append(arm.matrix_world @ b.tail_local)
    xs = [p.x for p in pts]; ys = [p.y for p in pts]; zs = [p.z for p in pts]
    return Vector(((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, (min(zs) + max(zs)) / 2)), max(zs) - min(zs)


def render_frame(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


scene = setup_render()
seg = [("walk", 0, 48), ("knee bent (fans+keys live)", 48, 12)]
idx = START_IDX

# ---------- ELBOW (tools blend) ----------
bpy.ops.wm.open_mainfile(filepath=TOOLS_BLEND)
scene = setup_render()
clean_frame_gate()
add_lights()
_fans = json.load(open(os.path.join(os.path.dirname(TOOLS_JSON), "%s-fans.json" % MODEL)))
_fan_arm = _fans.get("armature", "")
arm = next((o for o in bpy.data.objects if o.type == 'ARMATURE' and o.name == _fan_arm), None)
if arm is None:
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
jname, angles = "elbow", [0, 45, 90]
j = tools["joints"].get(jname, {})
if j.get("status") != "done":
    log("skip elbow: %s" % j.get("status"))
else:
    child, axis, sign = j["child"], j.get("bend_axis", "X"), j["bend_sign"]
    follower = j.get("follower")
    fb = j.get("full_bend", 90)
    angs = angles + ([fb] if fb not in angles else [])
    pivot_w = arm.matrix_world @ arm.pose.bones[child].head
    cam = frame_camera(pivot_w, dist=1.3, side=(1.0 if pivot_w.x >= 0 else -1.0), front=True, profile=False)
    chain = [child]
    pb0 = arm.pose.bones[child]
    chain += [c.name for c in pb0.children]
    if pb0.parent is not None:
        chain.append(pb0.parent.name)
    if follower and follower in arm.pose.bones:
        chain.append(follower)
        fb0 = arm.pose.bones[follower]
        chain += [c.name for c in fb0.children]

    def chain_points():
        fp = []
        for bname in chain:
            if bname in arm.pose.bones:
                fp.append(arm.matrix_world @ arm.pose.bones[bname].head)
                fp.append(arm.matrix_world @ arm.pose.bones[bname].tail)
        return fp
    fit_pts = chain_points()
    _bones = [child] + ([follower] if follower else [])
    _saved = ck._snapshot_pose(arm, _bones)
    for _b in _bones:
        _pb = arm.pose.bones[_b]
        _pb.rotation_mode = "XYZ"
        _rot = [0.0, 0.0, 0.0]
        _rot["XYZ".index(axis)] = math.radians(sign * fb)
        _pb.rotation_euler = tuple(_rot)
    ck._update()
    fit_pts += chain_points()
    ck._restore_pose(arm, _saved)
    for dx in (-0.25, 0.25):
        for dy in (-0.25, 0.25):
            for dz in (-0.25, 0.25):
                fit_pts.append(pivot_w + Vector((dx, dy, dz)))
    framing_gate(cam, pivot_w, fit_pts, jname, 1.3)
    holds = 3
    for a in angs:
        saved = ck._snapshot_pose(arm, _bones)
        for _b in _bones:
            pb = arm.pose.bones[_b]
            pb.rotation_mode = "XYZ"
            rot = [0.0, 0.0, 0.0]
            rot["XYZ".index(axis)] = math.radians(sign * a)
            pb.rotation_euler = tuple(rot)
        ck._update()
        for _ in range(holds):
            render_frame(os.path.join(FR, "f%04d.png" % idx))
            idx += 1
        ck._restore_pose(arm, saved)
    seg.append(("%s bent (fans+keys live)" % jname, idx - len(angs) * holds, len(angs) * holds))
    log("%s done: %d frames" % (jname, len(angs) * holds))
bpy.ops.wm.read_factory_settings(use_empty=True)

# ---------- HAND (hook take) ----------
if HANDS_GLB != "NONE":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = setup_render()
    bpy.ops.import_scene.gltf(filepath=HANDS_GLB)
    clean_frame_gate()
    add_lights()
    _fan_arm3 = _fans.get("armature", "")
    arm = next((o for o in bpy.data.objects if o.type == 'ARMATURE' and o.name == _fan_arm3), None)
    if arm is None:
        arm = max((o for o in bpy.data.objects if o.type == 'ARMATURE'), key=lambda o: len(o.data.bones))
    acts = [a for a in bpy.data.actions if "hook_hands" in a.name]
    if not acts:
        acts = list(bpy.data.actions)
    act = acts[0]
    if arm.animation_data is None:
        arm.animation_data_create()
    arm.animation_data.action = act
    f_start, f_end = int(act.frame_range[0]), int(act.frame_range[1])
    hand_bone = None
    for cand in ("DEF-hand.R", "rHand", "hand.fk.R", "hand.r", "c_hand.r"):
        if cand in arm.data.bones:
            hand_bone = arm.data.bones[cand]
            break
    if hand_bone is None:
        for b in arm.data.bones:
            n = b.name.lower()
            if "hand" in n and "handle" not in n and not any(f in n for f in ("thumb", "index", "middle", "ring", "pinky")):
                hand_bone = b
                break
    if hand_bone is not None:
        hp = arm.matrix_world @ hand_bone.head_local
    else:
        _, h = armature_bbox(arm)
        hp = Vector((0.3, 0.0, h * 0.75))
    cam = frame_camera(hp, dist=0.45, side=(1.0 if hp.x >= 0 else -1.0), front=True)
    cam_off = (cam.location - hp) if hand_bone is not None else None
    n_hand = 12
    for k in range(n_hand):
        f = f_start + (f_end - f_start) * k // max(1, n_hand - 1)
        bpy.context.scene.frame_set(f)
        bpy.context.view_layer.update()
        if cam_off is not None:
            php = arm.matrix_world @ arm.pose.bones[hand_bone.name].head
            cam.location = php + cam_off
            d = php - cam.location
            cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
        render_frame(os.path.join(FR, "f%04d.png" % idx))
        idx += 1
    seg.append(("hand hook-take", idx - n_hand, n_hand))
    log("hand done: %d frames" % n_hand)
print("FINISH-SHOOT-DONE", MODEL, "frames", idx, "segments", seg, flush=True)
json.dump({"model": MODEL, "frames": idx, "segments": seg, "gates": GATES},
          open(os.path.join(OUT_DIR, "shoot.json"), "w"), indent=1)
