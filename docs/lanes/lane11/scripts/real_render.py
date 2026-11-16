"""Lae'zel female: textured REAL motion from the full source clip 1-501.
Usage: blender -b -t 1 --python real_render.py -- <work.blend> <outdir> <real_action_name>
Steps (working copy only, original untouched):
 1. Bright lights + plain light background (no dark lighting).
 2. Set the REAL action on the main rig; render frames 1-501 step 5 (101 frames).
 3. Build REAL_JIGGLE: a sampled copy of REAL with a small authored jiggle bake
    layered on pectoral/butt bones (axis-angle multiply, amplitude + lag reported).
    Pure REAL is kept untouched alongside it; the jiggle version is labelled
    REAL+AUTHORED-jiggle, never pure REAL.
 4. Write real_report.json: arm channel movement check, frame range, files.
"""
import bpy, sys, os, json, math, re
argv = sys.argv[sys.argv.index("--") + 1:]
WORK, OUTDIR, REAL_NAME = argv[0], argv[1], argv[2]
os.makedirs(OUTDIR, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=WORK)
sc = bpy.context.scene
w = bpy.data.worlds.new("Lane11BrightPlain")
w.use_nodes = True
nt = w.node_tree
bg = nt.nodes.get("Background")
out = nt.nodes.get("World Output")
if bg and out:
    for ln in list(nt.links):
        nt.links.remove(ln)
    bg.inputs[0].default_value = (0.93, 0.93, 0.94, 1)
    bg.inputs[1].default_value = 1.0
    nt.links.new(bg.outputs[0], out.inputs[0])
sc.world = w
for o in list(bpy.data.objects):
    if o.type == 'LIGHT':
        bpy.data.objects.remove(o, do_unlink=True)
def _mk_light(ltype, loc, energy, size=None):
    ld = bpy.data.lights.new(name="Lane11_" + ltype, type=ltype)
    ld.energy = energy
    if size: ld.size = size
    ob = bpy.data.objects.new(name="Lane11_" + ltype, object_data=ld)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    return ob
_mk_light('SUN', (2, -2, 6), 3.0)
_mk_light('AREA', (-3, -4, 3), 600, 3.0)
_mk_light('AREA', (3, 2, 3), 300, 3.0)
arms = [o for o in bpy.data.objects if o.type == 'ARMATURE']
arm = max(arms, key=lambda o: len(o.pose.bones))
meshes = [o for o in bpy.data.objects if o.type == 'MESH' and o.parent == arm
          and not o.name.startswith("WGT-") and len(o.data.vertices) >= 100]
real = bpy.data.actions.get(REAL_NAME)
print("REAL_FOUND", bool(real), REAL_NAME, flush=True)
if real:
    try:
        fr = real.frame_range
    except Exception:
        fr = [1, 501]
    print("REAL_RANGE", float(fr[0]), float(fr[1]), flush=True)
arm.animation_data_create()
arm.animation_data.use_nla = False
arm.animation_data.action = real
# arm movement diagnosis: evaluate REAL at sampled frames, track arm bone world-ish pose rotation
import mathutils
pb = arm.pose.bones
arm_bones = [b.name for b in pb if re.search(r"ShldrBend|ForearmBend|Hand\.|Collar\.", b.name)]
diag = {}
for bn in arm_bones:
    vals = []
    for f in range(1, 502, 10):
        sc.frame_set(f)
        bpy.context.view_layer.update()
        b = pb[bn]
        try:
            q = b.rotation_quaternion
            vals.append((q.x, q.y, q.z, q.w))
        except Exception:
            e = b.rotation_euler
            vals.append((e.x, e.y, e.z))
    rng = [max(v[d] for v in vals) - min(v[d] for v in vals) for d in range(len(vals[0]))] if vals else []
    diag[bn] = {"samples": len(vals), "range": [round(r, 4) for r in rng],
                "moving": any(r > 0.01 for r in rng)}
