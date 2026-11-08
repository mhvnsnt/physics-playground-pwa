import bpy, sys, os, math, json, re
argv = sys.argv[sys.argv.index("--") + 1:]
blend, outdir, label, samples1 = argv[0], argv[1], argv[2], int(argv[3]) if len(argv) > 3 else 32
skip_pass1 = len(argv) > 4 and argv[4] == 'nopass1'
mode = argv[4] if len(argv) > 4 and argv[4] in ('pass1', 'pass2', 'both') else 'both'
if mode == 'pass2':
    skip_pass1 = True
os.makedirs(outdir, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=blend, load_ui=False)
# Hide rig widgets + Adri floor disc; keep body/hair/eyes/clothes
for o in bpy.data.objects:
    if o.name.startswith("WGT-") or o.name.startswith("WGT_"):
        o.hide_render = True
    if o.type == 'MESH' and o.name == "Plane":
        o.hide_render = True
arms = [o for o in bpy.data.objects if o.type == 'ARMATURE']
arm = max(arms, key=lambda o: len(o.data.bones)) if arms else None
print("ARMS", [(a.name, len(a.data.bones)) for a in arms], "MAIN", arm.name if arm else None)
print("LIGHTS", [o.name for o in bpy.data.objects if o.type == 'LIGHT'])
imgs = [(im.name, bool(im.packed_file), im.filepath) for im in bpy.data.images]
missing = [n + " -> " + fp for n, pk, fp in imgs if fp and not pk and not os.path.exists(bpy.path.abspath(fp))]
print("IMAGES", len(imgs), "MISSING", missing)
meshes = [(o.name, len(o.data.vertices)) for o in bpy.data.objects if o.type == 'MESH' and not o.name.startswith("WGT")]
print("MESHES", meshes[:40])
# Camera fit by height, front (-Y), grey studio world
import mathutils
from mathutils import Vector
mins = Vector((1e9, 1e9, 1e9)); maxs = Vector((-1e9, -1e9, -1e9)); found = False
for o in bpy.data.objects:
    if o.type != 'MESH' or o.name.startswith("WGT") or o.hide_render:
        continue
    for corner in o.bound_box:
        w = o.matrix_world @ Vector(corner)
        mins.x = min(mins.x, w.x); mins.y = min(mins.y, w.y); mins.z = min(mins.z, w.z)
        maxs.x = max(maxs.x, w.x); maxs.y = max(maxs.y, w.y); maxs.z = max(maxs.z, w.z)
    found = True
print("BBOX", mins, maxs, found)
centre = (mins + maxs) / 2; h = max((maxs - mins).z, 0.5)
cam_data = bpy.data.cameras.new("DemoCam"); cam = bpy.data.objects.new("DemoCam", cam_data)
bpy.context.scene.collection.objects.link(cam); bpy.context.scene.camera = cam
cam.location = (centre.x, centre.y - h * 1.9, centre.z + h * 0.25)
cam.rotation_euler = (centre - cam.location).to_track_quat('-Z', 'Y').to_euler()
cam.data.lens = 50; cam.data.clip_start = 0.01; cam.data.clip_end = 100
if not any(o.type == 'LIGHT' for o in bpy.data.objects):
    bpy.ops.object.light_add(type='SUN', location=(2, -2, 5)); bpy.context.active_object.data.energy = 3
    bpy.ops.object.light_add(type='AREA', location=(-3, -3, 3)); bpy.context.active_object.data.energy = 400
    bpy.ops.object.light_add(type='AREA', location=(3, 3, 2)); bpy.context.active_object.data.energy = 200
sc = bpy.context.scene
world = bpy.data.worlds.new("DemoWorld"); world.use_nodes = True
bg = world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.85, 0.85, 0.86, 1); bg.inputs[1].default_value = 1.0
sc.world = world
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
# Adri proved Cycles OOMs in this 7.7 GB VM at full texture/subsurface
# load; these limits make it fit (peak ~2.4 GB at 480 px) and are
# reported honestly, not hidden: texture cap 1024, subsurf cap 1, 2 threads.
try:
    sc.cycles.texture_limit_render = '1024'
except Exception as e:
    print("TEXLIMIT_SKIP", e)
sc.render.use_simplify = True; sc.render.simplify_subdivision_render = 1
sc.render.threads_mode = 'FIXED'; sc.render.threads = 2
try:
    sc.cycles.use_denoising = False
except Exception as e:
    print("DENOISE_SKIP", e)
sc.render.image_settings.file_format = 'PNG'; sc.render.fps = 30
# ---- Pass 1: rest pose ----
if arm:
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='POSE')
    bpy.ops.pose.select_all(action='SELECT')
    bpy.ops.pose.transforms_clear()
    bpy.ops.object.mode_set(mode='OBJECT')
