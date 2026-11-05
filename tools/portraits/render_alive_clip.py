"""Render mid-clip portrait + short alive MP4 from a real character GLB.
Uses Blender 5.2 LTS. Does NOT overwrite source GLBs.
Usage:
  blender -b --python render_alive_clip.py -- \
    <glb> <clipNameOrAuto> <slug> <outdir> [seconds]
"""
import bpy, math, os, sys, shutil, subprocess
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
GLB, CLIP, SLUG, OUTDIR = argv[:4]
SECONDS = float(argv[4]) if len(argv) > 4 else 3.0
FPS = 24
os.makedirs(OUTDIR, exist_ok=True)
FRAMES = os.path.join(OUTDIR, f"_frames_{SLUG}")
shutil.rmtree(FRAMES, ignore_errors=True)
os.makedirs(FRAMES, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)

# Hide helpers
for o in bpy.data.objects:
    if o.name.startswith("WGT") or o.name.lower().startswith("icosphere"):
        o.hide_render = True
        o.hide_viewport = True

arms = [o for o in bpy.data.objects if o.type == "ARMATURE"]
# Prefer the deform armature with most bones that has an action, else most bones
arms.sort(key=lambda a: len(a.pose.bones), reverse=True)
print("ARMS", [(a.name, len(a.pose.bones)) for a in arms])
print("ACTIONS", [a.name for a in bpy.data.actions])

def find_action(want):
    acts = list(bpy.data.actions)
    if not acts:
        return None
    if want and want != "auto":
        for a in acts:
            if a.name == want:
                return a
        for a in acts:
            if want.lower() in a.name.lower() or a.name.lower() in want.lower():
                return a
    # Prefer non-walk idle-like
    for a in acts:
        n = a.name.lower()
        if "idle" in n or "life" in n or "step" in n or "authored" in n:
            return a
    return acts[0]

action = find_action(CLIP)
print("CHOSEN_ACTION", action.name if action else None, "requested", CLIP)

rig = None
if action and arms:
    # Prefer arm that can take the action (has matching bone names) — pick largest
    rig = arms[0]
    try:
        if not rig.animation_data:
            rig.animation_data_create()
        # Blender 5 action slots: assign via animation_data.action
        rig.animation_data.action = action
    except Exception as e:
        print("ASSIGN_WARN", e)
        # Try each arm
        for a in arms:
            try:
                if not a.animation_data:
                    a.animation_data_create()
                a.animation_data.action = action
                rig = a
                break
            except Exception as e2:
                print("ASSIGN_FAIL", a.name, e2)

# Frame range from action
sc = bpy.context.scene
sc.render.fps = FPS
if action:
    try:
        f0, f1 = action.frame_range
    except Exception:
        f0, f1 = 1, FPS * SECONDS
    f0, f1 = int(f0), int(f1)
    if f1 <= f0:
        f1 = f0 + int(FPS * SECONDS)
    # Clamp render to SECONDS of the clip (loop if short)
    span = max(1, f1 - f0)
    mid = f0 + span // 2
    render_start = mid - int(FPS * SECONDS / 2)
    render_end = render_start + int(FPS * SECONDS) - 1
    # Keep inside action by wrapping via scene strip — simpler: just clamp
    if render_start < f0:
        render_start = f0
        render_end = min(f1, f0 + int(FPS * SECONDS) - 1)
    sc.frame_start = render_start
    sc.frame_end = render_end
    mid_frame = (render_start + render_end) // 2
else:
    sc.frame_start = 1
    sc.frame_end = int(FPS * SECONDS)
    mid_frame = sc.frame_start + (sc.frame_end - sc.frame_start) // 2
    print("NO_ACTION — will render rest pose honestly (not claiming alive clip)")

print("FRAMES", sc.frame_start, sc.frame_end, "mid", mid_frame)

# Lighting — three-point studio
def add_light(type_, name, loc, energy, color=(1, 1, 1)):
    data = bpy.data.lights.new(name, type_)
    data.energy = energy
    data.color = color
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = loc
    return obj

add_light("AREA", "Key", (2.2, -2.5, 2.8), 250, (1.0, 0.95, 0.9))
add_light("AREA", "Fill", (-2.8, -1.2, 1.8), 90, (0.7, 0.8, 1.0))
add_light("AREA", "Rim", (0.2, 2.8, 2.2), 140, (1.0, 0.75, 0.9))
world = bpy.data.worlds.new("AliveWorld")
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
if bg:
    bg.inputs[0].default_value = (0.08, 0.07, 0.12, 1)
    bg.inputs[1].default_value = 0.6
sc.world = world

# Camera — bust / face crop after evaluating mid frame
cam_data = bpy.data.cameras.new("AliveCam")
cam = bpy.data.objects.new("AliveCam", cam_data)
bpy.context.collection.objects.link(cam)
sc.camera = cam
cam_data.lens = 70
cam_data.clip_start = 0.01
cam_data.clip_end = 200