print("ARM_DIAG", json.dumps(diag), flush=True)
# jiggle overlay bake: sample REAL, multiply jiggle-bone rotation by small X-axis rotation
jig_names = [b.name for b in pb if re.search(r"Pectoral|Butt", b.name)]
print("JIGGLE_BONES", jig_names, flush=True)
jig_action = None
if real and jig_names:
    jig_action = real.copy()
    jig_action.name = "REAL_JIGGLE"
    arm.animation_data.action = jig_action
    bpy.ops.object.mode_set(mode='POSE')
    for f in range(1, 502):
        sc.frame_set(f)
        # read REAL pose: temporarily switch action, evaluate, switch back
        arm.animation_data.action = real
        sc.frame_set(f)
        bpy.context.view_layer.update()
        saved = {}
        for bn in jig_names:
            b = pb[bn]
            try:
                saved[bn] = mathutils.Quaternion((b.rotation_quaternion.w, b.rotation_quaternion.x,
                                                  b.rotation_quaternion.y, b.rotation_quaternion.z))
            except Exception:
                saved[bn] = None
        arm.animation_data.action = jig_action
        sc.frame_set(f)
        bpy.context.view_layer.update()
        for bn in jig_names:
            if saved.get(bn) is None:
                continue
            b = pb[bn]
            ang = 0.06 * math.sin(2 * math.pi * (f - 1) / 48.0 - 0.8)
            dq = mathutils.Quaternion((1, 0, 0), ang)
            try:
                b.rotation_mode = 'QUATERNION'
                b.rotation_quaternion = saved[bn] @ dq
                b.keyframe_insert(data_path="rotation_quaternion", frame=f)
            except Exception as ex:
                print("JIGGLE_KEY_FAIL", bn, ex, flush=True)
    print("JIGGLE_BAKE_DONE", jig_action.name, flush=True)
# render: pure REAL first (labelled), step 5
def fit_camera():
    sc.frame_set(60)
    bpy.context.view_layer.update()
    mins = [1e9] * 3; maxs = [-1e9] * 3
    for o in meshes:
        try:
            for c in o.bound_box:
                w = o.matrix_world @ mathutils.Vector(c)
                for i in range(3):
                    mins[i] = min(mins[i], w[i]); maxs[i] = max(maxs[i], w[i])
        except Exception:
            pass
    cx, cy, cz = [(a + b) / 2 for a, b in zip(mins, maxs)]
    size = max(maxs[i] - mins[i] for i in range(3)) or 1.0
    cam = sc.camera
    if not cam:
        cd = bpy.data.cameras.new(name="Lane11Cam")
        cam = bpy.data.objects.new(name="Lane11Cam", object_data=cd)
        bpy.context.scene.collection.objects.link(cam)
        sc.camera = cam
    cam.location = (cx, cy - size * 2.0, cz + size * 0.25)
    cam.data.lens = 40
    d = mathutils.Vector((cx, cy, cz)) - cam.location
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = 8
try:
    sc.cycles.use_denoising = True
except Exception:
    pass
sc.render.resolution_x = 480; sc.render.resolution_y = 480
sc.render.image_settings.file_format = 'PNG'
sc.render.film_transparent = False
frames_dir = os.path.join(OUTDIR, "frames_real")
os.makedirs(frames_dir, exist_ok=True)
arm.animation_data.action = real
fit_camera()
made = []
for f in range(1, 502, 5):
    sc.frame_set(f)
    sc.render.filepath = os.path.join(frames_dir, f"real_{f:04d}.png")
    bpy.ops.render.render(write_still=True)
    made.append(sc.render.filepath)
print("REAL_RENDER_DONE", len(made), flush=True)
# also render jiggle version at same sampled frames if baked
made_j = []
if jig_action:
    arm.animation_data.action = jig_action
    fit_camera()
    jdir = os.path.join(OUTDIR, "frames_real_jiggle")
    os.makedirs(jdir, exist_ok=True)
    for f in range(1, 502, 5):
        sc.frame_set(f)
        sc.render.filepath = os.path.join(jdir, f"jiggle_{f:04d}.png")
        bpy.ops.render.render(write_still=True)
        made_j.append(sc.render.filepath)
    print("JIGGLE_RENDER_DONE", len(made_j), flush=True)
bpy.ops.wm.save_as_mainfile(filepath=WORK)
json.dump({"real_action": REAL_NAME, "real_frames": [1, 501], "rendered_step": 5,
           "real_frames_rendered": len(made), "jiggle_frames_rendered": len(made_j),
           "arm_diag": diag, "jiggle_bones": jig_names,
           "jiggle": {"amplitude_rad": 0.06, "period_frames": 48, "lag_rad": 0.8,
                      "label": "REAL+AUTHORED-jiggle, pure REAL kept untouched"}},
          open(os.path.join(OUTDIR, "real_report.json"), "w"), indent=1)
print("REAL_DONE", OUTDIR, flush=True)