sc.frame_set(1)
if not skip_pass1:
    try:
        sc.cycles.use_denoising = True
    except Exception:
        pass
    sc.render.resolution_x = 1080; sc.render.resolution_y = 1080; sc.cycles.samples = samples1
    sc.render.filepath = os.path.join(outdir, f"{label}_pass1.png")
    bpy.ops.render.render(write_still=True)
    print("PASS1_DONE", label)
else:
    print("PASS1_SKIPPED (already rendered this run)")
if mode == 'pass1':
    print("MODE_PASS1_DONE", label)
    raise SystemExit(0)
# ---- Pass 2: authored motion on FK controls ----
if arm:
    bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='POSE')
    pb = arm.pose.bones
    def find(pats):
        for p in pats:
            for n in pb:
                if re.search(p, n.name, re.I):
                    return n.name
        return None
    def findall(pats):
        return [n.name for n in pb if any(re.search(p, n.name, re.I) for p in pats)]
    M = {}
    M['hips'] = find([r'^hips$'])
    M['torso'] = find([r'^torso$'])
    M['chest'] = find([r'^chest$'])
    M['neck'] = find([r'^neck$'])
    M['head'] = find([r'^head$'])
    chains = {}
    for s, S in (('L', 'L'), ('R', 'R')):
        # Exact-anchored FK control names only: unanchored search matched
        # MCH-/ORG- mechanism bones first, which do not drive the mesh.
        chains[s] = {
            'upper': find([rf'^upper_arm_fk\.{S}$']),
            'fore': find([rf'^forearm_fk\.{S}$']),
            'hand': find([rf'^hand_fk\.{S}$']),
            'thigh': find([rf'^thigh_fk\.{S}$']),
            'shin': find([rf'^shin_fk\.{S}$']),
            'foot': find([rf'^foot_fk\.{S}$']),
            'toe': find([rf'^toe_fk\.{S}$']),
            'shoulder': None,
        }
    # Rigify IK/FK switch: file default IK_FK=0 (IK mode) ignores FK keys.
    # Set every limb parent's IK_FK to 1 (FK mode) and keyframe it.
    ikfk_bones = [n.name for n in pb if 'IK_FK' in n.keys()]
    print("IKFK_BONES", ikfk_bones)
    fingers = findall([r'^f_(index|middle|ring|pinky|thumb)\.01\.[LR]$', r'^f_(index|middle|ring|pinky|thumb)\.02\.[LR]$', r'^f_(index|middle|ring|pinky|thumb)\.03\.[LR]$'])
    jiggle = findall([r'^breast\.[LR](\.\d+)?$', r'^Butt\.[LR]\.000$', r'^pectoral\.[LR]$'])
    eyes = findall([r'^Eye\.[LR]$', r'^eye\.[LR]$'])
    jaw = find([r'lowerJaw', r'^jaw$'])
    print("CHAINS", json.dumps({"main": M, "chains": chains, "fingers": len(fingers), "jiggle": jiggle, "eyes": eyes, "jaw": jaw, "bones": len(pb)}))
    with open(os.path.join(outdir, f"{label}_bones.json"), "w") as f:
        json.dump({"rig": arm.name, "bones_total": len(pb), "bone_names": [b.name for b in pb],
                   "main": M, "chains": chains, "finger_bones": fingers, "jiggle_bones": jiggle,
                   "eyes": eyes, "jaw": jaw, "images": len(imgs), "missing_images": missing,
                   "ikfk_bones": ikfk_bones}, f, indent=1)
    act = bpy.data.actions.new(name="AUTHORED_LIFE")
    if not arm.animation_data:
        arm.animation_data_create()
    arm.animation_data.action = act
    def rot(name, frame, rx=0, ry=0, rz=0):
        if not name or name not in pb:
            return
        b = pb[name]
        try:
            b.rotation_mode = 'XYZ'
        except Exception:
            pass
        b.rotation_euler = (rx, ry, rz)
        b.keyframe_insert(data_path="rotation_euler", frame=frame)
    def pose_for(kind, frame):
        sc.frame_set(frame)
        # FK mode on, keyed, for every limb parent
        for ibn in ikfk_bones:
            pb[ibn]['IK_FK'] = 1.0
            try:
                pb[ibn].keyframe_insert(data_path='["IK_FK"]', frame=frame)
            except Exception as e:
                print("IKFK_KEY_SKIP", ibn, e)
        d = {}
        # Rigify axes, measured on Jessy (DEF-bone tails): arm raise = Z
        # (L: +up, R: -up), arm forward = X+, elbow bend = fore X+,
        # thigh forward step = thigh X-, knee bend = shin X+.
        if kind == 'A':
            d = {M['torso']: (0.03, 0, 0), M['chest']: (0.03, 0, 0), M['head']: (0, 0, 0),
                 chains['L']['upper']: (0.15, 0, 0.12), chains['L']['fore']: (0.3, 0, 0), chains['L']['hand']: (0.1, 0, 0),
                 chains['R']['upper']: (0.15, 0, -0.12), chains['R']['fore']: (0.3, 0, 0), chains['R']['hand']: (0.1, 0, 0),
                 chains['L']['thigh']: (-0.06, 0, 0), chains['L']['shin']: (0.12, 0, 0), chains['L']['foot']: (0.05, 0, 0),
                 chains['R']['thigh']: (-0.06, 0, 0), chains['R']['shin']: (0.12, 0, 0), chains['R']['foot']: (0.05, 0, 0)}
            fing = 0.2
        elif kind == 'B':
            d = {M['torso']: (0.1, 0, 0.08), M['chest']: (0.08, 0, 0.05), M['neck']: (0, 0.08, 0), M['head']: (0, 0.2, 0),
                 chains['L']['upper']: (0.2, 0, 0.9), chains['L']['fore']: (0.9, 0, 0), chains['L']['hand']: (0.25, 0, 0),
                 chains['R']['upper']: (0.3, 0, -0.35), chains['R']['fore']: (0.8, 0, 0), chains['R']['hand']: (0.25, 0, 0),
                 chains['L']['thigh']: (-0.1, 0, 0), chains['L']['shin']: (0.2, 0, 0), chains['L']['foot']: (0.05, 0, 0),
                 chains['R']['thigh']: (-0.6, 0, 0), chains['R']['shin']: (1.0, 0, 0), chains['R']['foot']: (0.3, 0, 0)}
            fing = 0.6
        else:
            d = {M['torso']: (0.1, 0, -0.08), M['chest']: (0.08, 0, -0.05), M['neck']: (0, -0.08, 0), M['head']: (0, -0.2, 0),
                 chains['L']['upper']: (0.3, 0, 0.35), chains['L']['fore']: (0.8, 0, 0), chains['L']['hand']: (0.25, 0, 0),
                 chains['R']['upper']: (0.2, 0, -0.9), chains['R']['fore']: (0.9, 0, 0), chains['R']['hand']: (0.25, 0, 0),
                 chains['L']['thigh']: (-0.6, 0, 0), chains['L']['shin']: (1.0, 0, 0), chains['L']['foot']: (0.3, 0, 0),
                 chains['R']['thigh']: (-0.1, 0, 0), chains['R']['shin']: (0.2, 0, 0), chains['R']['foot']: (0.05, 0, 0)}
            fing = 0.6
        for k, v in d.items():
            if k:
                rot(k, frame, *v)
        for fb in fingers:
            rot(fb, frame, fing, 0, 0)
        for jb in jiggle:
            rot(jb, frame, 0.05 * math.sin(frame * 0.4), 0, 0)
        for eb in eyes:
            rot(eb, frame, 0, 0.08 if kind == 'B' else -0.08 if kind == 'C' else 0, 0)
        if jaw:
            rot(jaw, frame, 0.06 if kind != 'A' else 0.02, 0, 0)
        for s in ('L', 'R'):
            t = chains[s]['toe']
            if t:
                rot(t, frame, 0.25 if kind != 'A' else 0.08, 0, 0)
    for fr, kind in [(1, 'A'), (31, 'B'), (61, 'C'), (91, 'A')]:
        pose_for(kind, fr)
    for fr in (11, 21, 41, 51, 71, 81):
        sc.frame_set(fr)
        if M['chest']:
            rot(M['chest'], fr, 0.03 * math.sin(fr * 0.3), 0, 0)
        for jb in jiggle:
            rot(jb, fr, 0.08 * math.sin(fr * 0.5), 0, 0)
    sc.frame_start = 1; sc.frame_end = 91
    print("ACTION_DONE", label, len(pb))
    bpy.ops.object.mode_set(mode='OBJECT')
    try:
        sc.cycles.use_denoising = True
    except Exception:
        pass
    sc.render.resolution_x = 480; sc.render.resolution_y = 480; sc.cycles.samples = 8
    for fr in range(1, 92, 3):
        fp = os.path.join(outdir, f"frame_{fr:04d}.png")
        if os.path.exists(fp) and os.path.getsize(fp) > 1000:
            print("FRAME_SKIP_EXISTS", fr)
            continue
        sc.frame_set(fr)
        sc.render.filepath = fp
        bpy.ops.render.render(write_still=True)
    print("FRAMES_DONE", label)
print("ALL_DONE", label)
