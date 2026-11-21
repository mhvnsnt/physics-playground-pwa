#!/usr/bin/env python3
"""L8 proof shoot (Blender Workbench stills -> ffmpeg mp4), adapted from W17 shoot_w17.py.
Renders one GLB clip: full-figure front-3/4 view, or side view for the knee gate.
Usage: blender -b --factory-startup -noaudio --python shoot_l8.py -- <GLB> <CLIP_SUBSTR> <OUT_DIR> <VIEW> <T0> <T1> [FPS] [SIDE]
VIEW: front34 | side | side-knee. Frames: t in [T0,T1] seconds at FPS (default 24).
SIDE (side/side-knee only): Y (default, camera on -Y side) | X (camera on +X side).
Camera auto-frames from the mesh bounding box at t=0 (front34) / at mid-range (side).
Hair/strand meshes >100k verts are DELETED from the render scene only (W17 rule)."""
import bpy, sys, os, math
argv = sys.argv[sys.argv.index("--") + 1:]
GLB, CLIP, OUT, VIEW = argv[0], argv[1], argv[2], argv[3]
T0, T1 = float(argv[4]), float(argv[5])
FPS = int(argv[6]) if len(argv) > 6 else 24
# L8e 2026-11-21: SIDE selects which side the side/side-knee camera sits on:
# 'Y' (default) = -Y side, '-Y' = +Y side, 'X' = +X side, '-X' = -X side.
# Needed because the four models do NOT share a world facing: Vielra/Adri render
# a true profile from -Y, while DaRee / MegamiV25 render front-on from -Y (their
# figures face +/-Y) and need a +/-X side. Bone-space probes are unreliable here
# (mesh objects carry their own rotation vs the armature), so the side is chosen
# per model from test renders, not bone math. L stills want the model's LEFT side
# near the camera, R stills the RIGHT side; the sign is found by test render.
SIDE = argv[7] if len(argv) > 7 else 'Y'
os.makedirs(OUT, exist_ok=True)
# clean scene
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.render.fps = FPS  # BEFORE import: importer resamples to scene fps
bpy.ops.import_scene.gltf(filepath=GLB)
# delete >100k-vert meshes (hair/strands) — render scene only (W17 rule)
for ob in list(bpy.data.objects):
    if ob.type == 'MESH' and len(ob.data.vertices) > 100000:
        bpy.data.objects.remove(ob, do_unlink=True)
# downscale textures (render-scene only): llvmpipe texturing of 4K maps is the
# memory/time sink; 1024px is ample for a 720p proof (W17 deleted hair for the same reason).
for img in bpy.data.images:
    if img.size[0] > 1024 or img.size[1] > 1024:
        sc = 1024 / max(img.size[0], img.size[1])
        img.scale(int(img.size[0]*sc), int(img.size[1]*sc))
bpy.context.preferences.edit.undo_steps = 0
# find the action / clip
act = None
for a in bpy.data.actions:
    if CLIP in a.name:
        act = a; break
if act is None and bpy.data.actions:
    act = bpy.data.actions[0]
print("ACTION:", act.name if act else None, "frames:", act.frame_range if act else None)
# attach action to armatures
for ob in bpy.data.objects:
    if ob.type == 'ARMATURE':
        if not ob.animation_data: ob.animation_data_create()
        ob.animation_data.action = act
scene = bpy.context.scene
scene.render.use_persistent_data = True
scene.render.engine = "BLENDER_WORKBENCH"
scene.display.shading.light = 'STUDIO'
scene.display.shading.color_type = 'TEXTURE'
w = bpy.data.worlds.new("bg"); w.color = (0.16, 0.18, 0.23); scene.world = w
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.film_transparent = False
scene.render.fps = FPS
# lights
bpy.ops.object.light_add(type='SUN', location=(2, -3, 5))
sun = bpy.context.active_object; sun.data.energy = 3.0
sun.rotation_euler = (math.radians(50), 0, math.radians(30))
# camera from bbox at t0
dg = bpy.context.evaluated_depsgraph_get()
import re
JUNK = re.compile(r'icosphere|sphere|nurbs|plane|retopo|grid|helper|cube', re.I)
def frame_mesh():
    cands = [ob for ob in bpy.data.objects if ob.type == 'MESH' and not JUNK.search(ob.name)]
    if not cands: cands = [ob for ob in bpy.data.objects if ob.type == 'MESH']
    return max(cands, key=lambda o: len(o.data.vertices))
