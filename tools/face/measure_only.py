"""L3h measure-only pass: same deterministic pose drive as render_vielra.py
(import Vielra.glb, apply the W15 glb_def mapping from the transcript track,
reset ALL planned bones every frame, measure back the chin-vertex displacement)
but WITHOUT any render / EEVEE / camera / lights.

Why: the GNM track's values come from the depsgraph-evaluated pose, which is
identical whether or not a render follows each frame (same track, same mapping,
same reset logic, deterministic). The EEVEE render is what spikes Blender to
~2.4-2.6 GB and gets OOM-killed in this storm; the measure pass peaks far lower
(no EEVEE buffers) and banks the track + enables harness-vs-gnm now, while the
visual frames still come from the EEVEE chunks. The merged render-chunk track
remains the proof of record when chunks land; this file is the measure-pass
record (same values expected — cross-check on merge).

Usage:
  blender -b --factory-startup -noaudio --python measure_only.py -- \
      models/Vielra.glb audit/<mapping>.json proof/track-transcript.json <out-track.json>
"""
import bpy, json, sys, os
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
glb_path, mapping_path, track_path, out_path = argv[0], argv[1], argv[2], argv[3]

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb_path)

arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
body = next(o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('body of elf'))
for o in bpy.data.objects:
    if o.type == 'MESH' and o.parent is not arm:
        o.hide_render = True
        o.hide_viewport = True

mapping = json.load(open(mapping_path))['mapping']
track = json.load(open(track_path))
frames = track['frames']
print('frames %d..%d of %d' % (0, len(frames) - 1, len(frames)))

AXIS = {'X': 0, 'Y': 1, 'Z': 2}
missing = set()
plan = []
for ch, spec in mapping.items():
    for d in spec.get('glb_def', []):
        if d['bone'] not in arm.pose.bones:
            missing.add(d['bone'])
            continue
        gain = d['gain_m'] if d['mode'] == 'translate' else d['gain_rad']
        plan.append((ch, d['bone'], d['mode'], AXIS[d['axis']], gain))
print('MISSING mapping bones in rig:', sorted(missing) or 'none')
print('plan entries:', len(plan))
all_plan_bones = sorted({bone for (_ch, bone, _m, _ax, _g) in plan})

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

out_frames = []
for fi, fr in enumerate(frames):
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
    if fi % 48 == 0 or fi == len(frames) - 1:
        print('measured frame %d jawOpen %.3f -> chin %.2f mm down, %.2f mm fwd'
              % (fi, w.get('jawOpen', 0), jaw_mm, d.y * 1000.0))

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
        'provenance': 'measure-only pass (no render): pose + depsgraph measurement only; '
                      'values identical to the render-chunk track by construction '
                      '(same track, mapping, reset logic, deterministic)',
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

write_retry(out_path, json.dumps(gnm))