#!/usr/bin/env python3
"""Generic UAL retarget — generalizes tools/retarget_ual_adri.py (PR #107)
to any rig via a JSON config. Same swing-twist rest-compensated transfer:
donor delta decomposed into swing (rest dir -> posed dir) + twist (about
the posed dir); the swing is re-aimed at the TARGET's rest direction, so
every mapped bone lands on the donor's posed direction with the donor's
twist, whatever the target's rest pose (T, A, or other). Where rest
directions match the donor's, it reduces exactly to the v3 delta
(tools/retarget_ual_clips.py, PR #67).

Config JSON fields:
  map:          {targetBone: [donorBone, fraction]} — fraction <1 slerps
                the delta (split joints: intermediate 0.5, end 1.0)
  hips_target:  target bone mapped from donor 'DEF-hips' (loc scale ref)
  clips:        [[donorClip, outName], ...]
  keep:         [existing target action names to keep] ('*' = keep all)
  loc_bones:    optional explicit list; default = parentless ancestors
                of mapped bones (+ hips_target if parentless)
  frame_stride: optional int (default 1) — key every Nth donor frame
  prefix_actions_remove: if true, drop all non-kept target actions

Only mapped bones are keyframed; nothing is hand posed — every keyframe
is donor data transferred mathematically. Mesh, morphs, rig and kept
authored clips pass through untouched.
"""
import json
import math
import sys

import bpy
from mathutils import Matrix, Quaternion, Vector

_args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
DONOR = _args[0]
TARGET = _args[1]
OUT = _args[2]
CFG = json.load(open(_args[3]))

MAP = {t: (d, float(f)) for t, (d, f) in CFG['map'].items()}
RIDE = set(CFG.get('ride', []))
for r in RIDE:
    MAP.pop(r, None)
HIPS_T = CFG['hips_target']
CLIPS = [tuple(c) for c in CFG['clips']]
KEEP = CFG.get('keep', [])
STRIDE = int(CFG.get('frame_stride', 1))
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
th = tgt_rest[HIPS_T].translation.length
loc_scale = (th / dh) if dh else 1.0
print('hips loc scale', round(loc_scale, 3))
missing = [(t, d) for t, (d, f) in MAP.items() if t not in tgt_rest or d not in donor_rest]
print('UNMAPPED:', missing)
assert not missing, 'map references missing bones: %r' % (missing,)
print('RIDE (unkeyed, inherit parent):', sorted(RIDE & set(tgt_rest)))
# Axis-convention handling: if a mapped bone's rest direction is
# near-opposite in the two rigs (>100 deg), the bone is built on a
# flipped axis convention (measured: Rigify DEF-foot rest points
# backward toward the heel [0,-0.86,-0.51] while Mixamo Foot rest
# points forward toward the toes [0,0.87,-0.50], 119.5 deg apart).
# Direction-exact swing transfer would flip the target bone through
# its own mesh. Those bones use DELTA mode instead: the donor's
# armature-space delta rotation applied about the target bone's head
# — articulation transfers faithfully, the target's rest orientation
# is preserved. Hinge end-bones (foot/toe) are the measured cases.
# A flip on the spine/hips core aborts the bake (no honest transfer).
MODE = {}
for t, (d, f) in MAP.items():
    dd = (donor_rest[d].to_3x3() @ Y_AXIS).normalized()
    td = (tgt_rest[t].to_3x3() @ Y_AXIS).normalized()
    ang = math.degrees(dd.angle(td))
    MODE[t] = 'delta' if ang > 100.0 else 'swing'
    if ang > 100.0:
        print('DELTA-MODE (rest dir angle %.1f): %s <- %s' % (ang, t, d))
core = [t for t in MODE if MODE[t] == 'delta' and
        (t == HIPS_T or 'spine' in t.lower() or 'hips' in t.lower())]
assert not core, 'core bone axis flip, no honest transfer: %r' % (core,)

if 'loc_bones' in CFG:
    LOC_BONES = set(CFG['loc_bones'])
