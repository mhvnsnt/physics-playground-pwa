import bpy, os
from mathutils import Vector
D = "/home/hatch/workspace/all-models-fix/astra"
bpy.ops.wm.open_mainfile(filepath=D+"/astra_work.blend")
# proof environment (bright world, sun, no compositor/sequencer)
w = bpy.data.worlds.new('ProofWorldBright')
bpy.context.scene.world = w; w.use_nodes = True
bg = w.node_tree.nodes.get('Background')
if bg: bg.inputs[0].default_value = (0.88, 0.88, 0.90, 1); bg.inputs[1].default_value = 1.0
bpy.context.scene.render.film_transparent = False
bpy.context.scene.render.use_compositing = False
bpy.context.scene.render.use_sequencer = False
for o in bpy.data.objects:
    if o.type == 'LIGHT': o.hide_render = False
bpy.ops.object.light_add(type='SUN', location=(5, -5, 10))
sun = bpy.context.active_object
if sun is not None and sun.type == 'LIGHT': sun.data.energy = 3.0
# unhide the full restored set (outfit + secondary rigs) for the motion render
for _o in bpy.data.objects:
    if _o.type in ('MESH', 'ARMATURE'):
        _o.hide_render = False
# PoseLib action on the armature, frames 1-5 (original poses, NOT authored life)
arm = bpy.data.objects['Armature_Astra']
arm.animation_data_create()
arm.animation_data.action = bpy.data.actions['PoseLib']
# frame camera from character bounds (no WGT), 50 mm, front view
mins = Vector((1e9,)*3); maxs = Vector((-1e9,)*3)
for o in bpy.data.objects:
    if o.type == 'MESH' and not o.hide_render and not o.name.startswith('WGT'):
        for v in o.bound_box:
            ww = o.matrix_world @ Vector(v)
            mins = Vector((min(mins[i], ww[i]) for i in range(3)))
            maxs = Vector((max(maxs[i], ww[i]) for i in range(3)))
center = (mins + maxs) / 2; size = max((maxs - mins).x, (maxs - mins).y, (maxs - mins).z, 0.1)
cam = bpy.data.objects['Camera']; cam.data.lens = 50.0
d = Vector((0, -1, 0.15)); d.normalize()
cam.location = center + d * (size * 2.0) + Vector((0, 0, size * 0.15))
cam.rotation_euler = (center - cam.location).to_track_quat('-Z', 'Y').to_euler()
bpy.context.scene.camera = cam
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = 32; sc.cycles.use_denoising = True
sc.render.resolution_x = 720; sc.render.resolution_y = 720
sc.frame_start = 1; sc.frame_end = 5
os.makedirs(D+"/poselib_frames", exist_ok=True)
sc.render.filepath = D+"/poselib_frames/p_"
bpy.ops.render.render(animation=True)
print("POSELIB MOTION DONE")