def eval_bbox():
    deps = bpy.context.evaluated_depsgraph_get()
    mins = Vector((1e9, 1e9, 1e9))
    maxs = Vector((-1e9, -1e9, -1e9))
    found = False
    for o in bpy.data.objects:
        if o.type != "MESH" or o.hide_render:
            continue
        if o.name.lower().startswith("icosphere"):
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
            print("BBOX_SKIP", o.name, e)
    return mins, maxs, found

def fit_bust_camera():
    bpy.context.view_layer.update()
    mins, maxs, found = eval_bbox()
    if not found:
        print("NO_BBOX")
        return
    size = maxs - mins
    # Head/bust target: upper ~22% of height
    face_z = mins.z + size.z * 0.82
    centre = Vector(((mins.x + maxs.x) * 0.5, (mins.y + maxs.y) * 0.5, face_z))
    # Prefer looking from -Y (gltf often Y-forward after import — Blender glTF uses +Y forward → -Y camera)
    dim = max(size.x * 0.55, size.z * 0.28, 0.25)
    dist = dim * 2.4
    # Place camera in front of face
    cam.location = (centre.x + dist * 0.08, centre.y - dist, centre.z + dist * 0.02)
    direction = centre - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    print("CAM", tuple(round(v, 3) for v in cam.location), "target_z", round(face_z, 3), "size", tuple(round(v, 3) for v in size))

# Render settings — Cycles CPU, fast
# Prefer EEVEE for speed; fall back to Cycles CPU
try:
    sc.render.engine = "BLENDER_EEVEE_NEXT"
except Exception:
    try:
        sc.render.engine = "BLENDER_EEVEE"
    except Exception:
        sc.render.engine = "CYCLES"
        sc.cycles.device = "CPU"
        sc.cycles.samples = 12
        sc.cycles.use_denoising = True
if sc.render.engine.startswith("BLENDER_EEVEE"):
    try:
        sc.eevee.taa_render_samples = 16
    except Exception:
        pass
elif sc.render.engine == "CYCLES":
    sc.cycles.device = "CPU"
    sc.cycles.samples = 12
    sc.cycles.use_denoising = True
sc.render.resolution_x = 384
sc.render.resolution_y = 384
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = "PNG"
sc.render.film_transparent = False

# Mid-clip still (portrait)
sc.frame_set(mid_frame)
fit_bust_camera()
portrait = os.path.join(OUTDIR, f"{SLUG}_midclip.png")
sc.render.filepath = portrait
bpy.ops.render.render(write_still=True)
print("PORTRAIT", portrait, os.path.getsize(portrait) if os.path.exists(portrait) else 0)

# Animation frames
sc.render.filepath = os.path.join(FRAMES, "f_")
bpy.ops.render.render(animation=True)
nframes = len([f for f in os.listdir(FRAMES) if f.endswith(".png")])
print("RENDERED_FRAMES", nframes)

mp4 = os.path.join(OUTDIR, f"{SLUG}-alive.mp4")
# ffmpeg
cmd = [
    "ffmpeg", "-y", "-framerate", str(FPS),
    "-i", os.path.join(FRAMES, "f_%04d.png"),
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
    mp4
]
# Blender may use f_0001.png — detect pattern
pngs = sorted(f for f in os.listdir(FRAMES) if f.endswith(".png"))
if pngs:
    # rewrite pattern from first file
    sample = pngs[0]
    # find digit run
    import re
    m = re.search(r"(\d+)\.png$", sample)
    if m:
        digits = len(m.group(1))
        start_n = int(m.group(1))
        prefix = sample[: m.start(1)]
        pattern = os.path.join(FRAMES, f"{prefix}%0{digits}d.png")
        cmd = [
            "ffmpeg", "-y", "-framerate", str(FPS),
            "-start_number", str(start_n),
            "-i", pattern,
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
            mp4
        ]
    print("FFMPEG", " ".join(cmd))
    r = subprocess.run(cmd, capture_output=True, text=True)
    print("FFMPEG_RC", r.returncode)
    if r.returncode != 0:
        print(r.stderr[-800:])
    else:
        print("MP4", mp4, os.path.getsize(mp4))
else:
    print("NO_FRAMES")

# Meta
meta = os.path.join(OUTDIR, f"{SLUG}-meta.txt")
with open(meta, "w") as f:
    f.write(f"glb={GLB}\nclip_requested={CLIP}\nclip_used={action.name if action else 'NONE'}\n")
    f.write(f"mid_frame={mid_frame}\nframes={sc.frame_start}-{sc.frame_end}\n")
    f.write(f"portrait={portrait}\nmp4={mp4 if os.path.exists(mp4) else 'FAILED'}\n")
    f.write(f"images={len(bpy.data.images)} tex_nodes_est=see inspect\n")
print("DONE", SLUG)
