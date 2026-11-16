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
TWIST_BONES = set(CFG.get('twist_bones', []))
SWING_ONLY = set(CFG.get('swing_only', []))
FOLLOW = dict(CFG.get('follow', {}))
for _fb in FOLLOW:
    MAP.pop(_fb, None)
HIPS_T = CFG['hips_target']
CLIPS = [tuple(c) for c in CFG['clips']]
KEEP = CFG.get('keep', [])
STRIDE = int(CFG.get('frame_stride', 1))
IDENT_Q = Quaternion((1, 0, 0, 0))
Y_AXIS = Vector((0, 1, 0))

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=DONOR, guess_original_bind_pose=False)
donor = next(o for o in bpy.context.scene.objects if o.type == 'ARMATURE'
             and o.name == CFG.get('donor_armature', o.name))
donor_actions = {a.name: a for a in bpy.data.actions}
donor_rest = {b.name: b.matrix_local.copy() for b in donor.data.bones}
donor_rest_q = {n: m.to_quaternion() for n, m in donor_rest.items()}
# guess_original_bind_pose=False: the importer's IBM-based bind guessing
# mangles files whose IBMs sit in a different skeleton space than their
# node transforms (measured on Qhala: pelvis reconstructed 15.5 units
# from its node world, skin destroyed; with guessing off, bone heads
# match the file exactly). Neutral for well-formed files, where the
# guessed and authored bind poses agree.
bpy.ops.import_scene.gltf(filepath=TARGET, guess_original_bind_pose=False)
_want = CFG.get('armature')
target = next(o for o in bpy.context.scene.objects if o.type == 'ARMATURE' and o != donor
              and (_want is None or o.name == _want or o.name.startswith(_want + '.')))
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
    MODE[t] = 'delta' if ang > 100.0 or t in set(CFG.get('delta_bones', [])) else 'swing'
    if ang > 100.0:
        print('DELTA-MODE (rest dir angle %.1f): %s <- %s' % (ang, t, d))
