import bpy
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/qhala-complete-100/qhala_pass2_v03.blend")
print("ARMATURES:", [(o.name, len(o.pose.bones) if o.type=='ARMATURE' else 0) for o in bpy.data.objects if o.type=='ARMATURE'])
for o in bpy.data.objects:
    if o.type=='ARMATURE' and o.name != 'qhala_rig':
        print("OTHER_RIG", o.name)
        for b in o.pose.bones[:80]:
            print("  ", b.name, "parent:", b.parent.name if b.parent else None)
rig = bpy.data.objects['qhala_rig']
for nm in ['bip_hand_fk_l','bip_hand_fk_r','bip_UpperArm_fk_l','bip_ForeArm_fk_l' if 'bip_ForeArm_fk_l' in rig.pose.bones else 'bip_hand_fk_l','jaw','tongue01','tongue07','tongue14','eyetarget','head','bip_foot_fk_l' if 'bip_foot_fk_l' in rig.pose.bones else 'bip_toe_l']:
    pb = rig.pose.bones.get(nm)
    if pb: print("MODE", nm, pb.rotation_mode, "parent", pb.parent.name if pb.parent else None)
# forearm naming
import re
print("FOREARM:", [n for n in rig.pose.bones if 'ForeArm' in n or 'forearm' in n][:20])
print("FOOT:", [n for n in rig.pose.bones if re.search(r'bip_(foot|toe|ankle)', n)][:20])
print("FINGERLIKE:", [n for n in rig.pose.bones if re.search(r'_(index|middle|ring|pinky|thumb)_', n)][:30])
# animation data
print("RIG_ANIM:", rig.animation_data.action.name if rig.animation_data and rig.animation_data.action else None)
# check hand claws parenting
for o in ['qhala_hand_claws','qhala_feet_claws']:
    ob = bpy.data.objects.get(o)
    print("CLAW", o, ob.parent.name if ob and ob.parent else None, ob.parent_bone if ob else None)
