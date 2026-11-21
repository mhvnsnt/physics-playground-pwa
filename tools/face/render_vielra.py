"""L3c render driver: drive Vielra.glb DEF bones from the OpenFaceFX transcript
track via the W15 arkit52_vielra.json glb_def mapping, render 1280x720 @30fps
EEVEE with textures, and measure back the chin displacement per frame.

Method (follows the W15 audit probes exactly):
- translate entries: pose_bone.location[axis] += gain_m * weight
  (accumulated across channels that share a bone+axis, then set once)
- rotate entries: pose_bone.rotation_mode='XYZ';
  pose_bone.rotation_euler[axis] += gain_rad * weight
- measured-back: at rest, take the DEF-chin bone head world position and find
  the nearest vertex on the body mesh; per frame report that vertex's world
  displacement in mm (jawOpen_mm = -dZ, chin drops = negative Z).

Usage:
  blender -b --python render_vielra.py -- <glb> <mapping.json> <track.json> <outdir> [first last]
With [first last] given, only that frame range is rendered (test stills).
"""
import bpy, json, sys, os, math
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
glb_path, mapping_path, track_path, outdir = argv[0], argv[1], argv[2], argv[3]
first = int(argv[4]) if len(argv) > 4 else 0
last = int(argv[5]) if len(argv) > 5 else None

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb_path)

# Hide any mesh not parented to the rig (stray importer leftovers, e.g. Icosphere)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
body = next(o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('body of elf'))
hidden = []
for o in bpy.data.objects:
    if o.type == 'MESH' and o.parent is not arm:
        o.hide_render = True
        o.hide_viewport = True
        hidden.append(o.name)
print('HIDDEN non-rig meshes:', hidden)

mapping = json.load(open(mapping_path))['mapping']
track = json.load(open(track_path))
frames = track['frames']
if last is None:
    last = len(frames) - 1
print('frames %d..%d of %d' % (first, last, len(frames)))

AXIS = {'X': 0, 'Y': 1, 'Z': 2}
# Pre-resolve pose bones; report any mapping bone absent from the rig.
missing = set()
plan = []  # (channel, bone_name, mode, axis_idx, gain)
for ch, spec in mapping.items():
    for d in spec.get('glb_def', []):
        if d['bone'] not in arm.pose.bones:
            missing.add(d['bone'])
            continue
        gain = d['gain_m'] if d['mode'] == 'translate' else d['gain_rad']
        plan.append((ch, d['bone'], d['mode'], AXIS[d['axis']], gain))
print('MISSING mapping bones in rig:', sorted(missing) or 'none')
print('plan entries:', len(plan))
# L3e fix: ALL bones the plan ever touches must be reset every frame.
# The old loop reset only bones with a nonzero weight in the CURRENT frame,
# so a bone posed in frame N stayed posed in frame N+1 once its weight hit 0
# (stale-pose leak — jaw/brows would freeze instead of returning to rest).
all_plan_bones = sorted({bone for (_ch, bone, _m, _ax, _g) in plan})

# --- scene: full-figure framing, EEVEE, textures on ---
scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE'
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.fps = 30
scene.render.image_settings.file_format = 'PNG'
scene.eevee.taa_render_samples = 8
# Lean EEVEE (Blender 5.2 EEVEE-Next has no use_bloom/use_ssr/use_gtao attrs —
# verified via dir(scene.eevee); the 4.x names raise AttributeError):
# raytracing + fast-GI off, half-res shadow maps. Textures, lights and
# geometry are untouched; the VM has no GPU and ~1-3 GB free while other
# lanes render, so the first-frame spike is what has been OOM-killing us.
scene.eevee.use_raytracing = False
scene.eevee.use_fast_gi = False
scene.eevee.shadow_resolution_scale = 0.5
world = bpy.data.worlds.new('L3cWorld')
world.use_nodes = True
world.node_tree.nodes['Background'].inputs[0].default_value = (0.32, 0.32, 0.34, 1)
world.node_tree.nodes['Background'].inputs[1].default_value = 1.0
scene.world = world

# ground plane (light grey, receives shadow)
bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 0, 0))
ground = bpy.context.active_object
ground.name = 'L3cGround'
mat = bpy.data.materials.new('L3cGroundMat')
mat.use_nodes = True
mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.55, 0.55, 0.57, 1)
mat.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.9
ground.data.materials.append(mat)

# key sun from front-top-right (camera side), soft fill from camera
sun_data = bpy.data.lights.new('L3cSun', 'SUN')
sun_data.energy = 3.0
sun = bpy.data.objects.new('L3cSun', sun_data)
sun.rotation_euler = (math.radians(50), 0, math.radians(-25))
bpy.context.collection.objects.link(sun)
area_data = bpy.data.lights.new('L3cFill', 'AREA')
area_data.energy = 800.0
area_data.shape = 'DISK'
area_data.size = 2.0
area = bpy.data.objects.new('L3cFill', area_data)
area.location = (0, -2.4, 1.2)
area.rotation_euler = (math.radians(80), 0, 0)
bpy.context.collection.objects.link(area)

