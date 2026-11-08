"""Qhala arm fix: hang arms truly relaxed, wrists neutral, hands down.
Works on qhala_armfix.blend (copy of qhala_frontback.blend; original untouched).
Diagnosis driving this (measured frame 73, evaluated depsgraph):
- hand_ik targets FROZEN across the loop (identical world pos frames 1/73),
  parked at (+/-0.254, -0.148, 1.066): 0.15 m clear of the thigh line,
  0.20 m in front of the shoulder plane, hip height.
- elbow pole target parked at (+/-0.460, +0.473, 1.204): far lateral AND
  behind -> elbows bowed out-back.
- hand bone tail points straight sideways (+x) -> flat horizontal hands.
- mesh follows the IK chain (ORG == IK positions exactly), so moving the
  IK targets + hand rotation is the correct lever. FK chain stays T-posed
  but does not drive the mesh (IK constraint wins in evaluation).
Targets (world; character faces -Y, so -y = forward, +y = behind):
- hands: x +/-0.200 (just clear of thigh), y -0.010 (side plane),
  z ~0.995 (just below pelvis 1.013), gentle loop sway.
- poles: x +/-0.270, y +0.170 (slightly behind elbow plane), z 1.230.
- hand direction: tail down, slightly out + slightly forward.
Keys at 1/37/73/109/144, 144 = frame-1 values (loop-closed, prior pattern).
"""
import bpy, shutil, os
from mathutils import Vector, Quaternion, Matrix

SRC = "/home/hatch/workspace/qhala-frontback-work/qhala_frontback.blend"
DST = "/home/hatch/workspace/qhala-frontback-work/qhala_armfix.blend"
shutil.copyfile(SRC, DST)
bpy.ops.wm.open_mainfile(filepath=DST)
sc = bpy.context.scene
rig = bpy.data.objects['qhala_rig']
rig_mw = rig.matrix_world

def W2A(v):
    return rig_mw.inverted() @ v

def eval_at(fr):
    sc.frame_set(fr)
    deps = bpy.context.evaluated_depsgraph_get()
    deps.update()
    return rig.evaluated_get(deps)

def arm_head(er, nm):
    pb = er.pose.bones[nm]
    return (rig_mw @ pb.matrix).translation

# hand targets per key frame (left; right mirrors x)
HAND = {
    1:   (0.200, -0.010, 0.995),
    37:  (0.208, -0.022, 0.985),
    73:  (0.196, -0.002, 1.000),
    109: (0.208, -0.022, 0.985),
    144: (0.200, -0.010, 0.995),
}
POLE = {
    1:   (0.270, 0.170, 1.230),
    37:  (0.278, 0.178, 1.225),
    73:  (0.264, 0.164, 1.235),
    109: (0.278, 0.178, 1.225),
    144: (0.270, 0.170, 1.230),
}
# desired hand tail direction (world): down, slightly out, slightly forward
HAND_DIR = {'l': Vector((0.12, -0.10, -1.0)).normalized(),
            'r': Vector((-0.12, -0.10, -1.0)).normalized()}

def set_bone_world_head(pb, er_pb, target_world):
    """Set pose-bone location so its evaluated head lands on target_world.
    Two correction passes; returns final head."""
    target_a = W2A(target_world)
    for _ in range(2):
        cur = (rig_mw @ er_pb.matrix).translation
        err = target_world - cur
        if err.length < 0.003:
            break
        # basis translation maps through parent+rest rotation
        par = er_pb.parent
        rest = rig.data.bones[er_pb.name].matrix_local
        Rpr = ((par.matrix if par else Matrix.Identity(4)) @ rest).to_3x3()
        pb.location += Rpr.inverted() @ (rig_mw.inverted().to_3x3() @ err)
        sc.frame_set(sc.frame_current)
        er2 = eval_at(sc.frame_current)
        er_pb = er2.pose.bones[er_pb.name]
    return (rig_mw @ er_pb.matrix).translation

