import bpy, re
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/qhala-complete-100/qhala_pass2_v03.blend")
rig = bpy.data.objects['qhala_rig']
names = [b.name for b in rig.pose.bones]
print("FINGER:", [n for n in names if 'finger' in n.lower()][:40])
print("HANDSEG:", [n for n in names if re.search(r'hand.*\d|thumb|index_|middle_|pinky_', n)][:40])
print("FOOT:", [n for n in names if re.search(r'bip_(foot|toe)', n)][:20])
print("FOREARM:", [n for n in names if 'ForeArm' in n][:20])
print("UPPERARM_FK:", [n for n in names if n.startswith('bip_UpperArm_fk') or n.startswith('bip_ForeArm_fk')])
# edit-bone children of hand fk
arm = rig.data
hb = arm.bones.get('bip_hand_fk_l')
def kids(b, d=0):
    for c in b.children:
        print("  "*d + "EDITCHILD", c.name)
        if d < 2: kids(c, d+1)
if hb: kids(hb)
print("RIG_ANIM:", rig.animation_data.action.name if rig.animation_data and rig.animation_data.action else None)
# constraints on hand fk
pb = rig.pose.bones['bip_hand_fk_l']
print("HAND_FK_CONSTRAINTS:", [(c.type, c.name) for c in pb.constraints])
pb2 = rig.pose.bones['bip_UpperArm_ik_target_l']
print("ARM_IK_TARGET mode", pb2.rotation_mode)
# sample existing keyed values: frame 1 vs 73 for arm ik targets
sc = bpy.context.scene
for fr in (1, 73):
    sc.frame_set(fr)
    print("FRAME", fr, "armIK_L", tuple(round(v,3) for v in rig.pose.bones['bip_UpperArm_ik_target_l'].location), "armIK_R", tuple(round(v,3) for v in rig.pose.bones['bip_UpperArm_ik_target_r'].location), "hips", tuple(round(v,3) for v in rig.pose.bones['hips'].location))