def bbox_union(frame):
    # Union bbox over ALL non-junk meshes at the given scene frame.
    scene.frame_set(frame)
    dg = bpy.context.evaluated_depsgraph_get()
    cands = [ob for ob in bpy.data.objects if ob.type == 'MESH' and not JUNK.search(ob.name)]
    if not cands: cands = [ob for ob in bpy.data.objects if ob.type == 'MESH']
    mn = [1e9]*3; mx = [-1e9]*3
    for ob in cands:
        ev = ob.evaluated_get(dg)
        for v in ev.bound_box:
            w = ev.matrix_world @ mathutils.Vector(v)
            for i in range(3):
                mn[i] = min(mn[i], w[i]); mx[i] = max(mx[i], w[i])
    return mn, mx
import mathutils
# L8e fix 2026-11-21: single-largest-mesh bbox at t=0 cropped DaRee (frame mesh was
# HairBase.002, h=0.79m vs ~1.5m figure) and clipped MegamiV25's head (Parvati Mesh
# h=1.28m vs ~1.6m figure). Union over ALL meshes, sampled across the clip so pose
# extremes (raised arms, sprint lean) fit, with margin for the title banner.
mn = [1e9]*3; mx = [-1e9]*3
for k in range(5):
    t_s = T0 + (T1 - T0) * k / 4
    f_s = int(round(t_s * FPS))
    s_mn, s_mx = bbox_union(f_s)
    for i in range(3):
        mn[i] = min(mn[i], s_mn[i]); mx[i] = max(mx[i], s_mx[i])
print("BBOX-UNION mn", [round(v,2) for v in mn], "mx", [round(v,2) for v in mx])
cx, cy, cz = [(mn[i]+mx[i])/2 for i in range(3)]
h = max(mx[2]-mn[2], 0.5)
# NOTE: Blender Z-up; model height is Z. Camera distance from height:
dist = (h/2) / math.tan(math.radians(45/2)) * 1.5
cam_data = bpy.data.cameras.new("cam")
cam_data.sensor_fit = 'VERTICAL'  # angle is the VERTICAL FOV (AUTO fit made it horizontal at 16:9 -> ~26 deg vertical, cropped head/feet)
cam_data.angle = math.radians(45)
cam = bpy.data.objects.new("cam", cam_data); scene.collection.objects.link(cam)
scene.camera = cam
if VIEW == 'side' or VIEW == 'side-knee':
    # profile: camera on the SIDE axis, looking at center (knee height for side-knee)
    look_z = (mn[2] + 0.30*h) if VIEW == 'side-knee' else cz
    side_vec = {'Y': (0, -1), '-Y': (0, 1), 'X': (1, 0), '-X': (-1, 0)}[SIDE]
    off = dist*0.45 if VIEW == 'side-knee' else dist*0.5
    cam_z = 0.55 if VIEW == 'side-knee' else look_z
    cam.location = (cx + side_vec[0]*off, cy + side_vec[1]*off, cam_z)
    direction = mathutils.Vector((cx, cy, look_z)) - cam.location
else:
    cam.location = (cx + dist*0.62, cy - dist*0.72, cz + h*0.12)
    direction = mathutils.Vector((cx, cy, cz)) - cam.location
cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
print("BBOX mn", [round(v,2) for v in mn], "mx", [round(v,2) for v in mx], "cam", [round(v,2) for v in cam.location])
# render frames t0..t1 (output FPS; source action is 30 fps: frame = t*30+1)
n0, n1 = int(round(T0*FPS)), int(round(T1*FPS))
for i, f in enumerate(range(n0, n1+1)):
    t = f / FPS
    out_png = os.path.join(OUT, f"f{i:04d}.png")
    # resume: skip frames already rendered (valid PNG >10KB) — a killed
    # segment restarts from where it stopped instead of re-rendering.
    if os.path.exists(out_png) and os.path.getsize(out_png) > 10000:
        print("SKIP existing", out_png)
        continue
    scene.frame_set(int(round(t*FPS)))
    scene.render.filepath = out_png
    bpy.ops.render.render(write_still=True)
    rr = bpy.data.images.get('Render Result')
    if rr: bpy.data.images.remove(rr)
print("SHOT", OUT, "frames", n1-n0+1)
