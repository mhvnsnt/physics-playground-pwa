#!/usr/bin/env python3
"""Retarget UAL clips onto Adri's rig — same v3 pivot-correct absolute
rotation transfer as tools/retarget_ual_clips.py (PR #67, Pond), with a
mapping for Adri's rig.

Why a sibling tool: Adri's deform rig is a full Rigify export (727 bones:
DEF deform chain + ORG/MCH/control bones + a Genesis-style face and
anatomy bone set) whose DEF bones are NAMED like the donor's but whose
node hierarchy differs from Pond's game rig:

  - Her DEF spine chain (DEF-spine .. DEF-spine.007) hangs under the
    parentless bone 'root'; the whole face (jaw, teeth, eyes, tongue,
    brows, lids, lips) and the pelvis anatomy descend from it, so the
    chain must be keyed through DEF-spine.005 (donor head) with .006 /
    .007 keyed on the same head delta (they carry most of the head's
    skin weight; .007 alone ~1,352 weight units).
  - Her arm/leg DEF bones hang under the control branch rooted at the
    parentless bone 'MCH-torso.parent' (via ORG-shoulder / ORG-spine).
    The v3 basis extraction is hierarchy-agnostic (desired matrices are
    composed in armature space along the real parent chain), so the
    same math applies unchanged.
  - Root/hips translation (walk bob) is keyed as LOCATION on the two
    parentless branch roots ('root', 'MCH-torso.parent') instead of on
    a spine bone: both branches then inherit the same bob through the
    PT composition while every bone's rotation stays exact.
  - Segment (.001) bones are real deform bones on her rig (DEF-thigh
    .001 carries more skin weight than DEF-thigh). They are keyed with
    their segment's full armature-space delta (near-rigid follow), and
    the donor elbow/knee bend is split 0.5/1.0 across her forearm/shin
    bone pairs exactly like Pond's Elbow/forearm and Knee/shin pairs.

Transfer method — swing-twist rest compensation (differs from PR #67's
raw delta, deliberately): the raw armature-space delta
Q = R_pose * R_rest^-1 rotates the TARGET's rest direction by the
donor's full delta. That is only correct when both rigs share a rest
pose. UAL's rest is a T-pose (upper-arm rest direction = pure +X);
Adri's rest is an A-pose (upper-arm rest direction already lowered
~48 deg). Raw transfer therefore double-lowers her arms — measured
(bone Y-axis of the evaluated pose): her left upper arm landed at
x=-0.42 (swung across behind her back) instead of the donor's posed
x=+0.38, while her thighs landed correctly (their rest directions
match the donor's to a few degrees). With the swing-twist transfer
below, her evaluated upper-arm and thigh directions equal the donor's
posed directions at every sampled frame of both clips.
Fix: decompose the donor delta into swing (minimal arc, rest dir ->
posed dir) + twist (signed angle about the posed dir). The target
delta re-aims the swing at the TARGET's rest direction — so every
mapped bone lands exactly on the donor's posed direction with the
donor's twist — and slerps for split bones as before. Where rest
directions are equal this reduces exactly to the v3 delta.
DEF-pelvis.L/R are intentionally NOT mapped: they carry no skin
weight on her rig (verified by weight audit) and have no donor
counterpart direction.

Only mapped bones are keyframed; nothing is hand posed — every keyframe
is donor data transferred mathematically. Her authored clip
(AUTHORED_idle_60), rig, mesh, morphs and face bones are kept as-is.
"""
import math

import bpy
from mathutils import Matrix, Quaternion, Vector

import sys
_args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
DONOR = _args[0] if len(_args) > 0 else 'content/animations/ual_standard.glb'
TARGET = _args[1] if len(_args) > 1 else 'examples/adri/Adri.glb'
OUT = _args[2] if len(_args) > 2 else 'Adri_retargeted.glb'

