"""Textured proof harness, knee-fix edition (follow-up to PR #221).

The p2 proof harness (shoot_proof.py) plus ONE change: follower support.
The joint log's "follower" bone (foot chain) is posed alongside the child
at the same axis/sign/angle — in the framing-gate fit points AND in the
render loop — so the foot follows the shin (the foot weights do not
follow the shin-weight bone). Without it, the foot floats disconnected
at the rest ankle position while the shin folds.
Mae knee is NO LONGER skipped here (the p2 lane held it for this lane);
run WITHOUT --skip-knee.
# PATCH3 RESUME COPY (this lane): render_frame skips PNGs already on disk,
# so an OOM-killed run resumes instead of restarting. Original untouched.

Textured proof harness — the W17 shoot, upgraded to the proof standard.

Replaces the grey 640x480 @ 6 fps Workbench-MATERIAL harness (shoot_w17.py)
with a textured 1280x720 @ 24 fps harness. Original camera lessons are kept
verbatim (walk dist starts at 1.7x height; joints pivot = child bone head at
rest, dist 1.3, front + joint's own side, knee in side profile; hand 0.45
front + own-side + per-frame tracking; fans.json armature pick) and extended
with deterministic gates:

- TEXTURES: Workbench color_type=TEXTURE (the models' real embedded image
  textures) + neutral grey world, so there is no black void. EEVEE is
  available via --engine eevee but is NOT the default: measured on this
  GPU-less VM, one 1280x720 Kiriko frame costs 53.7 s under EEVEE (software
  GL) vs 6.3 s under Workbench TEXTURE, with no visible texture gain
  (EEVEE frame actually washes the skin paler). A GPU lane may flip the
  switch; the framing/gates are engine-independent.
- FRAMING GATE: after placing a camera, every target point is projected
  into camera space (world_to_camera_view); if any point falls outside the
  [0.06, 0.94] frame margins the camera is moved away along its view axis
  and re-aimed, until all points fit or 15 tries pass. The gate caught a
  real defect in the old math: at 1.7x height with a 50 mm lens the vertical
  coverage is only ~1.40 m for a 1.72 m figure, so the head was STILL
  cropped in the 720p test frame — the 1.7x rule of thumb is not a fit
  guarantee; the projection check is.
- CLEAN-FRAME GATE: Rigify custom-shape helpers (cs_cube_solid,
  cs_cube_solid_offset, cs_user_*, Icosphere) are deleted from the render
  scene and reported. These are the two stray grey cubes + line that
  polluted Mae's W17 proof. Hair/strand meshes (>100k verts) are deleted
  as before (they cost ~2 min/frame when merely hidden).
- GARMENT-HIDDEN ZONE SHOTS (owner rule 2026-11-16): for the knee segment,
  the garment meshes covering the knee are hidden (hide_render) for that
  segment only and restored after: Da'Ree GoddessDress, Vielra "maid set1".
  Kiriko has no covering garments; Mae's knee is HELD for the knee-fix
  lane (--skip-knee). The hide is recorded in shoot.json.
- SEGMENTS: walk 48f (sampled across the action) + knee 12f (0/60/90/full
  x 3 holds) + elbow 9f (0/45/90 x 3 holds) + hand 12f (hook take, tracked).
  Assembled at 24 fps -> ~3.4 s per video.

Usage: blender -b --factory-startup -noaudio --python shoot_proof.py -- \
    <MODEL> <WALK_GLB> <WALK_ANIM_SUBSTR> <TOOLS_BLEND> <TOOLS_JSON> \
    <HANDS_GLB> <OUT_DIR> [--skip-knee] [--engine workbench|eevee]
"""
import bpy, json, sys, os, math, time
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

argv = sys.argv[sys.argv.index("--") + 1:]
MODEL, WALK_GLB, WALK_SUB, TOOLS_BLEND, TOOLS_JSON, HANDS_GLB, OUT_DIR = argv[:7]
SKIP_KNEE = "--skip-knee" in argv
ENGINE = "workbench"
if "--engine" in argv:
    ENGINE = argv[argv.index("--engine") + 1]
