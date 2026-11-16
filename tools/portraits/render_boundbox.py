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
import os as _oonly
_only = _oonly.environ.get("PORTRAIT_ONLY")
if _only:
    _keep = set(x.strip() for x in _only.split(","))
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name not in _keep:
            o.hide_render = True
    print("  PORTRAIT_ONLY", sorted(_keep))
# (deform-rig selection happens below; hide other armatures there)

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
import os as _ose
POSE_RIG_NAME = _ose.environ.get("PORTRAIT_POSE_RIG")
pose_rig = bpy.data.objects.get(POSE_RIG_NAME) if POSE_RIG_NAME else rig
print("POSE_RIG", pose_rig.name if pose_rig else None)
import os as _osh
if rig and not _osh.environ.get("PORTRAIT_NO_HIDE"):
    for o in bpy.data.objects:
        if o.type == "ARMATURE" and o is not rig and o is not pose_rig:
            o.hide_render = True
            o.hide_viewport = True
            print("  HIDE_NONDEFORM_ARM", o.name)

IS_RIGIFY = False
if pose_rig:
    for s in ("L", "R"):
        b = pose_rig.pose.bones.get(f"thigh_parent.{s}")
        if b and "IK_FK" in b.keys():
            IS_RIGIFY = True
IS_DAZ = False
if pose_rig and pose_rig.pose.bones.get("lThighBend"):
    IS_DAZ = True
IS_QHALA = bool(pose_rig and pose_rig.pose.bones.get("bip_hip_fk_l"))
print("IS_QHALA", IS_QHALA)
print("RIG_TYPE", "rigify" if IS_RIGIFY else ("daz" if IS_DAZ else "direct/other"))

def reset_pose():
    if not pose_rig:
        return
    for b in pose_rig.pose.bones:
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
    if pose_rig:
        pose_rig.rotation_euler = (0, 0, 0)

def set_rot(name, xyz_deg):
    if not pose_rig:
        print("  NO_RIG for", name)
        return
    b = pose_rig.pose.bones.get(name)
    if not b:
        print("  MISSING_BONE", name)
        return
    if IS_RIGIFY or IS_QHALA:
        b.rotation_mode = "XYZ"
    b.rotation_euler = tuple(math.radians(v) for v in xyz_deg)
    print("  SET", name, xyz_deg)

def rigify_fk():
    if IS_QHALA:
        for sfx in ("l", "r"):
            for base in ("bip_hip_parent", "bip_UpperArm_parent"):
                b = pose_rig.pose.bones.get(f"{base}_{sfx}")
                if b and "IK_FK" in b.keys():
                    b["IK_FK"] = 1.0
                    print("  QHALA_IK_FK", b.name)
    if IS_RIGIFY:
        for s in ("L", "R"):
            for base in ("thigh_parent", "upper_arm_parent"):
                b = pose_rig.pose.bones.get(f"{base}.{s}")
                if b and "IK_FK" in b.keys():
                    b["IK_FK"] = 1.0

def eval_bbox():
    # Bound-box fit (proven by prior Kiriko/Jessy cards): evaluated to_mesh()
    # spiked memory on heavy files and OOM-killed the Kiriko Cycles render.
    # For lie, the caller overrides the camera after this fit.
    mins = Vector((1e9, 1e9, 1e9))
    maxs = Vector((-1e9, -1e9, -1e9))
    found = False
    for o in bpy.data.objects:
        if o.type != "MESH" or o.hide_render or o.name.startswith("WGT") or o.name.startswith("GZM") or o.name == "Plane":
            continue
        try:
            for c in o.bound_box:
                w = o.matrix_world @ Vector(c)
                mins.x = min(mins.x, w.x); mins.y = min(mins.y, w.y); mins.z = min(mins.z, w.z)
                maxs.x = max(maxs.x, w.x); maxs.y = max(maxs.y, w.y); maxs.z = max(maxs.z, w.z)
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
    import os as _odf
    dist = dim * float(_odf.environ.get('PORTRAIT_DIST_FACTOR', '1.75'))
    cam.location = (centre.x, centre.y - dist, centre.z + dim * 0.12)
    cam.rotation_euler = (centre - cam.location).to_track_quat("-Z", "Y").to_euler()
    print("  FIT centre", tuple(round(v, 3) for v in centre), "size", tuple(round(v, 3) for v in size), "dist", round(dist, 3))