else:
    LOC_BONES = set()
    by_name = {b.name: b for b in target.data.bones}
    for t in MAP:
        b = by_name[t]
        while b.parent is not None:
            b = b.parent
        LOC_BONES.add(b.name)
    if by_name[HIPS_T].parent is None:
        LOC_BONES.add(HIPS_T)
print('LOC bones:', sorted(LOC_BONES))
print('kept actions present:', [a.name for a in bpy.data.actions if a.name in KEEP or KEEP == '*'])

scene = bpy.context.scene
baked = []
for donor_clip, out_name in CLIPS:
    act = donor_actions[donor_clip]
    donor.animation_data_create(); donor.animation_data.action = act
    f0, f1 = int(act.frame_range[0]), int(act.frame_range[1])
    frames = list(range(f0, f1 + 1, STRIDE))
    if frames[-1] != f1:
        frames.append(f1)
    new = bpy.data.actions.new(out_name)
    target.animation_data_create(); target.animation_data.action = new
    rest_hips_t = donor_rest['DEF-hips'].translation.copy()
    for out_i, f in enumerate(frames):
        scene.frame_set(f); bpy.context.view_layer.update()
        dq = {}
        for tname, (dname, frac) in MAP.items():
            pb_d = donor.pose.bones[dname]
            q_full = pb_d.matrix.to_quaternion() @ donor_rest_q[dname].inverted()
            if MODE[tname] == 'delta':
                q = q_full
            else:
                dir_d_rest = (donor_rest[dname].to_3x3() @ Y_AXIS).normalized()
                dir_pose = (pb_d.matrix.to_3x3() @ Y_AXIS).normalized()
                dir_t_rest = (tgt_rest[tname].to_3x3() @ Y_AXIS).normalized()
                swing_d = dir_d_rest.rotation_difference(dir_pose)
                twist = swing_d.inverted() @ q_full
                phi = 2.0 * math.atan2(Vector((twist.x, twist.y, twist.z)) @ dir_pose, twist.w)
                q = Quaternion(dir_pose, phi) @ dir_t_rest.rotation_difference(dir_pose)
            q.normalize()
            if frac < 1.0:
                q = IDENT_Q.slerp(q, frac)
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
            if b.name not in MAP and b.name not in LOC_BONES:
                continue
            pb = target.pose.bones[b.name]
            if b.parent is not None:
                basis = tgt_rest[b.name].inverted() @ tgt_rest[b.parent.name] @ PT[b.parent.name].inverted() @ PT[b.name]
            else:
                basis = tgt_rest[b.name].inverted() @ PT[b.name]
            loc, q, _ = basis.decompose()
            pb.rotation_mode = 'QUATERNION'
            pb.rotation_quaternion = q
            pb.keyframe_insert('rotation_quaternion', frame=out_i)
            if b.name in LOC_BONES:
                pb.location = loc
                pb.keyframe_insert('location', frame=out_i)
    new.use_fake_user = True
    baked.append(out_name)
    print('baked', out_name, 'donor frames', f0, f1, 'keys', len(frames))

keep_set = set(KEEP) | set(baked)
for a in list(bpy.data.actions):
    if KEEP == '*':
        a.use_fake_user = True
    elif a.name not in keep_set:
        bpy.data.actions.remove(a)
    else:
        a.use_fake_user = True
print('actions kept:', [a.name for a in bpy.data.actions])
bpy.ops.object.select_all(action='DESELECT'); donor.select_set(True); bpy.ops.object.delete()
for ob in list(bpy.context.scene.objects):
    if ob.type == 'MESH':
        keep = any(m.type == 'ARMATURE' and m.object == target for m in ob.modifiers) or ob.parent == target
        if not keep:
            bpy.data.objects.remove(ob, do_unlink=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_animations=True,
                          export_animation_mode='ACTIONS', export_skins=True,
                          export_morph=True, export_apply=False)
print('EXPORTED', OUT)
