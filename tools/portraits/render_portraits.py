"""Render portraits + pose art from REAL model files as-is (no regeneration).
Usage: blender -b --python render_portraits.py -- <blend-or-glb> <slug> <rig-name-or-auto> <mode>
  mode: card  -> one rest/T-pose showcase card
        poses -> stand(as-is) + card(rest) + sit + lean + dance + lie
        full  -> stand + card + all poses (same as poses)
Engine: EEVEE 16 samples, 640x640, dark studio background, lights added if none.
Fallback: if EEVEE render produces no file, retry that frame in Workbench (logged).
Posing:
  Rigify (thigh_parent.* with IK_FK prop): set IK_FK=1, pose *_fk bones.
  Daz-style (lThighBend etc, or direct deform rig): pose bones directly, keep rotation_mode.
  Lie: rotate the deform armature object 90 deg about world Y (body horizontal,
       still facing camera) -- a pose of the real rig, not a substitute image.
Camera fit uses the EVALUATED (deformed) mesh bbox, so posed bodies stay in frame.
"""
import bpy, math, os, sys
from mathutils import Vector

BLEND, SLUG, RIGARG, MODE = sys.argv[sys.argv.index("--") + 1: sys.argv.index("--") + 5]
OUTDIR = "/home/hatch/workspace/portraits-library-work"
CARDS = os.path.join(OUTDIR, "cards")
POSES = os.path.join(OUTDIR, "poses")
os.makedirs(CARDS, exist_ok=True)
os.makedirs(POSES, exist_ok=True)

if BLEND.lower().endswith(".glb"):
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()
    bpy.ops.import_scene.gltf(filepath=BLEND)
else:
    bpy.ops.wm.open_mainfile(filepath=BLEND)

for o in bpy.data.objects:
    if o.name.startswith("WGT-") or o.name.startswith("WGT_"):
        o.hide_render = True

# --- find deform rig: armature targeted by the most mesh modifiers ---
from collections import Counter
cnt = Counter()
for o in bpy.data.objects:
    if o.type == "MESH":
        for m in o.modifiers:
            if m.type == "ARMATURE" and getattr(m, "object", None):
                cnt[m.object.name] += 1
if RIGARG != "auto":
    rig = bpy.data.objects.get(RIGARG)
else:
    rig = bpy.data.objects.get(cnt.most_common(1)[0][0]) if cnt else None
    if rig is None:
        arms = [o for o in bpy.data.objects if o.type == "ARMATURE"]
        rig = max(arms, key=lambda a: len(a.pose.bones)) if arms else None
print("DEFORM_RIG", rig.name if rig else None, "modifier_votes", dict(cnt))

IS_RIGIFY = False
if rig:
    for s in ("L", "R"):
        b = rig.pose.bones.get(f"thigh_parent.{s}")
        if b and "IK_FK" in b.keys():
            IS_RIGIFY = True
IS_DAZ = False
if rig and rig.pose.bones.get("lThighBend"):
    IS_DAZ = True
print("RIG_TYPE", "rigify" if IS_RIGIFY else ("daz" if IS_DAZ else "direct/other"))

def reset_pose():
    if not rig:
        return
    for b in rig.pose.bones:
        try:
            b.location = (0, 0, 0)
        except Exception:
            pass
        try:
            b.rotation_quaternion = (1, 0, 0, 0)
        except Exception:
            pass
        try:
            b.rotation_euler = (0, 0, 0)
        except Exception:
            pass
        try:
            b.scale = (1, 1, 1)
        except Exception:
            pass
    if rig:
        rig.rotation_euler = (0, 0, 0)

def set_rot(name, xyz_deg):
    if not rig:
        print("  NO_RIG for", name)
        return
    b = rig.pose.bones.get(name)
    if not b:
        print("  MISSING_BONE", name)
        return
    if IS_RIGIFY:
        b.rotation_mode = "XYZ"
    b.rotation_euler = tuple(math.radians(v) for v in xyz_deg)
    print("  SET", name, xyz_deg)

def rigify_fk():
    if IS_RIGIFY:
        for s in ("L", "R"):
            for base in ("thigh_parent", "upper_arm_parent"):
                b = rig.pose.bones.get(f"{base}.{s}")
                if b and "IK_FK" in b.keys():
                    b["IK_FK"] = 1.0

def eval_bbox():
    deps = bpy.context.evaluated_depsgraph_get()
    mins = Vector((1e9, 1e9, 1e9))
    maxs = Vector((-1e9, -1e9, -1e9))
    found = False
    for o in bpy.data.objects:
        if o.type != "MESH" or o.hide_render or o.name.startswith("WGT"):
            continue
        try:
            eo = o.evaluated_get(deps)
            mesh = eo.to_mesh()
            for v in mesh.vertices:
                w = eo.matrix_world @ v.co
                mins.x = min(mins.x, w.x); mins.y = min(mins.y, w.y); mins.z = min(mins.z, w.z)
                maxs.x = max(maxs.x, w.x); maxs.y = max(maxs.y, w.y); maxs.z = max(maxs.z, w.z)
            eo.to_mesh_clear()
            found = True
        except Exception as e:
            print("  BBOX_SKIP", o.name, e)
    return mins, maxs, found

def fit_camera(cam):
    bpy.context.view_layer.update()
    mins, maxs, found = eval_bbox()
    if not found:
        print("  NO_BBOX")
        return
    centre = (mins + maxs) / 2
    size = maxs - mins
    dim = max(size.x, size.z, 0.5)
    dist = dim * 1.75  # margin so posed feet/hair are not clipped at the frame edge
    cam.location = (centre.x, centre.y - dist, centre.z + dim * 0.12)
    cam.rotation_euler = (centre - cam.location).to_track_quat("-Z", "Y").to_euler()
    print("  FIT centre", tuple(round(v, 3) for v in centre), "size", tuple(round(v, 3) for v in size), "dist", round(dist, 3))