os.makedirs(OUT_DIR, exist_ok=True)
FR = os.path.join(OUT_DIR, "frames")
os.makedirs(FR, exist_ok=True)
tools = json.load(open(TOOLS_JSON))
sys.path.insert(0, "/home/hatch/workspace/_ceiling-100-20261116/build/w17-knee-fix/tools/reference/docs/build-a-bitch/ceiling/w18/tools")  # PATCH3 RESUME COPY: absolute toolkit path (script lives outside tools/)
from corrective_toolkit import corrective_keys as ck

W, H, FPS = 1280, 720, 24
# Garment meshes covering the knee, hidden for the knee segment only.
HIDE_FOR_KNEE = {"daree": ["GoddessDress"],
                 "vielra": ["maid set1"],
                 "kiriko": [], "mae-okyra": [], "megami-served": [],
                 "megami-v25": []}
GATES = {"engine": ENGINE, "resolution": [W, H], "fps": FPS,
         "removed_helpers": [], "textured_materials": {},
         "framing": {}, "garment_hidden_knee": HIDE_FOR_KNEE.get(MODEL, [])}
T0 = time.time()


def log(msg):
    print("PROOF-SHOOT [%s] %s (%.0fs)" % (MODEL, msg, time.time() - T0))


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
    if ENGINE == "eevee":
        s.render.engine = "BLENDER_EEVEE"
        s.eevee.taa_render_samples = 16
    else:
        # Workbench TEXTURE shows the models' real embedded image textures.
        # (MATERIAL, the old harness mode, shows only base colours = grey clay.)
        s.render.engine = "BLENDER_WORKBENCH"
        s.display.shading.light = 'STUDIO'
        s.display.shading.color_type = 'TEXTURE'
    return s


def count_textured_materials(tag):
    ntex = 0
    for m in bpy.data.materials:
        if m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type == 'TEX_IMAGE' and n.image is not None:
                    ntex += 1
                    break
    GATES["textured_materials"][tag] = "%d/%d" % (ntex, len(bpy.data.materials))
    log("textured materials %s: %s" % (tag, GATES["textured_materials"][tag]))


def clean_frame_gate():
    """Delete Rigify custom-shape helpers + stray Icospheres (the Mae
    proof's two grey cubes + line), and >100k-vert hair/strand meshes.
    Only the throwaway render scene is touched. Returns removed names."""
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
    # Three-point rig. Inert under Workbench (studio lighting applies);
    # live under EEVEE. Kept in the scene either way so the mode switch
    # changes nothing about the setup.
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
        loc = (target.x + side * dist * 0.95,
               target.y + dist * 0.1,
               target.z + dist * 0.25)
    else:
        loc = (target.x + side * dist * 0.7,
               target.y + ys * dist * 0.7,
               target.z + dist * 0.25)
    bpy.ops.object.camera_add(location=loc)
    cam = bpy.context.active_object
    aim_camera(cam, target)
    bpy.context.scene.camera = cam
    return cam


def framing_gate(cam, target, points, tag, dist0):
    """Project every target point into camera space; widen dist until all
    points sit inside the [0.06, 0.94] margins. Returns final dist."""
    scene = bpy.context.scene
    dist = dist0
    for it in range(15):
        bpy.context.view_layer.update()
        worst = 0.0
        ok = True
        for p in points:
            v = world_to_camera_view(scene, cam, p)
            m = max(0.06 - v.x, v.x - 0.94, 0.06 - v.y, v.y - 0.94,
                    -v.z)
            worst = max(worst, m)
            if m > 0:
                ok = False
        if ok:
            break
        # move away along the view axis, keep aiming at the target
        direction = (cam.location - target)
        direction.normalize()
        dist *= 1.15
        cam.location = target + direction * dist
        aim_camera(cam, target)
    GATES["framing"][tag] = {"dist_start": round(dist0, 3),
                             "dist_final": round(dist, 3),
                             "iterations": it + 1,
                             "worst_margin_overflow": round(worst, 4),
                             "pass": ok}
    log("framing gate %s: dist %.2f -> %.2f in %d iters, pass=%s"
        % (tag, dist0, dist, it + 1, ok))
    return dist