core = [t for t in MODE if MODE[t] == 'delta' and t not in set(CFG.get('delta_bones', [])) and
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

# FK-position pass for flat rigs: a mapped bone whose node-ancestors
# contain no other mapped bone (ARP-style: every deform bone hangs off
# static control bones) can never be carried to its posed position by
# parent rotations — its head stays at the rest position while the
# limb's skinned bones move (measured on Madelyn: hand left at the
# T-pose wrist, forearm skin stretched into a ribbon between the two).
# For those bones the head position is solved FK-style from the donor
# chain: pos(b) = pos(chain_parent) + donor posed dir of the chain
# parent * the target's own rest head distance. Serial rigs (mapped
# node-ancestors) are untouched.
_donor_parent = {b.name: (b.parent.name if b.parent else None) for b in donor.data.bones}
_d2t = {d: t for t, (d, f) in MAP.items() if f >= 1.0}
_d2t['DEF-hips'] = HIPS_T
_tparent = {b.name: (b.parent.name if b.parent else None) for b in target.data.bones}

def _chain_parent(tname):
    d = MAP[tname][0]
    a = _donor_parent.get(d)
    while a is not None and a not in _d2t:
        a = _donor_parent.get(a)
    return _d2t.get(a) if a else None

FK_BONES = {}
for t, (d, f) in MAP.items():
    if f < 1.0 or t == HIPS_T:
        continue
    anc = _tparent.get(t)
    flat = True
    while anc is not None:
        if anc in MAP and anc != HIPS_T:
            flat = False
            break
        anc = _tparent.get(anc)
    if flat:
        cp = _chain_parent(t)
        if cp is not None:
            FK_BONES[t] = cp
# Config may force-add FK bones the flat test misses: a mapped bone whose
# head is carried by composition only through an UNKEYED sibling chain
# (e.g. Spooki's control-hand.*, parented to the shoulder control while
# the forearm deform bone swings the elbow — without FK the wrist stays
# at its rest position and the hand skin ribbons off the forearm end).
for _t in CFG.get('fk_add', []):
    if _t in MAP and _t not in FK_BONES:
        _cp = _chain_parent(_t)
        if _cp is not None:
            FK_BONES[_t] = _cp
            print('FK added by config:', _t, '->', _cp)
FK_DIST = {t: (tgt_rest[t].translation - tgt_rest[cp].translation).length
           for t, cp in FK_BONES.items()}
FK_ORDER = sorted(FK_BONES, key=lambda t: list(FK_BONES).index(t) if False else 0)
# order by chain depth (parents first)
def _fk_depth(t, seen=()):
    if t not in FK_BONES or FK_BONES[t] not in FK_BONES:
        return 0
    return 1 + _fk_depth(FK_BONES[t], seen + (t,))
FK_ORDER = sorted(FK_BONES, key=_fk_depth)
print('FK-position bones:', {t: FK_BONES[t] for t in FK_ORDER})
_fk_allow = CFG.get('fk_bones')
if _fk_allow is not None:
    FK_BONES = {t: cp for t, cp in FK_BONES.items() if t in set(_fk_allow)}
    FK_DIST = {t: FK_DIST[t] for t in FK_BONES}
    FK_ORDER = sorted(FK_BONES, key=_fk_depth)
    print('FK restricted by config to:', sorted(FK_BONES))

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
            dir_t_rest = (tgt_rest[tname].to_3x3() @ Y_AXIS).normalized()
            if MODE[tname] == 'delta':
                q = q_full
            else:
                dir_d_rest = (donor_rest[dname].to_3x3() @ Y_AXIS).normalized()
                dir_pose = (pb_d.matrix.to_3x3() @ Y_AXIS).normalized()
                swing_d = dir_d_rest.rotation_difference(dir_pose)
                twist = swing_d.inverted() @ q_full
                phi = 2.0 * math.atan2(Vector((twist.x, twist.y, twist.z)) @ dir_pose, twist.w)
                if tname in TWIST_BONES:
                    # Parallel roll-distributor (e.g. ARP arm_twist, sibling
                    # of the primary bone): takes only the donor's twist
                    # about the bone's own rest axis; its direction is
                    # carried by the primary bone's swing through the skin.
                    q = Quaternion(dir_t_rest, phi)
                elif tname in SWING_ONLY:
                    # Long stretch bones whose skin spans the whole limb
                    # (ARP *_stretch): the donor's absolute twist corkscrews
                    # their skin (measured on Madelyn). Pure re-aim only;
                    # direction stays exact, roll is not transferred.
                    q = dir_t_rest.rotation_difference(dir_pose)
                else:
                    q = Quaternion(dir_pose, phi) @ dir_t_rest.rotation_difference(dir_pose)
            q.normalize()
            if frac < 1.0:
                q = IDENT_Q.slerp(q, frac)
            dq[tname] = q
        # FOLLOW bones: co-located weighted siblings (e.g. ARP
        # forearm_twist, whose verts blend with forearm_stretch along
        # the limb) must receive the primary's exact delta — any
        # relative rotation between blended co-located bones twists
        # the skin progressively along the limb (measured ribbon).
        for fb, prim in FOLLOW.items():
            if prim in dq:
                dq[fb] = dq[prim]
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
        if FK_BONES:
            fk_pos = {HIPS_T: PT[HIPS_T].translation.copy()}
            for t in FK_ORDER:
                cp = FK_BONES[t]
                if cp in FK_BONES:
                    base = fk_pos[cp]
                elif cp == HIPS_T:
                    base = fk_pos[HIPS_T]
                else:
                    base = PT[cp].translation
                # FK head placement: take the bone's REST offset from its
                # chain parent and rotate it by the chain parent's applied
                # delta. This is exactly what bone-parent composition does
                # for serial rigs, extended to flat rigs whose deform bones
                # hang off static controls. Two earlier formulas were
                # measured wrong on ARP rigs (2026-11-09): the chain
                # parent's Y axis (DEF-hips Y points UP -> thighs placed
                # above the pelvis, model floated +0.49..+0.78) and the
                # donor's posed head-to-head direction (donor hips->thigh
                # geometry does not match the target's root->thigh
                # geometry -> still floated +0.35).
                _q = dq.get(cp)
                if _q is None and cp == HIPS_T:
                    _hb = next((k for k, (d, _f) in MAP.items() if d == 'DEF-hips'), None)
                    _q = dq.get(_hb) if _hb else IDENT_Q
                if _q is None:
                    _q = IDENT_Q
                _off = tgt_rest[t].translation - tgt_rest[cp].translation
                fk_pos[t] = base + (_q @ _off)
                PT[t].translation = fk_pos[t]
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
            if b.name in LOC_BONES or b.name in FK_BONES:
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
# Stash baked actions into NLA tracks: with multi-armature files the
# exporter in ACTIONS mode dropped a baked action that was only
# fake-user-held (measured on Jessy: JessyIdle vanished, JessyWalk
# survived). NLA-stashed actions always export.
_ad = target.animation_data
if _ad is None:
    _ad = target.animation_data_create()
_have = {s.action.name for t in _ad.nla_tracks for s in t.strips if s.action}
for _nm in baked:
    if _nm not in _have:
        _tr = _ad.nla_tracks.new()
        _tr.name = _nm
        _st = _tr.strips.new(_nm, 1, bpy.data.actions[_nm])
        _st.frame_end = max(2.0, bpy.data.actions[_nm].frame_range[1])
# Remove ONLY the donor's own meshes (keyed on the donor object, BEFORE
# deleting it). The previous version dropped every mesh not bound to the
# target armature, which silently stripped second-armature meshes
# (Essi hair-rig hat/baton/twintails, Poppy hair/dick-rig meshes) —
# a bundled-extras violation caught by mesh-count comparison.
for ob in list(bpy.context.scene.objects):
    if ob.type == 'MESH':
        is_donor = any(m.type == 'ARMATURE' and m.object == donor for m in ob.modifiers) \
            or ob.parent == donor
        if is_donor:
            bpy.data.objects.remove(ob, do_unlink=True)
bpy.ops.object.select_all(action='DESELECT'); donor.select_set(True); bpy.ops.object.delete()
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_animations=True,
                          export_animation_mode='ACTIONS', export_skins=True,
                          export_morph=True, export_apply=False)
print('EXPORTED', OUT)