def setup_scene():
    sc = bpy.context.scene
    if not any(o.type == "LIGHT" for o in bpy.data.objects):
        bpy.ops.object.light_add(type="SUN", location=(2, -2, 5))
        bpy.ops.object.light_add(type="AREA", location=(-2, -2, 3))
    # Cycles CPU is more memory-stable on this 7.7 GB VM than EEVEE (which was
    # OOM-killed on the 3rd render in one session). One image per process.
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 16
    try:
        sc.eevee.taa_render_samples = 16
    except Exception:
        pass
    sc.render.resolution_x = 640
    sc.render.resolution_y = 640
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = "PNG"
    world = bpy.data.worlds[0] if bpy.data.worlds else bpy.data.worlds.new("CardWorld")
    try:
        world.use_nodes = True
        bg = world.node_tree.nodes.get("Background")
        if bg:
            bg.inputs[0].default_value = (0.12, 0.13, 0.16, 1.0)
    except Exception as e:
        print("  WORLD_WARN", e)
    sc.world = world
    cam_data = bpy.data.cameras.new("PortraitCam")
    cam = bpy.data.objects.new("PortraitCam", cam_data)
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.lens = 50
    cam.data.clip_start = 0.01
    cam.data.clip_end = 200
    return sc, cam

def render_to(sc, cam, path):
    fit_camera(cam)
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    ok = os.path.exists(path) and os.path.getsize(path) > 1000
    print("  RENDER", path, "OK" if ok else "FAIL", os.path.getsize(path) if os.path.exists(path) else 0)
    if not ok:
        sc.render.engine = "BLENDER_WORKBENCH"
        bpy.ops.render.render(write_still=True)
        print("  RENDER_WORKBENCH_FALLBACK", path, os.path.getsize(path) if os.path.exists(path) else 0)
        sc.render.engine = "CYCLES"
    return ok

sc, cam = setup_scene()

def do_card():
    reset_pose()
    return render_to(sc, cam, os.path.join(CARDS, f"{SLUG}_card.png"))

def do_stand():
    # file's own default pose, untouched
    return render_to(sc, cam, os.path.join(POSES, f"{SLUG}_stand.png"))

def do_pose(name, fn):
    reset_pose()
    rigify_fk()
    fn()
    if rig:
        rig.rotation_euler = (0, 0, 0)
    return render_to(sc, cam, os.path.join(POSES, f"{SLUG}_{name}.png"))

def pose_sit():
    if IS_RIGIFY:
        set_rot("thigh_fk.L", (-80, 0, 0)); set_rot("thigh_fk.R", (-80, 0, 0))
        set_rot("shin_fk.L", (80, 0, 0)); set_rot("shin_fk.R", (80, 0, 0))
        set_rot("spine_fk", (8, 0, 0))
    elif IS_DAZ:
        set_rot("lThighBend", (-85, 0, 0)); set_rot("rThighBend", (-85, 0, 0))
        set_rot("lShin", (85, 0, 0)); set_rot("rShin", (85, 0, 0))
        set_rot("chestLower", (8, 0, 0))
    else:
        print("  SIT_UNSUPPORTED_RIG")

def pose_lean():
    if IS_RIGIFY:
        set_rot("spine_fk", (0, 0, 18)); set_rot("chest", (0, 0, 8)) if rig.pose.bones.get("chest") else None
        set_rot("upper_arm_fk.L", (0, 0, -12)); set_rot("upper_arm_fk.R", (0, 0, 12))
    elif IS_DAZ:
        set_rot("chestLower", (0, 0, 15)); set_rot("chestUpper", (0, 0, 8))
    else:
        print("  LEAN_UNSUPPORTED_RIG")

def pose_dance():
    if IS_RIGIFY:
        set_rot("thigh_fk.L", (-55, 0, 0)); set_rot("shin_fk.L", (65, 0, 0))
        set_rot("spine_fk", (0, 20, 0))
        set_rot("upper_arm_fk.L", (0, 0, 70)); set_rot("upper_arm_fk.R", (0, 0, -40))
        set_rot("forearm_fk.L", (-30, 0, 0)); set_rot("forearm_fk.R", (-30, 0, 0))
    elif IS_DAZ:
        set_rot("lThighBend", (-55, 0, 0)); set_rot("lShin", (65, 0, 0))
        set_rot("chestLower", (0, 20, 0))
        set_rot("lShldrBend", (0, 0, 70)); set_rot("rShldrBend", (0, 0, -40))
    else:
        print("  DANCE_UNSUPPORTED_RIG")

def pose_lie():
    # body horizontal: rotate deform rig object about world Y
    if rig:
        rig.rotation_euler = (0, math.radians(90), 0)
        print("  LIE_RIG_ROT_Y90")

if MODE == "card":
    do_card()
elif MODE == "stand":
    do_stand()
elif MODE in ("sit", "lean", "dance"):
    do_pose(MODE, {"sit": pose_sit, "lean": pose_lean, "dance": pose_dance}[MODE])
elif MODE == "lie":
    reset_pose()
    rigify_fk()
    pose_lie()
    render_to(sc, cam, os.path.join(POSES, f"{SLUG}_lie.png"))
else:
    do_stand()
    do_card()
    do_pose("sit", pose_sit)
    do_pose("lean", pose_lean)
    do_pose("dance", pose_dance)
    reset_pose()
    rigify_fk()
    pose_lie()
    render_to(sc, cam, os.path.join(POSES, f"{SLUG}_lie.png"))
print("ALL_DONE", SLUG, MODE)
