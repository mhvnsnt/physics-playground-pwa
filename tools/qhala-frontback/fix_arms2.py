"""Qhala arm fix v2 — rewritten after v1 failed.
V1 bug: it set pose-bone values while the v03 action's fcurves were still
driving those bones, so every evaluation overwrote the manual pose and the
correction loop accumulated garbage into the keyframes.
V2 method: mute the action, pose freely with exact basis math, RECORD the
basis loc/rot values, restore the action, and write those values into the
fcurves directly. Original qhala_frontback.blend untouched; work on a fresh
copy qhala_armfix.blend every run.
Diagnosis (frame 73, evaluated): hand_ik targets frozen across the loop at
(+/-0.254, -0.148, 1.066); poles parked at (+/-0.460, +0.473, 1.204);
hand tails point straight sideways (+x). Mesh follows the IK chain.
Targets: hands (+/-0.200, -0.010, ~0.995) at the side plane, poles
(+/-0.270, +0.170, 1.230), hand tails down / slightly out / slightly
forward. Keys 1/37/73/109/144, 144 = frame-1 values (loop-closed).
"""
import bpy, shutil
from mathutils import Vector, Matrix

SRC = "/home/hatch/workspace/qhala-frontback-work/qhala_frontback.blend"
DST = "/home/hatch/workspace/qhala-frontback-work/qhala_armfix.blend"
shutil.copyfile(SRC, DST)
bpy.ops.wm.open_mainfile(filepath=DST)
sc = bpy.context.scene
rig = bpy.data.objects['qhala_rig']
rig_mw = rig.matrix_world
rig_mw_inv = rig_mw.inverted()
act = rig.animation_data.action
print("ACTION", act.name)

HAND = {1: (0.200, -0.010, 0.995), 37: (0.208, -0.022, 0.985),
        73: (0.196, -0.002, 1.000), 109: (0.208, -0.022, 0.985),
        144: (0.200, -0.010, 0.995)}
POLE = {1: (0.270, 0.170, 1.230), 37: (0.278, 0.178, 1.225),
        73: (0.264, 0.164, 1.235), 109: (0.278, 0.178, 1.225),
        144: (0.270, 0.170, 1.230)}
HAND_DIR = {'l': Vector((0.12, -0.10, -1.0)).normalized(),
            'r': Vector((-0.12, -0.10, -1.0)).normalized()}

def ev(fr):
    sc.frame_set(fr)
    deps = bpy.context.evaluated_depsgraph_get()
    deps.update()
    return rig.evaluated_get(deps)

def rest_rel(bone_name):
    b = rig.data.bones[bone_name]
    par = b.parent
    if par is None:
        return b.matrix_local.copy()
    return par.matrix_local.inverted() @ b.matrix_local

# ---- phase 1: mute action, pose, record basis values ----
rig.animation_data.action = None
recorded = {}  # (bone, kind, frame) -> tuple
for fr in (1, 37, 73, 109, 144):
    er = ev(fr)
    for side, sgn in (('l', 1), ('r', -1)):
        pp_name = f'MCH-bip_UpperArm_ik_target.parent_{side}'
        hp_name = f'bip_hand_ik_{side}'
        # pole first (root bone, no parent)
        pp = rig.pose.bones[pp_name]
        rr = rest_rel(pp_name)
        Rpr = rr.to_3x3(); Tpr = rr.translation
        des = rig_mw_inv @ Vector((sgn * POLE[fr][0], POLE[fr][1], POLE[fr][2]))
        pp.location = Rpr.inverted() @ (des - Tpr)
        er = ev(fr)
        # hand location + rotation
        hp = rig.pose.bones[hp_name]
        er_hp = er.pose.bones[hp_name]
        par = er_hp.parent
        rr = (par.matrix @ rest_rel(hp_name)) if par else rest_rel(hp_name)
        Rpr = rr.to_3x3(); Tpr = rr.translation
        des = rig_mw_inv @ Vector((sgn * HAND[fr][0], HAND[fr][1], HAND[fr][2]))
        hp.location = Rpr.inverted() @ (des - Tpr)
        er = ev(fr)
        er_hp = er.pose.bones[hp_name]
        M = er_hp.matrix
        cur_dir = ((M @ Vector((0, hp.length, 0))) - M.translation).normalized() if hp.length else Vector((0, 1, 0))
        d_arm = rig_mw_inv.to_3x3() @ HAND_DIR[side]
        q = cur_dir.rotation_difference(d_arm)
        R_new = q.to_matrix() @ M.to_3x3()
        par = er_hp.parent
        rr = (par.matrix @ rest_rel(hp_name)) if par else rest_rel(hp_name)
        Rpr = rr.to_3x3()
        hp.rotation_quaternion = (Rpr.inverted() @ R_new).to_quaternion()
        er = ev(fr)
        er_hp = er.pose.bones[hp_name]
        M = er_hp.matrix
        h_world = rig_mw @ M.translation
        tail = rig_mw @ (M @ Vector((0, hp.length, 0))) if hp.length else h_world
        d = (tail - h_world).normalized()
        recorded[(hp_name, 'location', fr)] = tuple(hp.location)
        recorded[(hp_name, 'rotation_quaternion', fr)] = tuple(hp.rotation_quaternion)
        recorded[(pp_name, 'location', fr)] = tuple(pp.location)
        print(f"REC fr={fr} {side}: hand_world=({h_world.x:.3f},{h_world.y:.3f},{h_world.z:.3f}) "
              f"taildir=({d.x:.3f},{d.y:.3f},{d.z:.3f})", flush=True)

