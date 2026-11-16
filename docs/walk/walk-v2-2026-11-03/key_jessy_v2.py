# Jessy v2: same feminine cycle, same method as Adri v2. Run ONLY after Adri v2 keying finishes (RAM).
import bpy, math, json, os
OUT="/home/hatch/workspace/walk-v2-2026-11-03"
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/walk-fix-2026-11-03/jessy/jessy_work.blend")
for img in bpy.data.images:
    try:
        if img.size[0]>1024 or img.size[1]>1024: img.scale(1024,1024)
    except Exception: pass
for o in bpy.data.objects:
    if o.type=='MESH':
        for m in o.modifiers:
            if m.type=='SUBSURF' and m.levels>1: m.levels=1
arm=[o for o in bpy.data.objects if o.type=='ARMATURE' and o.name=='Rig.BloodySussy'][0]
sc=bpy.context.scene; sc.render.fps=30
bpy.context.view_layer.objects.active=arm; bpy.ops.object.mode_set(mode='POSE')
pb=arm.pose.bones
print('JIGGLE_CANDIDATES', [n.name for n in pb if any(k in n.name.lower() for k in ('breast','butt','glute'))])
data=json.load(open(os.path.join(OUT,"cycle_137_38.json")))
ref=data['ref_euler']; ref_hip=data['ref_hip_loc']
MAP={'LowerBack':'torso','Spine':'spine_fk.002','Spine1':'chest','Neck':'neck','Head':'head',
 'LeftArm':'upper_arm_fk.L','LeftForeArm':'forearm_fk.L','LeftHand':'hand_fk.L',
 'RightArm':'upper_arm_fk.R','RightForeArm':'forearm_fk.R','RightHand':'hand_fk.R',
 'LeftUpLeg':'thigh_fk.L','LeftLeg':'shin_fk.L','LeftFoot':'foot_fk.L','LeftToeBase':'toe_fk.L',
 'RightUpLeg':'thigh_fk.R','RightLeg':'shin_fk.R','RightFoot':'foot_fk.R','RightToeBase':'toe_fk.R'}
BASE={'upper_arm_fk.L':(0,0,-1.2),'upper_arm_fk.R':(0,0,1.2),'forearm_fk.L':(0.3,0,0),'forearm_fk.R':(0.3,0,0)}
def wrap(a):
    while a>math.pi: a-=2*math.pi
    while a<-math.pi: a+=2*math.pi
    return a
act=bpy.data.actions.new(name="FEMININE_WALK_CMU137_38")
if not arm.animation_data: arm.animation_data_create()
arm.animation_data.action=act
ikfk=[n.name for n in pb if 'IK_FK' in n.keys()]
frames=data['frames']
for k,fr in enumerate(frames):
    out=k+1
    for ibn in ikfk:
        pb[ibn]['IK_FK']=1.0
        try: pb[ibn].keyframe_insert(data_path='["IK_FK"]', frame=out)
        except Exception: pass
    bob=(fr['hip_loc'][1]-ref_hip[1])*0.02
    pb['hips'].location=(0, bob, 0); pb['hips'].keyframe_insert(data_path="location", frame=out)
    for bn,an in MAP.items():
        if an not in pb or bn not in fr['euler'] or bn not in ref: continue
        d=[wrap(fr['euler'][bn][i]-ref[bn][i]) for i in range(3)]
        if an in ('torso','chest','spine_fk.002'):
            d=[v*0.7 for v in d]; d[2]*=1.5
        if an in ('neck','head'):
            d=[v*0.6 for v in d]
        base=BASE.get(an,(0,0,0)); d=[d[i]+base[i] for i in range(3)]
        b=pb[an]; b.rotation_mode='XYZ'; b.rotation_euler=d; b.keyframe_insert(data_path="rotation_euler", frame=out)
    lag_bob=(frames[max(0,k-2)]['hip_loc'][1]-ref_hip[1])*0.02
    ang=max(-0.12, min(0.12, -lag_bob*3.0))
    for bn in ('breast.L','breast.R','breast.L.001','breast.R.001','Butt.L.000','Butt.R.000'):
        if bn in pb:
            b=pb[bn]; b.rotation_mode='XYZ'; b.rotation_euler=(ang,0,0); b.keyframe_insert(data_path="rotation_euler", frame=out)
sc.frame_start=1; sc.frame_end=len(frames)
def pose_at(f):
    sc.frame_set(f); bpy.context.view_layer.update(); out={}
    for an in set(MAP.values()):
        if an in pb: out[an]=tuple(pb[an].rotation_euler)
    return out
p1=pose_at(1); pN=pose_at(len(frames))
diffs=[max(abs(wrap(p1[a][i]-pN[a][i])) for i in range(3)) for a in p1 if a in pN]
print("LOOP_MAX", max(diffs), "LOOP_MEAN", sum(diffs)/len(diffs))
for f in (1,26,52):
    sc.frame_set(f); bpy.context.view_layer.update()
    for bn in ('upper_arm_fk.L','upper_arm_fk.R'):
        pbone=pb[bn]; h=arm.matrix_world @ pbone.head; t=arm.matrix_world @ pbone.tail; v=(t-h); v.normalize()
        print("ARM_DIR", f, bn, tuple(round(x,3) for x in v))
bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,"jessy_walk_v2.blend"))
print("SAVED_JESSY_V2")