def armature_bbox(arm):
    pts = []
    for b in arm.data.bones:
        pts.append(arm.matrix_world @ b.head_local)
        pts.append(arm.matrix_world @ b.tail_local)
    xs = [p.x for p in pts]; ys = [p.y for p in pts]; zs = [p.z for p in pts]
    return Vector(((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2,
                   (min(zs) + max(zs)) / 2)), max(zs) - min(zs)


def posed_points(arm, frames):
    """Union of bone head/tail world positions across sampled frames."""
    pts = []
    for f in frames:
        bpy.context.scene.frame_set(f)
        bpy.context.view_layer.update()
        for pb in arm.pose.bones:
            pts.append(arm.matrix_world @ pb.head)
            pts.append(arm.matrix_world @ pb.tail)
    return pts


def render_frame(path):
    if os.path.exists(path):
        log("skip exists %s" % os.path.basename(path))
        return
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


scene = setup_render()
seg = []
idx = 0

# ---------- 1. WALK ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = setup_render()
bpy.ops.import_scene.gltf(filepath=WALK_GLB)
clean_frame_gate()
count_textured_materials("walk")
add_lights()
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
acts = [a for a in bpy.data.actions if WALK_SUB in a.name]
if not acts:
    acts = list(bpy.data.actions)
act = acts[0]
if arm.animation_data is None:
    arm.animation_data_create()
arm.animation_data.action = act
f_start, f_end = int(act.frame_range[0]), int(act.frame_range[1])
log("walk action %s frames %d..%d" % (act.name, f_start, f_end))
# framing points: posed union across the whole take, so the bob/stride
# can never push the head or feet out of frame mid-walk.
sample = [f_start + (f_end - f_start) * k // 7 for k in range(8)]
pts = posed_points(arm, sample)
# Aim at the union BBOX MIDPOINT, not the mean of bone points: the mean
# sits at z~1.3 (bones cluster in the torso/head) and the feet then fall
# out of frame, which is why the first Kiriko pass needed 6.78 m and the
# figure filled only ~50% of the frame.
xs = [p.x for p in pts]; ys = [p.y for p in pts]; zs = [p.z for p in pts]
centre = Vector(((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2,
                 (min(zs) + max(zs)) / 2))
height = max(zs) - min(zs)
cam = frame_camera(centre, dist=height * 1.7)
framing_gate(cam, centre, pts, "walk", height * 1.7)
n_walk = 48
for k in range(n_walk):
    f = f_start + (f_end - f_start) * k // max(1, n_walk - 1)
    bpy.context.scene.frame_set(f)
    bpy.context.view_layer.update()
    render_frame(os.path.join(FR, "f%04d.png" % idx))
    idx += 1
seg.append(("walk %s" % act.name, 0, n_walk))
log("walk done: %d frames" % n_walk)
bpy.ops.wm.read_factory_settings(use_empty=True)

# ---------- 2. KNEE + ELBOW (tools blend) ----------
bpy.ops.wm.open_mainfile(filepath=TOOLS_BLEND)
scene = setup_render()
clean_frame_gate()
count_textured_materials("tools")
add_lights()
try:
    _fans = json.load(open(os.path.join(os.path.dirname(TOOLS_JSON),
                                        "%s-fans.json" % MODEL)))
except Exception:
    _fans = {}
_fan_arm = _fans.get("armature", "")
arm = next((o for o in bpy.data.objects if o.type == 'ARMATURE'
            and o.name == _fan_arm), None)
if arm is None:
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
mesh_name = tools.get("mesh", "") or _fans.get("mesh", "")
mesh = next((o for o in bpy.data.objects if o.type == 'MESH'
             and o.name == mesh_name), None)
if mesh is None:
    mesh = max((o for o in bpy.data.objects if o.type == 'MESH'),
               key=lambda o: len(o.data.vertices))
for jname, angles in (("knee", [0, 60, 90]), ("elbow", [0, 45, 90])):
    if jname == "knee" and SKIP_KNEE:
        log("knee segment SKIPPED (held for knee-fix lane)")
        seg.append(("knee HELD for knee-fix lane", idx, 0))
        continue
    j = tools["joints"].get(jname, {})
    if j.get("status") != "done":
        log("skip %s: %s" % (jname, j.get("status")))
        continue
    child, axis, sign = j["child"], j.get("bend_axis", "X"), j["bend_sign"]
    follower = j.get("follower")
    fb = j.get("full_bend", 120 if jname == "knee" else 90)
    angs = angles + ([fb] if fb not in angles else [])
    pivot_w = arm.matrix_world @ arm.pose.bones[child].head
    cam = frame_camera(pivot_w, dist=1.3,
                       side=(1.0 if pivot_w.x >= 0 else -1.0), front=True,
                       profile=(jname == "knee"))
    # garment-hidden zone shot: hide the knee-covering garments for this
    # segment only (owner rule 2026-11-16), restore afterwards.
    hidden = []
    if jname == "knee":
        for gname in HIDE_FOR_KNEE.get(MODEL, []):
            g = bpy.data.objects.get(gname)
            if g is not None and not g.hide_render:
                g.hide_render = True
                hidden.append(gname)
        if hidden:
            log("garment-hidden knee: %s" % hidden)
    # framing points: the joint's child subtree + parent bone, at rest AND
    # at full bend (the foot swings up/out when bent and leaves the
    # rest-pose frame — the first Kiriko pass cropped the bent foot), plus
    # a 0.25 m cube around the pivot for mesh bulk beyond the bones.
    chain = [child]
    pb0 = arm.pose.bones[child]
    chain += [c.name for c in pb0.children]
    if pb0.parent is not None:
        chain.append(pb0.parent.name)
    # KNEE-FIX: the follower (foot chain) is not in the child's subtree,
    # so the framing gate would not see the foot swing — include it.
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
        # KNEE-FIX: pose the follower alongside the child so the foot
        # follows the shin (same axis/sign/angle).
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
    for gname in hidden:
        bpy.data.objects[gname].hide_render = False
    seg.append(("%s bent (fans+keys live)" % jname, idx - len(angs) * holds,
                len(angs) * holds))
    log("%s done: %d frames" % (jname, len(angs) * holds))
bpy.ops.wm.read_factory_settings(use_empty=True)

# ---------- 3. HAND (hook take) ----------
if HANDS_GLB != "NONE":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = setup_render()
    bpy.ops.import_scene.gltf(filepath=HANDS_GLB)
    clean_frame_gate()
    count_textured_materials("hand")
    add_lights()
    _fan_arm3 = _fans.get("armature", "")
    arm = next((o for o in bpy.data.objects if o.type == 'ARMATURE'
                and o.name == _fan_arm3), None)
    if arm is None:
        arm = max((o for o in bpy.data.objects if o.type == 'ARMATURE'),
                  key=lambda o: len(o.data.bones))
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
            if "hand" in n and "handle" not in n and not any(
                    f in n for f in ("thumb", "index", "middle", "ring", "pinky")):
                hand_bone = b
                break
    if hand_bone is not None:
        hp = arm.matrix_world @ hand_bone.head_local
    else:
        _, h = armature_bbox(arm)
        hp = Vector((0.3, 0.0, h * 0.75))
    cam = frame_camera(hp, dist=0.45,
                       side=(1.0 if hp.x >= 0 else -1.0), front=True)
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
else:
    log("skip hand: no hands GLB (W6 blocked on this rig)")
print("PROOF-SHOOT-DONE", MODEL, "frames", idx, "segments", seg)
GATES["model"] = MODEL
GATES["frames"] = idx
GATES["segments"] = seg
GATES["skip_knee"] = SKIP_KNEE
json.dump(GATES, open(os.path.join(OUT_DIR, "shoot.json"), "w"), indent=1)