def setup_scene():
    sc = bpy.context.scene
    import os as _ol
    if _ol.environ.get("PORTRAIT_FORCE_LIGHTS") or not any(o.type == "LIGHT" for o in bpy.data.objects):
        bpy.ops.object.light_add(type="SUN", location=(2, -2, 5))
        bpy.ops.object.light_add(type="AREA", location=(-2, -2, 3))
    # Cycles CPU is more memory-stable on this 7.7 GB VM than EEVEE (which was
    # OOM-killed on the 3rd render in one session). One image per process.
    import os as _os
    _eng = _os.environ.get("PORTRAIT_ENGINE", "CYCLES")
    sc.render.engine = _eng
    if _eng == "CYCLES":
        sc.cycles.device = "CPU"
        sc.cycles.samples = int(_os.environ.get("PORTRAIT_SAMPLES", "16"))
    else:
        try: sc.eevee.taa_render_samples = 16
        except Exception: pass
    try:
        sc.eevee.taa_render_samples = 16
    except Exception:
        pass
    import os as _os2
    _res = int(_os2.environ.get("PORTRAIT_RES", "640"))
    sc.render.resolution_x = _res
    sc.render.resolution_y = _res
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = "PNG"
    import os as _ow
    world = bpy.data.worlds.new("CardWorldForced") if _ow.environ.get("PORTRAIT_FORCE_WORLD") else (bpy.data.worlds[0] if bpy.data.worlds else bpy.data.worlds.new("CardWorld"))
    try:
        world.use_nodes = True
        bg = world.node_tree.nodes.get("Background")
        if bg:
            bg.inputs[0].default_value = (0.12, 0.13, 0.16, 1.0)
    except Exception as e:
        print("  WORLD_WARN", e)
    sc.world = world
    sc.use_nodes = False  # Astra's file compositor was suspected of blacking output; render raw
    print("  COMPOSITOR_OFF")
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
    if pose_rig:
        pose_rig.rotation_euler = (0, 0, 0)
    return render_to(sc, cam, os.path.join(POSES, f"{SLUG}_{name}.png"))

def pose_sit():
    if IS_QHALA:
        set_rot("bip_hip_fk_l", (-80, 0, 0)); set_rot("bip_hip_fk_r", (-80, 0, 0))
        set_rot("bip_knee_fk_l", (80, 0, 0)); set_rot("bip_knee_fk_r", (80, 0, 0))
        set_rot("bip_spine_0_fk", (8, 0, 0))
    elif IS_RIGIFY:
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
    if IS_QHALA:
        set_rot("bip_spine_0_fk", (0, 0, 18))
        set_rot("bip_UpperArm_fk_l", (0, 0, -12)); set_rot("bip_UpperArm_fk_r", (0, 0, 12))
    elif IS_RIGIFY:
        set_rot("spine_fk", (0, 0, 18)); set_rot("chest", (0, 0, 8)) if pose_rig.pose.bones.get("chest") else None
        set_rot("upper_arm_fk.L", (0, 0, -12)); set_rot("upper_arm_fk.R", (0, 0, 12))
    elif IS_DAZ:
        set_rot("chestLower", (0, 0, 15)); set_rot("chestUpper", (0, 0, 8))
    else:
        print("  LEAN_UNSUPPORTED_RIG")

def pose_dance():
    if IS_QHALA:
        set_rot("bip_hip_fk_l", (-55, 0, 0)); set_rot("bip_knee_fk_l", (65, 0, 0))
        set_rot("bip_spine_0_fk", (0, 20, 0))
        set_rot("bip_UpperArm_fk_l", (0, 0, 70)); set_rot("bip_UpperArm_fk_r", (0, 0, -40))
    elif IS_RIGIFY:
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
    # body horizontal: rotate posing rig object about world Y
    if pose_rig:
        pose_rig.rotation_euler = (0, math.radians(90), 0)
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
    bpy.context.view_layer.update()
    # Evaluated (deformed) bbox: the rig-object rotation moves the body away
    # from its rest bbox, so a rest-bbox camera mis-frames it (proven by the
    # first Kiriko lie, which landed in a corner). Workbench render is light
    # enough that the evaluated-mesh pass is safe here.
    deps = bpy.context.evaluated_depsgraph_get()
    mins = Vector((1e9, 1e9, 1e9)); maxs = Vector((-1e9, -1e9, -1e9))
    for o in bpy.data.objects:
        if o.type != "MESH" or o.hide_render or o.name.startswith("WGT") or o.name.startswith("GZM") or o.name == "Plane":
            continue
        try:
            eo = o.evaluated_get(deps)
            mesh = eo.to_mesh()
            for v in mesh.vertices:
                w = eo.matrix_world @ v.co
                mins.x = min(mins.x, w.x); mins.y = min(mins.y, w.y); mins.z = min(mins.z, w.z)
                maxs.x = max(maxs.x, w.x); maxs.y = max(maxs.y, w.y); maxs.z = max(maxs.z, w.z)
            eo.to_mesh_clear()
        except Exception as e:
            print("  LIE_BBOX_SKIP", o.name, e)
    centre = (mins + maxs) / 2; size = maxs - mins
    dim = max(size.x, size.z, 0.5); dist = dim * 1.75
    cam.location = (centre.x, centre.y - dist, centre.z + dim * 0.12)
    cam.rotation_euler = (centre - cam.location).to_track_quat("-Z", "Y").to_euler()
    print("  LIE_FIT centre", tuple(round(v, 3) for v in centre), "size", tuple(round(v, 3) for v in size))
    sc.render.filepath = os.path.join(POSES, f"{SLUG}_lie.png")
    bpy.ops.render.render(write_still=True)
    print("  RENDER_LIE", sc.render.filepath)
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
