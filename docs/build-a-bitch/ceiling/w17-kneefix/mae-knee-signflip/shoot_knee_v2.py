"""Knee-only Mae re-shoot (Stream B, sign-flip v2).

The full shoot OOM-killed at f0014 during the walk (memory pressure from
other lanes); the walk frames are verified PIXEL-IDENTICAL to the old
shoot's walk frames, so the old walk (f0000-47) is reused and this process
renders ONLY the knee segment (12f, f0048-59) from the NEW tools blend.
Same camera math, framing gate, holds, and follower support as
shoot_proof_kneefix.py (knee block copied verbatim, profile camera).
Elbow+hand follow in a separate shoot_finish_v2 run (f0060-80).
Usage: blender -b --factory-startup -noaudio --python shoot_knee_v2.py -- \
    <MODEL> <TOOLS_BLEND> <TOOLS_JSON> <OUT_DIR> <START_IDX>
"""
import bpy, json, sys, os, math, time
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

argv = sys.argv[sys.argv.index("--") + 1:]
MODEL, TOOLS_BLEND, TOOLS_JSON, OUT_DIR, START_IDX = argv[0], argv[1], argv[2], argv[3], int(argv[4])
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
seg = [("walk (reused f0000-47, verified pixel-identical)", 0, 48)]
HIDE_FOR_KNEE = {"mae-okyra": []}
idx = START_IDX

# ---------- KNEE (tools blend) ----------
bpy.ops.wm.open_mainfile(filepath=TOOLS_BLEND)
scene = setup_render()
clean_frame_gate()
add_lights()
_fans = json.load(open(os.path.join(os.path.dirname(TOOLS_JSON), "%s-fans.json" % MODEL)))
_fan_arm = _fans.get("armature", "")
arm = next((o for o in bpy.data.objects if o.type == 'ARMATURE' and o.name == _fan_arm), None)
if arm is None:
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
jname, angles = "knee", [0, 60, 90]
j = tools["joints"].get(jname, {})
if j.get("status") != "done":
    log("skip knee: %s" % j.get("status"))
else:
    child, axis, sign = j["child"], j.get("bend_axis", "X"), j["bend_sign"]
    follower = j.get("follower")
    fb = j.get("full_bend", 120 if jname == "knee" else 90)
    angs = angles + ([fb] if fb not in angles else [])
    pivot_w = arm.matrix_world @ arm.pose.bones[child].head
    cam = frame_camera(pivot_w, dist=1.3, side=(1.0 if pivot_w.x >= 0 else -1.0), front=True, profile=(jname == "knee"))
    hidden = []
    for gname in HIDE_FOR_KNEE.get(MODEL, []):
        g = bpy.data.objects.get(gname)
        if g is not None and not g.hide_render:
            g.hide_render = True
            hidden.append(gname)
    if hidden:
        log("garment-hidden knee: %s" % hidden)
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
    for gname in hidden:
        g = bpy.data.objects.get(gname)
        if g is not None:
            g.hide_render = False
print("KNEE-SHOOT-DONE", MODEL, "frames", idx, "segments", seg, flush=True)
json.dump({"model": MODEL, "frames": idx, "segments": seg, "gates": GATES},
          open(os.path.join(OUT_DIR, "shoot.json"), "w"), indent=1)

# (knee-only run ends here; elbow+hand come from shoot_finish_v2.py)