def set_hand_rot(pb, er_pb, side):
    """Rotate hand so its tail (local Y) points along HAND_DIR[side]."""
    M = rig_mw @ er_pb.matrix
    cur_dir = (M.to_3x3() @ Vector((0, 1, 0))).normalized()
    want = HAND_DIR[side]
    q = cur_dir.rotation_difference(want)
    R_new = (q.to_matrix() @ M.to_3x3())
    par = er_pb.parent
    rest = rig.data.bones[er_pb.name].matrix_local
    Rpr = ((par.matrix if par else Matrix.Identity(4)) @ rest).to_3x3()
    pb.rotation_quaternion = (Rpr.inverted() @ R_new).to_quaternion()
    return cur_dir, want

for fr in (1, 37, 73, 109, 144):
    er = eval_at(fr)
    for side, sgn in (('l', 1), ('r', -1)):
        h = HAND[fr]; p = POLE[fr]
        ht = Vector((sgn * h[0], h[1], h[2]))
        pt = Vector((sgn * p[0], p[1], p[2]))
        hp = rig.pose.bones[f'bip_hand_ik_{side}']
        pp = rig.pose.bones[f'MCH-bip_UpperArm_ik_target.parent_{side}']
        er_hp = er.pose.bones[hp.name]
        er_pp = er.pose.bones[pp.name]
        final_h = set_bone_world_head(hp, er_hp, ht)
        er = eval_at(fr)
        er_hp = er.pose.bones[hp.name]
        cd, wd = set_hand_rot(hp, er_hp, side)
        final_p = set_bone_world_head(pp, er.pose.bones[pp.name], pt)
        sc.frame_set(fr)
        hp.keyframe_insert(data_path='location', frame=fr)
        hp.keyframe_insert(data_path='rotation_quaternion', frame=fr)
        pp.keyframe_insert(data_path='location', frame=fr)
        print(f"KEY fr={fr} {side}: hand {tuple(round(v,3) for v in final_h)} "
              f"want {tuple(round(v,3) for v in ht)} tail {tuple(round(v,3) for v in cd)}->{tuple(round(v,3) for v in wd)} "
              f"pole {tuple(round(v,3) for v in final_p)} want {tuple(round(v,3) for v in pt)}", flush=True)

# fingers: strengthen existing mid-loop curl keys (best effort, guarded)
try:
    act = rig.animation_data.action
    scaled = 0
    for layer in act.layers:
        for strip in layer.strips:
            for slot in act.slots:
                try:
                    bag = strip.channelbag(slot)
                except Exception:
                    continue
                for fc in bag.fcurves:
                    dp = fc.data_path
                    if 'bip_thumb' in dp or 'bip_index' in dp or 'bip_middle' in dp or 'bip_ring' in dp or 'bip_pinky' in dp:
                        kps = {round(k.co[0]): k for k in fc.keyframe_points}
                        if 1 in kps and 73 in kps:
                            base = kps[1].co[1]
                            for f in (37, 73, 109):
                                if f in kps:
                                    kps[f].co[1] = base + (kps[f].co[1] - base) * 1.6
                                    kps[f].handle_left[1] = kps[f].co[1]
                                    kps[f].handle_right[1] = kps[f].co[1]
                            scaled += 1
    print("FINGER_FCURVES_SCALED", scaled)
except Exception as e:
    print("FINGER_SCALE_SKIPPED", repr(e))

bpy.ops.wm.save_mainfile()
print("FIX_SAVED", DST)

# verification pass on the saved file's in-memory state
for fr in (1, 73, 144):
    er = eval_at(fr)
    for side in ('l', 'r'):
        hp = er.pose.bones[f'bip_hand_ik_{side}']
        M = rig_mw @ hp.matrix
        h = M.translation
        tail = M @ Vector((0, hp.length, 0)) if hp.length else h
        d = (tail - h).normalized()
        el = arm_head(er, 'ORG-bip_UpperArm_l' if side == 'l' else 'ORG-bip_UpperArm_r')
        pole = arm_head(er, f'bip_UpperArm_ik_target_{side}')
        print(f"VERIFY fr={fr} {side}: hand=({h.x:.3f},{h.y:.3f},{h.z:.3f}) "
              f"taildir=({d.x:.3f},{d.y:.3f},{d.z:.3f}) pole=({pole.x:.3f},{pole.y:.3f},{pole.z:.3f})", flush=True)
print("FIX_DONE")
