import bpy
from mathutils import Euler
src="/home/hatch/workspace/qhala-complete-100/qhala_pass2_work.blend"
out="/home/hatch/workspace/qhala-complete-100/qhala_pass2_v02.blend"
bpy.ops.wm.open_mainfile(filepath=src)
rig=bpy.data.objects['qhala_rig']
sc=bpy.context.scene
sc.frame_start=1; sc.frame_end=144; sc.render.fps=24
# Bright plain background (dark-lighting rule)
world=sc.world
if world and world.use_nodes:
    bg=world.node_tree.nodes.get('Background')
    if bg:
        bg.inputs['Color'].default_value=(0.85,0.85,0.88,1.0)
        bg.inputs['Strength'].default_value=1.0
sc.render.film_transparent=False
# FK switch: mute IK Copy-Transforms on ORG arm + leg bones in this working copy only
muted=[]
for name in list(rig.pose.bones.keys()):
    if not name.startswith('ORG-bip_'): continue
    if not any(k in name for k in ['UpperArm','lowerArm','hand','hip','knee','foot']): continue
    pb=rig.pose.bones[name]
    for c in pb.constraints:
        sub=getattr(c,'subtarget','')
        if 'ik' in sub.lower() or 'MCH' in sub:
            c.influence=0.0; muted.append((name,sub))
print("MUTED_IK", len(muted))
# New action, quaternion rotations
act=bpy.data.actions.new(name='QHala_AUTHORED_LIFE_v02')
rig.animation_data_create()
rig.animation_data.action=act
# keep old v01 action in file (unassigned) for record
KF=[1,37,73,109,145]
def set_bone(name, locs, rots):
    pb=rig.pose.bones[name]
    # base pose: use current (rest) values at frame 1 before keying? rest location is pb.location at open (frame 1, old action evaluated) - capture by setting frame 1 with old action? Simpler: locs are absolute offsets from rest as in v01, and rest loc for most FK bones is (0,0,0); for hips loc base was (0,0,0) in v01 keys (they keyed location directly, not offset? v01 set_keys used base+offset, base at frame1 was (0,0,0) for hips? diag showed hips loc keys 0/0.09/0/-0.09/0, so absolute = offset). Use locs as absolute.
    for fr, loc, rot in zip(KF, locs, rots):
        sc.frame_set(fr)
        if loc is not None: pb.location=loc
        if rot is not None: pb.rotation_quaternion=Euler(rot,'XYZ').to_quaternion()
        if loc is not None: pb.keyframe_insert(data_path="location", frame=fr)
        if rot is not None: pb.keyframe_insert(data_path="rotation_quaternion", frame=fr)
    print("keyed", name)
Z=(0,0,0); N=None
# hips / spine / head / tail (quaternion versions of v01)
set_bone('hips', [(0,0,0),(0.09,0,0.04),(0,0,0.06),(-0.09,0,0.04),(0,0,0)], [(0,0,0),(-0.04,0,0.12),(0,0,0),(-0.04,0,-0.12),(0,0,0)])
set_bone('bip_spine_1_fk', [Z]*5, [(0,0,0),(0.05,0,0.10),(0.08,0,0),(0.05,0,-0.10),(0,0,0)])
set_bone('bip_spine_2_fk', [Z]*5, [(0,0,0),(0,0,0.12),(0,0,0),(0,0,-0.12),(0,0,0)])
set_bone('head', [Z]*5, [(0,0,0),(0.12,0.06,0.28),(0,0,0),(0.16,-0.06,-0.28),(0,0,0)])
set_bone('bip_tail01-master', [Z]*5, [(0,0,0),(0.20,0,0.40),(0,0,0),(-0.20,0,-0.40),(0,0,0)])
# Arms FK, dropped to natural sides, swing opposite hips, relaxed elbows
# Left upper: drop Z -1.25, swing X +/-0.15 (forward at 37 when hips go +X? opposite: left arm back when left hip forward -> use X -0.15 at 37, +0.15 at 109)
set_bone('bip_UpperArm_fk_l', [N]*5, [(-0.0,0,-1.25),(-0.15,0,-1.18),(0,0,-1.25),(0.15,0,-1.18),(-0.0,0,-1.25)])
set_bone('bip_UpperArm_fk_r', [N]*5, [(0,0,1.25),(0.15,0,1.18),(0,0,1.25),(-0.15,0,1.18),(0,0,1.25)])
# Forearm: elbow bend forward, X +0.35 constant-ish, swing a little
set_bone('bip_lowerArm_fk_l', [N]*5, [(0.35,0,0),(0.25,0,0),(0.35,0,0),(0.45,0,0),(0.35,0,0)])
set_bone('bip_lowerArm_fk_r', [N]*5, [(0.35,0,0),(0.45,0,0),(0.35,0,0),(0.25,0,0),(0.35,0,0)])
set_bone('bip_hand_fk_l', [N]*5, [(0,0,0)]*5)
set_bone('bip_hand_fk_r', [N]*5, [(0,0,0)]*5)
# Legs: keep FK at rest (no key needed, but key rest so action is complete)
set_bone('bip_hip_fk_l', [N]*5, [(0,0,0)]*5)
set_bone('bip_hip_fk_r', [N]*5, [(0,0,0)]*5)
# eyetarget / tongue locations (valid location keys, keep)
set_bone('eyetarget', [(0,0,0),(0.10,0,0.04),(0,0,0),(-0.10,0,-0.04),(0,0,0)], [N]*5)
set_bone('tongue00-master', [Z]*5, [(0,0,0),(0,0,0),(0.12,0,0),(0,0,0),(0,0,0)])
# Shapekeys stay on their own actions (head/lash) - re-assign them
for o, aname in [('qhala_head','QHala_AUTHORED_LIFE_head_shapekeys'), ('qhala_eyelashes','QHala_AUTHORED_LIFE_lash_shapekeys')]:
    obj=bpy.data.objects.get(o)
    if obj and obj.data.shape_keys:
        sk=obj.data.shape_keys
        if sk.animation_data is None: sk.animation_data_create()
        a=bpy.data.actions.get(aname)
        if a: sk.animation_data.action=a
        print("shapekey action", o, aname, a is not None)
bpy.ops.wm.save_mainfile(filepath=out)
print("SAVED", out)
