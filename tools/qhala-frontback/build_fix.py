import bpy, math
from mathutils import Quaternion, Vector
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/qhala-frontback-work/qhala_frontback.blend")
rig = bpy.data.objects['qhala_rig']
sc = bpy.context.scene
sc.frame_start = 1; sc.frame_end = 144; sc.render.fps = 24
KF = [1, 37, 73, 109, 144]
def upd():
    bpy.context.view_layer.update()
def sample(bname):
    pb = rig.pose.bones[bname]
    return (pb.location.copy(), pb.rotation_quaternion.copy())
def key_bone(bname, loc_offsets, rot_list):
    """loc_offsets/rot_list: per-KF (axis, angle) lists; rot applied as base @ Q(axis,angle)."""
    pb = rig.pose.bones.get(bname)
    if not pb:
        print("MISSING", bname); return
    base_loc, base_q = {}, {}
    for fr in KF:
        sc.frame_set(fr); upd()
        base_loc[fr], base_q[fr] = sample(bname)
    for i, fr in enumerate(KF):
        sc.frame_set(fr); upd()
        lo = loc_offsets[i]
        pb.location = base_loc[fr] + Vector(lo) if lo else base_loc[fr]
        q = base_q[fr]
        for axis, ang in rot_list[i]:
            q = q @ Quaternion(axis, ang)
        pb.rotation_quaternion = q
        pb.keyframe_insert(data_path="location", frame=fr)
        pb.keyframe_insert(data_path="rotation_quaternion", frame=fr)
    print("KEYED", bname)
X, Y, Z = (1,0,0), (0,1,0), (0,0,1)
Z5 = [(0,0,0)]*5
# --- Wrists: gentle twist + sway, opposite sides ---
for side, s in (('l', 1), ('r', -1)):
    key_bone(f'bip_hand_fk_{side}', Z5,
        [[], [(Z, 0.06*s)], [(Z, 0.10*s), (X, 0.05)], [(Z, -0.06*s)], []])
# --- Fingers: gentle curl peaking mid-loop, alternating sides slightly ---
for side in ('l', 'r'):
    for seg, base_ang in (('thumb', 0.06), ('index', 0.10), ('middle', 0.12), ('ring', 0.10), ('pinky', 0.08)):
        for idx in (0, 1, 2):
            nm = f'bip_{seg}_{idx}_{side}'
            if nm not in rig.pose.bones: continue
            ang = base_ang * (1 + idx*0.3)
            key_bone(nm, Z5, [[], [(X, ang*0.4)], [(X, ang)], [(X, ang*0.4)], []])
# --- Toes + feet: toe flex with hip sway, ankle roll ---
for side, s in (('l', 1), ('r', -1)):
    key_bone(f'bip_toe_{side}', Z5, [[], [(X, 0.03)], [(X, 0.07)], [(X, 0.03)], []])
    key_bone(f'bip_foot_fk_{side}', Z5, [[], [(Z, 0.02*s)], [(Z, 0.03*s)], [(Z, 0.02*s)], []])
# --- Tongue chain wave (master already keyed; add segments) ---
for nm, amp in (('tongue03', 0.06), ('tongue07', 0.10), ('tongue11', 0.14), ('tongue14', 0.10)):
    key_bone(nm, Z5, [[], [(X, amp*0.5)], [(X, amp)], [(X, amp*0.5)], []])
# --- Jaw: tiny open at mid-loop ---
key_bone('jaw', Z5, [[], [(X, 0.02)], [(X, 0.045)], [(X, 0.02)], []])
# --- Breathing: spine extra lift (sampled, preserved) ---
key_bone('bip_spine_1_fk', Z5, [[], [(X, 0.01)], [(X, 0.02)], [(X, 0.01)], []])
# --- Eyes: individual eyetarget drift ---
for side, s in (('l', 1), ('r', -1)):
    key_bone(f'eyetarget.{side}', [(0,0,0),(0.02*s,0,0),(0,0,0),(-0.02*s,0,0),(0,0,0)], [[],[],[],[],[]])
# --- Face shape keys: pucker moment + smile/lips variation ---
def sk(objname, kbname, values):
    o = bpy.data.objects.get(objname)
    if not o or not o.data.shape_keys or kbname not in o.data.shape_keys.key_blocks:
        print("SK_MISSING", objname, kbname); return
    kb = o.data.shape_keys.key_blocks[kbname]
    for fr, val in values:
        sc.frame_set(fr); upd()
        kb.value = val
        kb.keyframe_insert(data_path="value", frame=fr)
    print("SK", objname, kbname, values)
sk('qhala_head', 'pucker', [(1, 0.0), (37, 0.0), (73, 0.12), (109, 0.30), (144, 0.0)])
sk('qhala_head', 'smile', [(1, 0.0), (73, 0.25), (144, 0.0)])
sk('qhala_head', 'lips part', [(1, 0.05), (73, 0.15), (144, 0.05)])
sk('qhala_head', 'eyebrow up', [(1, 0.0), (73, 0.12), (144, 0.0)])
# --- Back camera: mirror of front camera ---
front = bpy.data.objects['Qhala_Camera']
back = front.copy(); back.data = front.data.copy(); back.name = 'Qhala_Camera_Back'
bpy.context.collection.objects.link(back)
back.location = (0.0, 3.1, 1.05)
back.rotation_euler = (1.529, 0.0, 3.14159265)
print("BACK_CAM", back.location, back.rotation_euler)
# Bright plain world, Cycles CPU
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = 32
sc.cycles.use_denoising = True
sc.render.resolution_x = 480; sc.render.resolution_y = 640
sc.render.image_settings.file_format = 'PNG'
bpy.ops.wm.save_mainfile(filepath="/home/hatch/workspace/qhala-frontback-work/qhala_frontback.blend")
print("SAVED")
