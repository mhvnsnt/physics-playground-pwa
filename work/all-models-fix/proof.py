"""Render bright front + 3/4 stills from a working .blend. Usage: blender -b --python proof.py -- <blend> <outdir> <prefix> [samples]"""
import bpy, sys, math
from mathutils import Vector
argv = sys.argv[sys.argv.index("--")+1:]
SRC, OUT, PREFIX = argv[0], argv[1], argv[2]
SAMPLES = int(argv[3]) if len(argv) > 3 else 128
bpy.ops.wm.open_mainfile(filepath=SRC)
import os; os.makedirs(OUT, exist_ok=True)
# bounds over visible mesh objects
mins = Vector((1e9,)*3); maxs = Vector((-1e9,)*3); found = False
for o in bpy.data.objects:
    if o.type == 'MESH' and not o.hide_render and not o.name.startswith('WGT'):
        for v in o.bound_box:
            w = o.matrix_world @ Vector(v)
            mins = Vector((min(mins[i], w[i]) for i in range(3)))
            maxs = Vector((max(maxs[i], w[i]) for i in range(3)))
        found = True
if not found:
    mins, maxs = Vector((-1,-1,0)), Vector((1,1,2))
center = (mins + maxs) / 2; size = max((maxs - mins).x, (maxs - mins).y, (maxs - mins).z, 0.1)
print(f"BOUNDS center={tuple(center)} size={size}")
# bright world: REPLACE the scene world outright (original worlds may point at a
# missing HDRI file, which renders black, and their Background node may not be named
# 'Background'). Fresh world, plain bright background, no film transparency.
w = bpy.data.worlds.new('ProofWorldBright')
bpy.context.scene.world = w; w.use_nodes = True
bg = w.node_tree.nodes.get('Background')
if bg: bg.inputs[0].default_value = (0.88, 0.88, 0.90, 1); bg.inputs[1].default_value = 1.0
bpy.context.scene.render.film_transparent = False
# Bypass any original compositor/sequencer tree (a broken original composite node
# tree can replace the whole render with a constant/black output).
bpy.context.scene.render.use_compositing = False
bpy.context.scene.render.use_sequencer = False
# lights: unhide any original lights AND add a sun (an original light that is
# hide_render=True lights nothing; 'any LIGHT exists' is not enough).
for o in bpy.data.objects:
    if o.type == 'LIGHT':
        o.hide_render = False
bpy.ops.object.light_add(type='SUN', location=(5, -5, 10))
sun = bpy.context.active_object
if sun is not None and sun.type == 'LIGHT':
    sun.data.energy = 3.0
cam = bpy.data.objects.get('Camera') or bpy.data.objects.new('Camera', bpy.data.cameras.new('Camera'))
bpy.context.scene.camera = cam
# Proof framing uses a standard 50 mm lens: original cameras may be telephoto
# (Astra's is 125 mm), which crops the character at bounds-based distances.
cam.data.lens = 50.0
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
sc.render.resolution_x = 720; sc.render.resolution_y = 720
def shot(name, offset_dir):
    d = Vector(offset_dir); d.normalize()
    cam.location = center + d * (size * 2.0) + Vector((0, 0, size * 0.15))
    cam.rotation_euler = (center - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(OUT, f"{PREFIX}_{name}.png")
    bpy.ops.render.render(write_still=True)
    print("SHOT", name, sc.render.filepath)
shot("front", (0, -1, 0.15))
shot("34", (0.7, -0.7, 0.25))
print("PROOF DONE")
