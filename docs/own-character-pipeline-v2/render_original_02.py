"""Render ORIGINAL-02 proof from original_02.blend. CPU Cycles only,
bright white world, one sun. Grease-pencil objects hidden in-memory only.
Usage: blender -b original_02.blend --python render_original_02.py -- --mode still|motion --frames A B --samples N --res N --outdir DIR
Stills: front (camera 0,0,2.2 looking at chest height) + 3/4 view.
Motion: every frame in range, camera front, action playing.
"""
import bpy, sys, os, math

argv = sys.argv[sys.argv.index("--") + 1:]
mode = argv[argv.index("--mode") + 1] if "--mode" in argv else "still"
f0 = int(argv[argv.index("--frames") + 1]) if "--frames" in argv else 1
f1 = int(argv[argv.index("--frames") + 2]) if "--frames" in argv else 1
samples = int(argv[argv.index("--samples") + 1]) if "--samples" in argv else 32
res = int(argv[argv.index("--res") + 1]) if "--res" in argv else 512
outdir = argv[argv.index("--outdir") + 1] if "--outdir" in argv else "."
os.makedirs(outdir, exist_ok=True)

for obj in bpy.data.objects:
    if obj.type == "GPENCIL":
        obj.hide_render = True

scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = samples
scene.cycles.use_denoising = True
scene.render.resolution_x = res
scene.render.resolution_y = res
scene.render.film_transparent = False
world = bpy.data.worlds.new("BrightWhite") if not bpy.data.worlds else bpy.data.worlds[0]
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
if bg:
    bg.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
    bg.inputs["Strength"].default_value = 1.0
scene.world = world
if "Sun" not in bpy.data.objects:
    bpy.ops.object.light_add(type="SUN", location=(2, -3, 5))
    bpy.data.objects["Sun"].data.energy = 3.0

human = None
best = -1
for obj in bpy.data.objects:
    if obj.type == "MESH" and len(obj.data.vertices) > best:
        human = obj
        best = len(obj.data.vertices)
mid_z = human.dimensions[2] * 0.55

def make_cam(name, loc, rot):
    if name in bpy.data.objects:
        bpy.data.objects.remove(bpy.data.objects[name], do_unlink=True)
    bpy.ops.object.camera_add(location=loc, rotation=rot)
    cam = bpy.context.active_object
    cam.name = name
    return cam

def look_at(cam, target):
    import mathutils
    d = mathutils.Vector(target) - cam.location
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()

if mode == "still":
    for view, loc in (("front", (0, -3.4, mid_z)), ("three_quarter", (2.4, -2.4, mid_z + 0.2))):
        cam = make_cam(f"Cam_{view}", loc, (0, 0, 0))
        look_at(cam, (0, 0, mid_z))
        scene.camera = cam
        scene.frame_set(40)  # smile + head-turn moment
        scene.render.filepath = os.path.join(outdir, f"original02_{view}.png")
        bpy.ops.render.render(write_still=True)
        print(f"STILL {view} -> {scene.render.filepath}")
else:
    cam = make_cam("Cam_front", (0, -3.4, mid_z), (0, 0, 0))
    look_at(cam, (0, 0, mid_z))
    scene.camera = cam
    for f in range(f0, f1 + 1):
        path = os.path.join(outdir, f"f{f:04d}.png")
        if os.path.exists(path):
            print(f"SKIP existing {path}")
            continue
        scene.frame_set(f)
        scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
        print(f"FRAME {f} -> {path}")
print("RENDER DONE")
