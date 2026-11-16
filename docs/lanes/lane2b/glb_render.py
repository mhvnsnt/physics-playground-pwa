"""Lane 2B: render Pass 1 still + motion-video frames FROM A SHIPPED PHONE GLB.
Blender 5.2.0 LTS + EEVEE (labelled exactly — never Cycles, never Workbench).
Why import the GLB instead of re-authoring: the video must show the motion
that is actually in the shipped phone file, not a second, different motion.
Usage: blender -b --python glb_render.py -- <in.glb> <outdir> <still_frame> <f_start> <f_end> <step>
  still_frame: frame number for the Pass 1 still (rendered once, PNG).
  f_start..f_end, step: motion-video frames (PNG sequence, joined to mp4
  with ffmpeg 8.1.2 by the caller — ffmpeg is NOT run from inside Blender).
Camera framing is computed from the imported skinned meshes' bounding box
(meshes with >100 verts only, so a stray ground plane does not widen the
frame). Material state is NOT changed: what renders is what the GLB carries
(clay/plain/textured as labelled by the caller in the report, never upgraded
in words here).
Source .blend files are untouched; this script only reads the GLB.
"""
import bpy, os, sys, math

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
GLB, OUTDIR, STILL, F0, F1, STEP = argv[0], argv[1], int(argv[2]), int(argv[3]), int(argv[4]), int(argv[5])
os.makedirs(OUTDIR, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
# Set fps BEFORE import: the glTF importer converts animation seconds to
# frames at the scene fps, and the phone clips are 30 fps (frame 1 = 0.033 s,
# frame 85 = 2.833 s). Without this, frame numbers in the render would not
# match the clip frame numbers in the report.
bpy.context.scene.render.fps = 30
bpy.ops.import_scene.gltf(filepath=GLB)
print("RENDER_GLB", GLB, flush=True)
meshes = [o for o in bpy.data.objects if o.type == 'MESH' and len(o.data.vertices) > 100]
print("RENDER_MESHES", [(m.name, len(m.data.vertices)) for m in meshes], flush=True)
# World bbox over skinned meshes
import mathutils
mn = [1e9, 1e9, 1e9]; mx = [-1e9, -1e9, -1e9]
for m in meshes:
    for c in m.bound_box:
        w = m.matrix_world @ mathutils.Vector(c)
        for i in range(3):
            mn[i] = min(mn[i], w[i]); mx[i] = max(mx[i], w[i])
print("RENDER_BBOX", mn, mx, flush=True)
cx, cy, cz = [(mn[i] + mx[i]) / 2 for i in range(3)]
height = mx[2] - mn[2]
width = mx[0] - mn[0]
print("RENDER_CENTER", [cx, cy, cz], "height", height, "width", width, flush=True)
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE'
sc.eevee.taa_render_samples = 16
sc.render.resolution_x, sc.render.resolution_y = 480, 640
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'
# BRIGHT-LIGHTING RULE (Jay 2026-11-03 ~12:02): bright, well-lit, plain
# background, subject clearly visible — never dark/moody. Near-white plain
# world + key sun + opposite fill sun, so no side of the subject is dark.
bpy.ops.object.light_add(type='SUN', location=(3, 5, 4))
bpy.context.active_object.data.energy = 3.0
bpy.ops.object.light_add(type='SUN', location=(-3, -5, 4))
bpy.context.active_object.data.energy = 1.5
world = bpy.data.worlds.new("L2B_World")
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
if bg:
    bg.inputs[0].default_value = (0.95, 0.95, 0.95, 1.0)
    bg.inputs[1].default_value = 1.0
sc.world = world
# Camera: in front (-Y side), aimed at the bbox centre, distance fits height.
dist = (height / 2) / math.tan(math.radians(25)) * 1.3
cam_loc = (cx, cy - dist, cz + height * 0.1)
# Point the camera at the centre: track-to via rotation computed from direction.
bpy.ops.object.camera_add(location=cam_loc)
cam = bpy.context.active_object
direction = mathutils.Vector((cx, cy, cz)) - mathutils.Vector(cam_loc)
rot = direction.to_track_quat('-Z', 'Y')
cam.rotation_euler = rot.to_euler()
sc.camera = cam
print("RENDER_CAM", cam_loc, "dist", dist, flush=True)
sc.frame_set(STILL)
sc.render.filepath = os.path.join(OUTDIR, "pass1.png")
bpy.ops.render.render(write_still=True)
print("RENDERED_STILL", sc.render.filepath, os.path.getsize(sc.render.filepath), flush=True)
for fr in range(F0, F1 + 1, STEP):
    sc.frame_set(fr)
    sc.render.filepath = os.path.join(OUTDIR, f"frame_{fr:04d}.png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED_FRAME", fr, os.path.getsize(sc.render.filepath), flush=True)
print("GLB_RENDER_DONE", flush=True)
