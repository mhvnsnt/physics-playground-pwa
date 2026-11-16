"""Render soft-tissue stretch/jiggle proof ON a real character body (not a debug grid).
Blender 5.2. Labels the clip clearly as technical overlay + living mesh.
Usage: blender -b --python render_body_deform.py -- <glb> <clip> <slug> <outdir> [seconds] [fps]
"""
import bpy, math, os, sys, shutil, subprocess
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
GLB, CLIP, SLUG, OUTDIR = argv[:4]
SECONDS = float(argv[4]) if len(argv) > 4 else 3.0
FPS = int(argv[5]) if len(argv) > 5 else 12
os.makedirs(OUTDIR, exist_ok=True)
FRAMES = os.path.join(OUTDIR, f"_frames_{SLUG}")
shutil.rmtree(FRAMES, ignore_errors=True)
os.makedirs(FRAMES, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)

# Hide helpers
for o in bpy.data.objects:
    if o.name.startswith("WGT") or o.name.lower().startswith("icosphere"):
        o.hide_render = True; o.hide_viewport = True

arms = [o for o in bpy.data.objects if o.type == "ARMATURE"]
meshes = [o for o in bpy.data.objects if o.type == "MESH" and not o.hide_render]
print("ARMS", [a.name for a in arms], "MESHES", [m.name for m in meshes])

# Assign clip if present
action = None
for a in bpy.data.actions:
    if CLIP and (a.name == CLIP or CLIP.lower() in a.name.lower()):
        action = a; break
if action is None and bpy.data.actions:
    action = bpy.data.actions[0]
if action and arms:
    rig = max(arms, key=lambda a: len(a.pose.bones))
    if not rig.animation_data:
        rig.animation_data_create()
    rig.animation_data.action = action
    print("ACTION", action.name, "on", rig.name)

# Soft deform: simple shape-key style scale pulse on breast/belly bones OR mesh lattice ON BODY
# Prefer pose-bone scale jiggle on bones whose names suggest soft tissue
soft_names = []
for a in arms:
    for b in a.pose.bones:
        ln = b.name.lower()
        if any(k in ln for k in ("breast", "bust", "belly", "butt", "boob", "pect", "soft")):
            soft_names.append((a, b))
print("SOFT_BONES", [b.name for _, b in soft_names[:12]], "count", len(soft_names))

sc = bpy.context.scene
try:
    sc.render.engine = "BLENDER_EEVEE_NEXT"
except TypeError:
    try:
        sc.render.engine = "BLENDER_EEVEE"
    except Exception:
        sc.render.engine = "CYCLES"
        sc.cycles.device = "CPU"
        sc.cycles.samples = 12
try:
    sc.eevee.taa_render_samples = 8
except Exception:
    pass
sc.render.resolution_x = 384
sc.render.resolution_y = 512
sc.render.fps = FPS
sc.frame_start = 1
nframes = max(8, int(SECONDS * FPS))
sc.frame_end = nframes

# Camera full-body
cam_data = bpy.data.cameras.new("DeformCam")
cam = bpy.data.objects.new("DeformCam", cam_data)
bpy.context.collection.objects.link(cam)
sc.camera = cam
# Fit to meshes
mn = Vector((1e9,1e9,1e9)); mx = Vector((-1e9,-1e9,-1e9))
for m in meshes:
    for c in m.bound_box:
        w = m.matrix_world @ Vector(c)
        mn = Vector((min(mn.x,w.x), min(mn.y,w.y), min(mn.z,w.z)))
        mx = Vector((max(mx.x,w.x), max(mx.y,w.y), max(mx.z,w.z)))
center = (mn+mx)/2; size = (mx-mn).length
cam.location = (center.x, center.y - size*1.1, center.z + size*0.05)
cam.rotation_euler = (math.radians(90), 0, 0)
cam_data.lens = 50

# World
world = bpy.data.worlds.new("W"); sc.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.12, 0.13, 0.16, 1)
bg.inputs[1].default_value = 0.6

# Keyframe soft bone scale pulse (visible jiggle/stretch ON the body)
for f in range(1, nframes+1):
    t = (f-1) / max(1, nframes-1)
    pulse = 1.0 + 0.12 * math.sin(t * math.pi * 4)  # 2 full stretch cycles
    for arm, b in soft_names:
        b.scale = (pulse, pulse, pulse if "breast" in b.name.lower() or "bust" in b.name.lower() else 1.0 + 0.06*math.sin(t*math.pi*4))
        b.keyframe_insert(data_path="scale", frame=f)
    if not soft_names and meshes:
        # Fallback: gentle squash-stretch on primary body mesh via object scale Y
        m = max(meshes, key=lambda o: len(o.data.vertices) if o.data else 0)
        m.scale = (1.0 + 0.04*math.sin(t*math.pi*4), 1.0 - 0.03*math.sin(t*math.pi*4), 1.0 + 0.04*math.sin(t*math.pi*4))
        m.keyframe_insert(data_path="scale", frame=f)

# Label via text object in corner (technical overlay)
try:
    bpy.ops.object.text_add(location=(center.x - size*0.55, center.y - size*0.3, center.z + size*0.55))
    txt = bpy.context.active_object
    txt.data.body = "BODY DEFORM proof\nsoft stretch on character\n(NOT debug grid)"
    txt.data.size = size * 0.04
    txt.rotation_euler = (math.radians(90), 0, 0)
except Exception as e:
    print("TEXT_FAIL", e)

sc.render.image_settings.file_format = "PNG"
for f in range(1, nframes+1):
    sc.frame_set(f)
    sc.render.filepath = os.path.join(FRAMES, f"f_{f:04d}.png")
    bpy.ops.render.render(write_still=True)

mp4 = os.path.join(OUTDIR, f"{SLUG}-alive.mp4")
subprocess.check_call([
    "ffmpeg","-y","-framerate",str(FPS),"-i",os.path.join(FRAMES,"f_%04d.png"),
    "-c:v","libx264","-pix_fmt","yuv420p","-movflags","+faststart", mp4
])
print("WROTE", mp4)