# camera: front (-Y), full figure (1.58 m tall) at 32 mm
# (35 mm gave only 1.50 m vertical coverage at 2.6 m — the 1.58 m maid-set top
# would clip; 32 mm gives 1.64 m, covering 0.01..1.58 with margin)
cam_data = bpy.data.cameras.new('L3cCam')
cam_data.lens = 32
cam = bpy.data.objects.new('L3cCam', cam_data)
cam.location = (0, -2.6, 0.85)
bpy.context.collection.objects.link(cam)
scene.camera = cam
target = Vector((0, 0, 0.79))
direction = target - cam.location
cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()

# --- chin landmark vertex (rest pose) ---
dg = bpy.context.evaluated_depsgraph_get()
chin_pb = arm.pose.bones['DEF-chin']
chin_rest = arm.matrix_world @ chin_pb.head
eval_body = body.evaluated_get(dg)
mw = body.matrix_world
best_i, best_d = None, 1e9
for v in eval_body.data.vertices:
    w = mw @ v.co
    d = (w - chin_rest).length
    if d < best_d:
        best_d, best_i = d, v.index
print('chin landmark: DEF-chin head world', tuple(round(x, 4) for x in chin_rest),
      'nearest body vertex', best_i, 'dist %.4f m' % best_d)
rest_world = mw @ eval_body.data.vertices[best_i].co

os.makedirs(outdir, exist_ok=True)
out_frames = []
for fi in range(first, last + 1):
    fr = frames[fi]
    w = fr['weights']
    loc = {}
    rot = {}
    for ch, bone, mode, ax, gain in plan:
        val = w.get(ch, 0.0)
        if not val:
            continue
        if mode == 'translate':
            loc.setdefault(bone, [0.0, 0.0, 0.0])[ax] += gain * val
        else:
            rot.setdefault(bone, [0.0, 0.0, 0.0])[ax] += gain * val
    # reset ALL planned bones every frame (L3e stale-pose fix), then apply
    # the accumulated pose for this frame only
    for bone in all_plan_bones:
        pb = arm.pose.bones[bone]
        pb.location = (0, 0, 0)
        pb.rotation_mode = 'XYZ'
        pb.rotation_euler = (0, 0, 0)
    for bone, v in loc.items():
        arm.pose.bones[bone].location = v
    for bone, v in rot.items():
        arm.pose.bones[bone].rotation_euler = v
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    eval_body = body.evaluated_get(dg)
    cw = body.matrix_world @ eval_body.data.vertices[best_i].co
    d = cw - rest_world
    jaw_mm = -d.z * 1000.0
    out_frames.append({
        'frame': fi,
        't': fr['t'],
        'weights': w,
        'measured': {
            'jawOpen_mm': round(jaw_mm, 3),
            'chin_dy_mm': round(d.y * 1000.0, 3),
            'chin_dz_mm': round(d.z * 1000.0, 3),
        },
    })
    scene.render.filepath = os.path.join(outdir, 'f%04d.png' % fi)
    bpy.ops.render.render(write_still=True)
    if fi % 24 == 0 or fi == last:
        print('rendered frame %d jawOpen %.3f -> chin %.2f mm down, %.2f mm fwd'
              % (fi, w.get('jawOpen', 0), jaw_mm, d.y * 1000.0))

# summary + jaw-direction anatomy gate
jaw_vals = [(f['weights'].get('jawOpen', 0), f['measured']['jawOpen_mm']) for f in out_frames]
hi = [mm for (jo, mm) in jaw_vals if jo > 0.5]
summary = {
    'frames': len(out_frames),
    'max_jawOpen_applied': max(jo for jo, _ in jaw_vals),
    'max_jawOpen_measured_mm': max(mm for _, mm in jaw_vals),
    'mean_measured_mm_at_jawOpen_gt_0.5': (sum(hi) / len(hi)) if hi else None,
    'frames_jawOpen_gt_0.5': len(hi),
    'jaw_direction_gate': 'PASS' if hi and (sum(hi) / len(hi)) > 0 else 'FAIL',
    'note': 'jaw direction gate: chin must move DOWN (-Z) when jawOpen>0.5',
}
print('SUMMARY', json.dumps(summary))
gnm = {
    'meta': {
        'kind': 'openfacefx-vielra-gnm',
        'model': 'Vielra.glb',
        'mapping': 'arkit52_vielra.json glb_def (DEF-bone translation/rotation)',
        'source_track': 'proof/track-transcript.json',
        'fps': 30,
        'frames': len(out_frames),
        'summary': summary,
    },
    'fps': 30,
    'frames': out_frames,
}
def write_retry(path, data, tries=30, delay=10):
    """Write with retries: the sandbox child-write wall (EPERM) flickers —
    a write that fails now may land seconds later. Never lose the track."""
    import time
    last = None
    for i in range(tries):
        try:
            with open(path, 'w') as f:
                f.write(data)
            print('WROTE', path, 'attempt', i + 1)
            return
        except OSError as e:
            last = e
            print('write attempt %d failed: %s — retrying in %ds'
                  % (i + 1, e, delay))
            time.sleep(delay)
    raise last

write_retry(os.path.join(os.path.dirname(outdir.rstrip('/')), 'vielra-gnm-track.json'),
            json.dumps(gnm))
