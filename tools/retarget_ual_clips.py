#!/usr/bin/env python3
"""Retarget UAL clips onto Pond's rig — v3, pivot-correct absolute
rotation transfer.

History: v1 copied pose-local quaternions (wrong: the rigs' bone
rolls differ). v2 applied the donor's full armature-space delta
matrix D = Pose*Rest^-1 to the target rest matrix — wrong lever arm:
D rotates about the armature ORIGIN, so Pond's horizontal T-pose arms
were flung outward and bogus per-bone location keys stretched every
chain (proof render v2: arms/hair exploded).

v3: only the donor bone's armature-space ROTATION change is
transferred, applied about the TARGET bone's own head pivot:
  Q  = R(Pose_donor) * R(Rest_donor)^-1          (armature space)
  PT = T(head_target) * Q * T(-head_target) * Rest_target
Local bases are extracted in closed form against the parent's
desired matrix; ONLY mapped bones are keyframed, and location is
keyframed ONLY for the hips bone (scaled by hips-height ratio).
Donor forearm/shin deltas split across Pond's Elbow+forearm /
Knee+shin pairs by absolute targets (half delta at the intermediate
joint, full at the end joint). Real keyframes; no hand posing.
"""
import bpy
from mathutils import Matrix, Quaternion, Vector

import sys
_args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
DONOR = _args[0] if len(_args) > 0 else 'content/animations/ual_standard.glb'
TARGET = _args[1] if len(_args) > 1 else 'examples/pond/Pond.glb'
OUT = _args[2] if len(_args) > 2 else 'Pond_retargeted.glb'

MAP = {
    'spine': ('DEF-hips', 1.0), 'spine.001': ('DEF-spine.001', 1.0),
    'spine.002': ('DEF-spine.002', 1.0), 'spine.003': ('DEF-spine.003', 1.0),
    'spine.004': ('DEF-neck', 1.0), 'spine.005': ('DEF-head', 1.0),
}
for s in ('L', 'R'):
    MAP.update({
        'shoulder.' + s: ('DEF-shoulder.' + s, 1.0),
        'upper_arm.' + s: ('DEF-upper_arm.' + s, 1.0),
        'Elbow.' + s: ('DEF-forearm.' + s, 0.5),
        'forearm.' + s: ('DEF-forearm.' + s, 1.0),
        'hand.' + s: ('DEF-hand.' + s, 1.0),
        'thigh.' + s: ('DEF-thigh.' + s, 1.0),
        'Knee.' + s: ('DEF-shin.' + s, 0.5),
        'shin.' + s: ('DEF-shin.' + s, 1.0),
        'foot.' + s: ('DEF-foot.' + s, 1.0),
        'toe.' + s: ('DEF-toe.' + s, 1.0),
    })
    for f in ('f_index.01', 'f_index.02', 'f_index.03', 'f_middle.01', 'f_middle.02', 'f_middle.03',
              'f_pinky.01', 'f_pinky.02', 'f_pinky.03', 'f_ring.01', 'f_ring.02', 'f_ring.03',
              'thumb.01', 'thumb.02', 'thumb.03'):
        MAP[f + '.' + s] = ('DEF-' + f + '.' + s, 1.0)
CLIPS = [('Idle_Loop', 'PondIdle'), ('Walk_Loop', 'PondWalk')]
IDENT_Q = Quaternion((1, 0, 0, 0))

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=DONOR)
donor = next(o for o in bpy.context.scene.objects if o.type == 'ARMATURE')
donor_actions = {a.name: a for a in bpy.data.actions}
donor_rest = {b.name: b.matrix_local.copy() for b in donor.data.bones}
donor_rest_q = {n: m.to_quaternion() for n, m in donor_rest.items()}
bpy.ops.import_scene.gltf(filepath=TARGET)
target = next(o for o in bpy.context.scene.objects if o.type == 'ARMATURE' and o != donor)
tgt_rest = {b.name: b.matrix_local.copy() for b in target.data.bones}
topo = sorted(target.data.bones, key=lambda b: len(b.parent_recursive))
dh = donor_rest['DEF-hips'].translation.length
th = tgt_rest['spine'].translation.length
loc_scale = (th / dh) if dh else 1.0
print('hips loc scale', round(loc_scale, 3))
print('UNMAPPED:', [(t, d) for t, (d, f) in MAP.items() if t not in tgt_rest or d not in donor_rest])

scene = bpy.context.scene
for donor_clip, out_name in CLIPS:
    act = donor_actions[donor_clip]
    donor.animation_data_create(); donor.animation_data.action = act
    f0, f1 = int(act.frame_range[0]), int(act.frame_range[1])
    new = bpy.data.actions.new(out_name)
    target.animation_data_create(); target.animation_data.action = new
    rest_hips_t = donor_rest['DEF-hips'].translation.copy()
    for f in range(f0, f1 + 1):
        scene.frame_set(f); bpy.context.view_layer.update()
        # donor armature-space rotation deltas + hips translation delta
        dq = {}
        for tname, (dname, frac) in MAP.items():
            q = donor.pose.bones[dname].matrix.to_quaternion() @ donor_rest_q[dname].inverted()
            if frac < 1.0: q = IDENT_Q.slerp(q, frac)
            dq[tname] = q
        hips_dt = (donor.pose.bones['DEF-hips'].matrix.translation - rest_hips_t) * loc_scale
        PT = {}
        for b in topo:
            RT = tgt_rest[b.name]
            if b.name in dq:
                head = RT.translation
                rot = Matrix.LocRotScale(head, dq[b.name], Vector((1, 1, 1))) @ \
                      Matrix.LocRotScale(-head, IDENT_Q, Vector((1, 1, 1)))
                PT[b.name] = rot @ RT
                if b.name == 'spine':
                    PT[b.name].translation = RT.translation + hips_dt
            elif b.parent is not None:
                PT[b.name] = PT[b.parent.name] @ tgt_rest[b.parent.name].inverted() @ RT
            else:
                PT[b.name] = RT.copy()
        for b in topo:
            if b.name not in MAP: continue
            pb = target.pose.bones[b.name]
            if b.parent is not None:
                basis = tgt_rest[b.name].inverted() @ tgt_rest[b.parent.name] @ PT[b.parent.name].inverted() @ PT[b.name]
            else:
                basis = tgt_rest[b.name].inverted() @ PT[b.name]
            loc, q, _ = basis.decompose()
            pb.rotation_mode = 'QUATERNION'
            pb.rotation_quaternion = q
            pb.keyframe_insert('rotation_quaternion', frame=f - f0)
            if b.name == 'spine':
                pb.location = loc
                pb.keyframe_insert('location', frame=f - f0)
    new.use_fake_user = True
    print('baked', out_name, f0, f1)

KEEP = {'PondStep', 'PondIdle', 'PondWalk'}
for a in list(bpy.data.actions):
    if a.name not in KEEP: bpy.data.actions.remove(a)
print('actions kept:', [a.name for a in bpy.data.actions])
bpy.ops.object.select_all(action='DESELECT'); donor.select_set(True); bpy.ops.object.delete()
for ob in list(bpy.context.scene.objects):
    if ob.type == 'MESH':
        keep = any(m.type == 'ARMATURE' and m.object == target for m in ob.modifiers) or ob.parent == target
        if not keep: bpy.data.objects.remove(ob, do_unlink=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_animations=True,
                          export_animation_mode='ACTIONS', export_skins=True,
                          export_morph=True, export_apply=False)
print('EXPORTED', OUT)
