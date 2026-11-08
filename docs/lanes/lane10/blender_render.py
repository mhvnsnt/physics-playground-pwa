# Lane 10 render v2: BRIGHT lighting, plain light-grey background, Eevee.
# Usage: blender -b --python blender_render.py -- <input> <outdir> <action|EMPTY> <still|motion> [bonemap.json|EMPTY] [front|back]
# - still: 720x720 single frame, rest pose (or action frame 1 if action given).
# - motion + action: renders every frame of the clip (clip = file's own action, labelled FILE-CLIP/RETARGETED in docs).
# - motion + EMPTY: AUTHORED walk-in-place, 31 frames: legs opposite, arms opposite legs,
#   relaxed elbows (slight outward offset), hip sway + weight shift, head turn, breathing bob.
#   Jiggle is NOT baked here; jiggle tuning numbers are reported separately and never auto-applied.
# - bonemap.json: {"root":..,"spine":..,"head":..,"armL":..,"armR":..,"legL":..,"legR":..,
#                  "leg_axis":"x","arm_axis":"x"} — exact pose-bone names for that model's own rig.
#   Missing roles are skipped and logged, never faked with another character's rig.
import bpy, sys, os, math, json, mathutils
args = sys.argv[sys.argv.index('--')+1:]
inp, outdir, action_name, mode = args[0], args[1], args[2], args[3]
bonemap_path = args[4] if len(args) > 4 else 'EMPTY'
cam_side = args[5] if len(args) > 5 else 'front'
clip_step = int(args[6]) if len(args) > 6 else 1
os.makedirs(outdir, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
try:
    if inp.lower().endswith(('.glb', '.gltf')):
        bpy.ops.import_scene.gltf(filepath=inp)
    else:
        bpy.ops.wm.open_mainfile(filepath=inp)
except Exception as e:
    print('OPEN-ERROR (continuing with what loaded):', e)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 64 if mode == 'still' else 8
scene.cycles.max_bounces = 2
scene.cycles.diffuse_bounces = 2
scene.cycles.glossy_bounces = 1
scene.cycles.transparent_max_bounces = 1
scene.cycles.transmission_bounces = 0
scene.cycles.use_denoising = False
scene.render.use_simplify = True
scene.render.simplify_subdivision = 0
scene.render.film_transparent = False
if mode == 'still':
    scene.render.resolution_x = 720; scene.render.resolution_y = 720
else:
    scene.render.resolution_x = 480; scene.render.resolution_y = 480
world = bpy.data.worlds.new('Lane10Bright')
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
for im in bpy.data.images:
    try:
        if im.size[0] > 1024 or im.size[1] > 1024:
            im.scale(1024, 1024)
    except Exception:
        pass
# Hide the 42-vert Icosphere export artefact (not a character part) so it cannot float in frame.
for o in bpy.data.objects:
    if o.name == 'Icosphere' or o.name.startswith('WGT-') or o.name.startswith('WGT-rig'):
        o.hide_render = True
meshes = [o for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render]
if not meshes:
    raise SystemExit('no meshes')
mins = [1e9]*3; maxs = [-1e9]*3
for o in meshes:
    for c in o.bound_box:
        w = o.matrix_world @ mathutils.Vector(c)
        for i in range(3):
            mins[i] = min(mins[i], w[i]); maxs[i] = max(maxs[i], w[i])
center = [(mins[i]+maxs[i])/2 for i in range(3)]
size = max(maxs[i]-mins[i] for i in range(3))
print('BBOX center', center, 'size', size, flush=True)
cam_data = bpy.data.cameras.new('Cam'); cam_data.lens = 50
cam = bpy.data.objects.new('Cam', cam_data); scene.collection.objects.link(cam)
scene.camera = cam
dist = size * 1.5 + 0.3
ysign = -1 if cam_side == 'front' else 1
cam.location = (center[0], center[1] + ysign*dist, center[2] + size*0.25)
d = mathutils.Vector(center) - cam.location
cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
arms = [o for o in bpy.data.objects if o.type == 'ARMATURE']
print('ARMATURES', [(a.name, len(a.data.bones)) for a in arms], flush=True)
def action_frames(act):
    fr = []
    for layer in getattr(act, 'layers', []):
        for strip in layer.strips:
            for slot in getattr(act, 'slots', []):
                try: cb = strip.channelbag(slot)
                except Exception: continue
                if cb:
                    for fc in cb.fcurves:
                        for kp in fc.keyframe_points: fr.append(kp.co[0])
    return fr
act = None
if action_name and action_name != 'EMPTY':
    act = bpy.data.actions.get(action_name)
    print('ACTION requested', action_name, 'found', bool(act))
    if act:
        for a in arms:
            if not a.animation_data: a.animation_data_create()
            a.animation_data.action = act
bonemap = {}
if bonemap_path and bonemap_path != 'EMPTY':
    bonemap = json.load(open(bonemap_path))
    print('BONEMAP', bonemap)
log = {'bbox_center': center, 'bbox_size': size, 'armatures': [(a.name, len(a.data.bones)) for a in arms], 'action': action_name, 'bonemap': bonemap, 'used': {}, 'missing': []}
def swing_vec(axis, amp):
    return {'x': (amp, 0, 0), 'y': (0, amp, 0), 'z': (0, 0, amp)}[axis]
if mode == 'motion' and not act:
    leg_axis = bonemap.get('leg_axis', 'x'); arm_axis = bonemap.get('arm_axis', 'x')
    scene.frame_start = 1; scene.frame_end = 31
    for a in arms:
        pb = a.pose.bones
        def get(role):
            n = bonemap.get(role)
            if n and n in pb: return pb[n]
            return None
        roles = {}
        for role in ['root', 'spine', 'head', 'armL', 'armR', 'legL', 'legR']:
            b = get(role)
            if b: roles[role] = b
            else: log['missing'].append(role)
        log['used'][a.name] = list(roles.keys())
        # Rigify IK/FK switch: FK keys are ignored while IK_FK == 0 (IK mode).
        # Set the limb-parent switches to FK (1.0) before keying, when listed.
        for sw in bonemap.get('ik_fk_bones', []):
            if sw in pb:
                try:
                    pb[sw]['IK_FK'] = bonemap.get('ik_fk_value', 1.0)
                    scene.frame_set(1)
                    pb[sw].keyframe_insert('["IK_FK"]')
                    print('FK-SWITCH', sw, '->', bonemap.get('ik_fk_value', 1.0), flush=True)
                except Exception as e:
                    print('FK-SWITCH-FAIL', sw, e, flush=True)
        for f in range(1, 32):
            t = (f-1)/30.0; ph = t * 2 * math.pi
            scene.frame_set(f)
            if 'root' in roles:
                b = roles['root']; b.location = mathutils.Vector((0, 0, 0.02*math.sin(ph*2)))
                b.rotation_mode = 'XYZ'; b.rotation_euler = (0.03*math.sin(ph*2), 0.05*math.sin(ph), 0)
                b.keyframe_insert('location'); b.keyframe_insert('rotation_euler')
            if 'spine' in roles:
                b = roles['spine']; b.rotation_mode = 'XYZ'
                b.rotation_euler = (0.04*math.sin(ph*2), 0.06*math.sin(ph), 0)
                b.keyframe_insert('rotation_euler')
            if 'legL' in roles:
                b = roles['legL']; b.rotation_mode = 'XYZ'; b.rotation_euler = swing_vec(leg_axis, 0.45*math.sin(ph)); b.keyframe_insert('rotation_euler')
            if 'legR' in roles:
                b = roles['legR']; b.rotation_mode = 'XYZ'; b.rotation_euler = swing_vec(leg_axis, 0.45*math.sin(ph+math.pi)); b.keyframe_insert('rotation_euler')
            if 'armL' in roles:
                b = roles['armL']; b.rotation_mode = 'XYZ'
                v = swing_vec(arm_axis, 0.35*math.sin(ph+math.pi)); b.rotation_euler = (v[0], v[1], v[2] + 0.15); b.keyframe_insert('rotation_euler')
            if 'armR' in roles:
                b = roles['armR']; b.rotation_mode = 'XYZ'
                v = swing_vec(arm_axis, 0.35*math.sin(ph)); b.rotation_euler = (v[0], v[1], v[2] - 0.15); b.keyframe_insert('rotation_euler')
            if 'head' in roles:
                b = roles['head']; b.rotation_mode = 'XYZ'; b.rotation_euler = (0, 0.12*math.sin(ph*0.5), 0); b.keyframe_insert('rotation_euler')
if mode == 'still':
    scene.frame_set(1)
    scene.render.filepath = os.path.join(outdir, 'pass1.png')
    bpy.ops.render.render(write_still=True)
    print('STILL', scene.render.filepath, flush=True)
else:
    if act:
        fr = action_frames(act)
        if fr:
            scene.frame_start = int(math.floor(min(fr))); scene.frame_end = int(math.ceil(max(fr)))
        print('CLIP frames', scene.frame_start, scene.frame_end)
    for f in range(scene.frame_start, scene.frame_end+1, clip_step):
        scene.frame_set(f)
        scene.render.filepath = os.path.join(outdir, f'f{f:04d}.png')
        if os.path.exists(scene.render.filepath):
            print('SKIP existing', scene.render.filepath, flush=True)
            continue
        bpy.ops.render.render(write_still=True)
    print('MOTION frames rendered', len(range(scene.frame_start, scene.frame_end+1, clip_step)), flush=True)
json.dump(log, open(os.path.join(outdir, 'render_log.json'), 'w'), indent=1)