# ---- phase 2: restore action, write fcurves directly ----
rig.animation_data.action = act

def get_bag():
    for layer in act.layers:
        for strip in layer.strips:
            for slot in act.slots:
                try:
                    bag = strip.channelbag(slot)
                except Exception:
                    continue
                paths = [fc.data_path for fc in bag.fcurves]
                if any('pose.bones[' in p for p in paths):
                    return bag
    raise RuntimeError("no pose-bone channelbag found")

bag = get_bag()

def upsert(data_path, index, frame, value):
    for fc in bag.fcurves:
        if fc.data_path == data_path and fc.array_index == index:
            break
    else:
        fc = bag.fcurves.new(data_path, index=index)
    for kp in fc.keyframe_points:
        if abs(kp.co[0] - frame) < 0.01:
            kp.co[1] = value
            kp.handle_left[1] = value
            kp.handle_right[1] = value
            fc.update()
            return 'updated'
    kp = fc.keyframe_points.insert(frame, value)
    kp.interpolation = 'LINEAR'
    fc.update()
    return 'inserted'

n = 0
for (bone, kind, fr), vals in recorded.items():
    dp = f'pose.bones["{bone}"].{kind}'
    for i, v in enumerate(vals):
        upsert(dp, i, fr, v)
        n += 1
print("FC_VALUES_WRITTEN", n)

# fingers: strengthen existing mid-loop curl keys (guarded)
scaled = 0
for fc in bag.fcurves:
    dp = fc.data_path
    if any(s in dp for s in ('bip_thumb', 'bip_index', 'bip_middle', 'bip_ring', 'bip_pinky')):
        kps = {}
        for kp in fc.keyframe_points:
            kps.setdefault(round(kp.co[0]), kp)
        if 1 in kps and 73 in kps:
            base = kps[1].co[1]
            for f in (37, 73, 109):
                if f in kps:
                    kps[f].co[1] = base + (kps[f].co[1] - base) * 1.6
                    kps[f].handle_left[1] = kps[f].co[1]
                    kps[f].handle_right[1] = kps[f].co[1]
            fc.update()
            scaled += 1
print("FINGER_FCURVES_SCALED", scaled)

bpy.ops.wm.save_mainfile()
print("FIX_SAVED", DST)

# ---- verification: fcurve-driven pose ----
for fr in (1, 73, 144):
    er = ev(fr)
    for side in ('l', 'r'):
        hp = er.pose.bones[f'bip_hand_ik_{side}']
        M = rig_mw @ hp.matrix
        h = M.translation
        tail = rig_mw @ (hp.matrix @ Vector((0, hp.length, 0))) if hp.length else h
        d = (tail - h).normalized()
        pole = rig_mw @ er.pose.bones[f'bip_UpperArm_ik_target_{side}'].matrix.translation
        print(f"VERIFY fr={fr} {side}: hand=({h.x:.3f},{h.y:.3f},{h.z:.3f}) "
              f"taildir=({d.x:.3f},{d.y:.3f},{d.z:.3f}) pole=({pole.x:.3f},{pole.y:.3f},{pole.z:.3f})", flush=True)
print("FIX2_DONE")
