# Blender-first reference render: CYCLES, bright, plain light-grey background,
# denoising ON, NO image downscaling (prior proof renders downscaled to 1024
# and used 8 samples / no denoise for motion - that is what looked flat/grainy).
# Usage: blender -b -t 2 --python render_blenderfirst.py -- <input> <outdir> <still|motion>
import bpy, sys, os, math, json, mathutils
args = sys.argv[sys.argv.index('--')+1:]
inp, outdir, mode = args[0], args[1], args[2]
os.makedirs(outdir, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
if inp.lower().endswith(('.glb', '.gltf')):
    bpy.ops.import_scene.gltf(filepath=inp)
else:
    bpy.ops.wm.open_mainfile(filepath=inp)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 128 if mode == 'still' else 32
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 4
scene.cycles.diffuse_bounces = 2
scene.cycles.glossy_bounces = 2
scene.render.use_simplify = True
scene.render.simplify_subdivision = 0
scene.render.film_transparent = False
scene.render.resolution_x = 720 if mode == 'still' else 480
scene.render.resolution_y = 720 if mode == 'still' else 480
world = bpy.data.worlds.new('Bright')
world.use_nodes = True
nt = world.node_tree
bg = nt.nodes.new('ShaderNodeBackground')
bg.inputs['Color'].default_value = (0.92, 0.92, 0.93, 1.0)
bg.inputs['Strength'].default_value = 1.0
out = nt.nodes.get('World Output') or nt.nodes.new('ShaderNodeOutputWorld')
nt.links.new(bg.outputs['Background'], out.inputs['Surface'])
scene.world = world
def area(name, energy, loc, rot):
    bpy.ops.object.light_add(type='AREA', location=loc)
    l = bpy.context.active_object; l.name = name
    l.data.energy = energy; l.data.size = 3.0; l.rotation_euler = rot
    return l
area('Key', 300, (3, -4, 4), (math.radians(60), 0, math.radians(35)))
area('Fill', 150, (-4, -3, 3), (math.radians(60), 0, math.radians(-40)))
area('Rim', 100, (0, 4, 5), (math.radians(-120), 0, 0))
sun_data = bpy.data.lights.new('SunBright', 'SUN'); sun_data.energy = 2.0
sun = bpy.data.objects.new('SunBright', sun_data); scene.collection.objects.link(sun)
sun.location = (2, -3, 6); sun.rotation_euler = (math.radians(50), 0, math.radians(20))
for o in bpy.data.objects:
    if o.name == 'Icosphere' or o.name.startswith('WGT-'):
        o.hide_render = True
meshes = [o for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render]
mins = [1e9]*3; maxs = [-1e9]*3
for o in meshes:
    for c in o.bound_box:
        w = o.matrix_world @ mathutils.Vector(c)
        for i in range(3):
            mins[i] = min(mins[i], w[i]); maxs[i] = max(maxs[i], w[i])
center = [(mins[i]+maxs[i])/2 for i in range(3)]
size = max(maxs[i]-mins[i] for i in range(3))
cam_data = bpy.data.cameras.new('Cam'); cam_data.lens = 50
cam = bpy.data.objects.new('Cam', cam_data); scene.collection.objects.link(cam)
scene.camera = cam
dist = size * 1.5 + 0.3
cam.location = (center[0], center[1] - dist, center[2] + size*0.25)
d = mathutils.Vector(center) - cam.location
cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
arms = [o for o in bpy.data.objects if o.type == 'ARMATURE']
print('ARMATURES', [(a.name, len(a.data.bones)) for a in arms], 'IMAGES',
      [(im.name, im.size[0], im.size[1]) for im in bpy.data.images], flush=True)
bonemap = {'root': 'Hips', 'spine': 'Spine1', 'head': 'Head', 'armL': 'LeftArm',
           'armR': 'RightArm', 'legL': 'LeftUpLeg', 'legR': 'RightUpLeg',
           'leg_axis': 'x', 'arm_axis': 'x'}
if mode == 'still':
    scene.frame_set(1)
    scene.render.filepath = os.path.join(outdir, 'pass1.png')
    bpy.ops.render.render(write_still=True)
    print('STILL', scene.render.filepath, flush=True)
else:
    scene.frame_start = 1; scene.frame_end = 31
    for a in arms:
        pb = a.pose.bones
        def get(role):
            n = bonemap.get(role)
            return pb[n] if n and n in pb else None
        roles = {r: get(r) for r in ['root', 'spine', 'head', 'armL', 'armR', 'legL', 'legR']}
        roles = {k: v for k, v in roles.items() if v}
        for f in range(1, 32):
            t = (f-1)/30.0; ph = t * 2 * math.pi
            scene.frame_set(f)
            if 'root' in roles:
                b = roles['root']; b.location = mathutils.Vector((0, 0, 0.02*math.sin(ph*2)))
                b.rotation_mode = 'XYZ'; b.rotation_euler = (0.03*math.sin(ph*2), 0.05*math.sin(ph), 0)
                b.keyframe_insert('location'); b.keyframe_insert('rotation_euler')
            if 'spine' in roles:
                b = roles['spine']; b.rotation_mode = 'XYZ'
                b.rotation_euler = (0.04*math.sin(ph*2), 0.06*math.sin(ph), 0); b.keyframe_insert('rotation_euler')
            if 'legL' in roles:
                b = roles['legL']; b.rotation_mode = 'XYZ'; b.rotation_euler = (0.45*math.sin(ph), 0, 0); b.keyframe_insert('rotation_euler')
            if 'legR' in roles:
                b = roles['legR']; b.rotation_mode = 'XYZ'; b.rotation_euler = (0.45*math.sin(ph+math.pi), 0, 0); b.keyframe_insert('rotation_euler')
            if 'armL' in roles:
                b = roles['armL']; b.rotation_mode = 'XYZ'; b.rotation_euler = (0.35*math.sin(ph+math.pi), 0, 0.15); b.keyframe_insert('rotation_euler')
            if 'armR' in roles:
                b = roles['armR']; b.rotation_mode = 'XYZ'; b.rotation_euler = (0.35*math.sin(ph), 0, -0.15); b.keyframe_insert('rotation_euler')
            if 'head' in roles:
                b = roles['head']; b.rotation_mode = 'XYZ'; b.rotation_euler = (0, 0.12*math.sin(ph*0.5), 0); b.keyframe_insert('rotation_euler')
    for f in range(1, 32):
        scene.frame_set(f)
        scene.render.filepath = os.path.join(outdir, f'f{f:04d}.png')
        bpy.ops.render.render(write_still=True)
    print('MOTION done', flush=True)