MAP = {
    'DEF-spine': ('DEF-hips', 1.0),
    'DEF-spine.001': ('DEF-spine.001', 1.0),
    'DEF-spine.002': ('DEF-spine.002', 1.0),
    'DEF-spine.003': ('DEF-spine.003', 1.0),
    'DEF-spine.004': ('DEF-neck', 1.0),
    'DEF-spine.005': ('DEF-head', 1.0),
    'DEF-spine.006': ('DEF-head', 1.0),
    'DEF-spine.007': ('DEF-head', 1.0),
}
for s in ('L', 'R'):
    MAP.update({
        'DEF-shoulder.' + s: ('DEF-shoulder.' + s, 1.0),
        'DEF-upper_arm.' + s: ('DEF-upper_arm.' + s, 1.0),
        'DEF-upper_arm.' + s + '.001': ('DEF-upper_arm.' + s, 1.0),
        'DEF-forearm.' + s: ('DEF-forearm.' + s, 0.5),
        'DEF-forearm.' + s + '.001': ('DEF-forearm.' + s, 1.0),
        'DEF-hand.' + s: ('DEF-hand.' + s, 1.0),
        'DEF-thigh.' + s: ('DEF-thigh.' + s, 1.0),
        'DEF-thigh.' + s + '.001': ('DEF-thigh.' + s, 1.0),
        'DEF-shin.' + s: ('DEF-shin.' + s, 0.5),
        'DEF-shin.' + s + '.001': ('DEF-shin.' + s, 1.0),
        'DEF-foot.' + s: ('DEF-foot.' + s, 1.0),
        'DEF-toe.' + s: ('DEF-toe.' + s, 1.0),
    })
    for i in ('01', '02', '03', '04'):
        MAP['DEF-palm.' + i + '.' + s] = ('DEF-hand.' + s, 1.0)
    for f in ('f_index.01', 'f_index.02', 'f_index.03', 'f_middle.01', 'f_middle.02', 'f_middle.03',
              'f_pinky.01', 'f_pinky.02', 'f_pinky.03', 'f_ring.01', 'f_ring.02', 'f_ring.03',
              'thumb.01', 'thumb.02', 'thumb.03'):
        MAP['DEF-' + f + '.' + s] = ('DEF-' + f + '.' + s, 1.0)
# Parentless branch roots that carry the hips translation (walk bob).
LOC_BONES = {'root', 'MCH-torso.parent'}
CLIPS = [('Idle_Loop', 'AdriIdle'), ('Walk_Loop', 'AdriWalk')]
AUTHORED = 'AUTHORED_idle_60'
IDENT_Q = Quaternion((1, 0, 0, 0))
Y_AXIS = Vector((0, 1, 0))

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
th = tgt_rest['DEF-spine'].translation.length
loc_scale = (th / dh) if dh else 1.0
print('hips loc scale', round(loc_scale, 3))
print('UNMAPPED:', [(t, d) for t, (d, f) in MAP.items() if t not in tgt_rest or d not in donor_rest])
print('LOC bones present:', {n: (n in tgt_rest) for n in LOC_BONES})
print('authored action present:', AUTHORED in {a.name for a in bpy.data.actions})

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
            pb_d = donor.pose.bones[dname]
            q_full = pb_d.matrix.to_quaternion() @ donor_rest_q[dname].inverted()
            dir_d_rest = (donor_rest[dname].to_3x3() @ Y_AXIS).normalized()
            dir_pose = (pb_d.matrix.to_3x3() @ Y_AXIS).normalized()
            dir_t_rest = (tgt_rest[tname].to_3x3() @ Y_AXIS).normalized()
            swing_d = dir_d_rest.rotation_difference(dir_pose)
            twist = swing_d.inverted() @ q_full
            phi = 2.0 * math.atan2(Vector((twist.x, twist.y, twist.z)) @ dir_pose, twist.w)
            q = Quaternion(dir_pose, phi) @ dir_t_rest.rotation_difference(dir_pose)
            q.normalize()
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
            elif b.parent is not None:
                PT[b.name] = PT[b.parent.name] @ tgt_rest[b.parent.name].inverted() @ RT
            else:
                PT[b.name] = RT.copy()
            if b.name in LOC_BONES:
                PT[b.name].translation = RT.translation + hips_dt
        for b in topo:
            if b.name not in MAP and b.name not in LOC_BONES: continue
            pb = target.pose.bones[b.name]
            if b.parent is not None:
                basis = tgt_rest[b.name].inverted() @ tgt_rest[b.parent.name] @ PT[b.parent.name].inverted() @ PT[b.name]
            else:
                basis = tgt_rest[b.name].inverted() @ PT[b.name]
            loc, q, _ = basis.decompose()
            pb.rotation_mode = 'QUATERNION'
            pb.rotation_quaternion = q
            pb.keyframe_insert('rotation_quaternion', frame=f - f0)
            if b.name in LOC_BONES:
                pb.location = loc
                pb.keyframe_insert('location', frame=f - f0)
    new.use_fake_user = True
    print('baked', out_name, f0, f1)

KEEP = {AUTHORED, 'AdriIdle', 'AdriWalk'}
for a in list(bpy.data.actions):
    if a.name not in KEEP: bpy.data.actions.remove(a)
    else: a.use_fake_user = True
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
