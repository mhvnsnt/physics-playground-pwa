"""Render ONE Mae knee frame from the tools blend (Stream B, sign-flip v2).

Memory-safe chunking: the batch knee shoot OOM-killed after 7 frames under
lane contention, so each remaining frame runs in its own short-lived
Blender process (bounded peak, no per-frame accumulation).  Camera math,
framing gate, holds, and follower support are copied verbatim from
shoot_proof_kneefix.py's knee block, so frames match the batch run.

First use: re-render angle 0 to a TEMP file and compare pixel-identical
against the batch f0048.png — that proves the camera reproduces exactly.
Then render the missing frames f0055-59 (90 deg holds 2-3, 120 deg x3).

Usage: blender -b --factory-startup -noaudio --python shoot_one_v2.py -- \\
    <MODEL> <TOOLS_BLEND> <TOOLS_JSON> <OUT_DIR> <FRAME_IDX> <ANGLE_DEG> [<OUT_NAME>]
OUT_NAME defaults to f<FRAME_IDX:04d>.png (a temp name proves the camera).
"""
import bpy, json, sys, os, math, time
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

argv = sys.argv[sys.argv.index("--") + 1:]
MODEL, TOOLS_BLEND, TOOLS_JSON, OUT_DIR, FRAME_IDX, ANGLE = (
    argv[0], argv[1], argv[2], argv[3], int(argv[4]), float(argv[5]))
OUT_NAME = argv[6] if len(argv) > 6 else "f%04d.png" % FRAME_IDX
FR = os.path.join(OUT_DIR, "frames")
os.makedirs(FR, exist_ok=True)
tools = json.load(open(TOOLS_JSON))
sys.path.insert(0, "/home/hatch/workspace/_owner-fixes-20261117/stream-b")
from corrective_toolkit import corrective_keys as ck
W, H = 1280, 720
T0 = time.time()


def log(msg):
    print("ONE-SHOOT [%s] %s (%.0fs)" % (MODEL, msg, time.time() - T0), flush=True)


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
        loc = (target.x + side * dist * 0.95, target.y + dist * 0.1,
               target.z + dist * 0.25)
    else:
        loc = (target.x + side * dist * 0.7, target.y + ys * dist * 0.7,
               target.z + dist * 0.25)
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
    log("framing gate %s: dist %.2f -> %.2f in %d iters, pass=%s"
        % (tag, dist0, dist, it + 1, ok))
    return dist


bpy.ops.wm.open_mainfile(filepath=TOOLS_BLEND)
scene = setup_render()
clean_frame_gate()
add_lights()
_fans = json.load(open(os.path.join(os.path.dirname(TOOLS_JSON),
                                    "%s-fans.json" % MODEL)))
_fan_arm = _fans.get("armature", "")
arm = next((o for o in bpy.data.objects if o.type == 'ARMATURE'
            and o.name == _fan_arm), None)
if arm is None:
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
j = tools["joints"]["knee"]
assert j.get("status") == "done", "knee status %s" % j.get("status")
child, axis, sign = j["child"], j.get("bend_axis", "X"), j["bend_sign"]
follower = j.get("follower")
fb = j.get("full_bend", 120)
pivot_w = arm.matrix_world @ arm.pose.bones[child].head
cam = frame_camera(pivot_w, dist=1.3,
                   side=(1.0 if pivot_w.x >= 0 else -1.0), front=True,
                   profile=True)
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
framing_gate(cam, pivot_w, fit_pts, "knee", 1.3)
saved = ck._snapshot_pose(arm, _bones)
for _b in _bones:
    pb = arm.pose.bones[_b]
    pb.rotation_mode = "XYZ"
    rot = [0.0, 0.0, 0.0]
    rot["XYZ".index(axis)] = math.radians(sign * ANGLE)
    pb.rotation_euler = tuple(rot)
ck._update()
bpy.context.scene.render.filepath = os.path.join(FR, OUT_NAME)
bpy.ops.render.render(write_still=True)
log("rendered %s at %g deg (sign %+d)" % (OUT_NAME, ANGLE, sign))
print("ONE-SHOOT-DONE", MODEL, OUT_NAME, ANGLE, flush=True)
