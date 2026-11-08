"""Render 4 validation frames from a built work blend (bright plain world, NLA off).
Usage: blender -b -t 1 --python validate_render.py -- <work.blend> <outdir>
Frames: idle_31, walk_13, sit_37, lie_37 (mid-pose frames where the pose is visible).
"""
import bpy, sys, os, mathutils
argv = sys.argv[sys.argv.index("--") + 1:]
WORK, OUTDIR = argv[0], argv[1]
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
print("VALIDATE_MESHES", len(meshes), [m.name for m in meshes][:10], flush=True)
def fit_camera(frame):
    sc.frame_set(frame)
    bpy.context.view_layer.update()
    mins = [1e9] * 3; maxs = [-1e9] * 3
    for o in meshes:
        try:
            for c in o.bound_box:
                ww = o.matrix_world @ mathutils.Vector(c)
                for i in range(3):
                    mins[i] = min(mins[i], ww[i]); maxs[i] = max(maxs[i], ww[i])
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
    return size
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
arm.animation_data_create()
arm.animation_data.use_nla = False
for cname, frame in [("walk", 7), ("sit", 37), ("dance", 25), ("idle", 31)]:
    act = bpy.data.actions.get("AUTHORED_" + cname)
    if not act:
        print("VALIDATE_MISSING", cname, flush=True); continue
    arm.animation_data.action = act
    fit_camera(frame)
    sc.frame_set(frame)
    sc.render.filepath = os.path.join(OUTDIR, f"validate_{cname}_{frame:04d}.png")
    bpy.ops.render.render(write_still=True)
    print("VALIDATE_DONE", cname, frame, flush=True)
print("VALIDATE_ALL_DONE", OUTDIR, flush=True)
