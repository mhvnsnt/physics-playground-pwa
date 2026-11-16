import bpy, math, json, os
OUT="/home/hatch/workspace/walk-v2-2026-11-03"
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/walk-fix-2026-11-03/adri/adri_work.blend")
# RIG-ONLY: drop every mesh + image immediately (full blend OOM-killed at 137 otherwise)
for o in list(bpy.data.objects):
    if o.type!='ARMATURE' or o.name!='Adri Rig':
        try: bpy.data.objects.remove(o, do_unlink=True)
        except Exception: pass
for img in list(bpy.data.images):
    try: bpy.data.images.remove(img)
    except Exception: pass
print('RIG_ONLY_OBJECTS', [o.name for o in bpy.data.objects])
for img in bpy.data.images:
    try:
        if img.size[0]>1024 or img.size[1]>1024: img.scale(1024,1024)
    except Exception: pass
for o in bpy.data.objects:
    if o.type=='MESH':
        for m in o.modifiers:
            if m.type=='SUBSURF' and m.levels>1: m.levels=1
# hide obstructive clothing only (bare-base list); everything else stays visible
CLOTHES={'Bottom','Bottom.001','Bra','Dress','Top','Pantie','Pastie'}
hidden=[]
for o in bpy.data.objects:
    if o.name in CLOTHES:
        o.hide_render=True; hidden.append(o.name)
print('CLOTHES_HIDDEN', hidden)
arm=[o for o in bpy.data.objects if o.type=='ARMATURE' and o.name=='Adri Rig'][0]
sc=bpy.context.scene; sc.render.fps=30
bpy.context.view_layer.objects.active=arm; bpy.ops.object.mode_set(mode='POSE')
pb=arm.pose.bones
print('JIGGLE_CANDIDATES', [n.name for n in pb if any(k in n.name.lower() for k in ('pectoral','breast','butt','glute'))])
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
    # hips: bob ONLY from hip-loc Y delta (X is travel, Z is turn in this segment) - scaled, in place
    bob=(fr['hip_loc'][1]-ref_hip[1])*0.02
    pb['hips'].location=(0, bob, 0); pb['hips'].keyframe_insert(data_path="location", frame=out)
    for bn,an in MAP.items():
        if an not in pb or bn not in fr['euler'] or bn not in ref: continue
        d=[wrap(fr['euler'][bn][i]-ref[bn][i]) for i in range(3)]
        if an in ('torso','chest','spine_fk.002'):
            d=[v*0.7 for v in d]; d[2]*=1.5  # feminine hip sway emphasis (net 1.05 lateral)
        if an in ('neck','head'):
            d=[v*0.6 for v in d]  # steady head, less wobble
        base=BASE.get(an,(0,0,0))
        d=[d[i]+base[i] for i in range(3)]
        b=pb[an]; b.rotation_mode='XYZ'; b.rotation_euler=d; b.keyframe_insert(data_path="rotation_euler", frame=out)
    # lagged jiggle: pectoral bones, lag 2 frames on hip bob
    lag_bob=(frames[max(0,k-2)]['hip_loc'][1]-ref_hip[1])*0.02
    ang=max(-0.12, min(0.12, -lag_bob*3.0))
    for bn in ('pectoral.L','pectoral.R'):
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
    # visible objects check: hair + body present?
    print("FRAME", f, "VIS_MESHES", sum(1 for o in bpy.data.objects if o.type=='MESH' and not o.hide_render))
bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,"adri_walk_v2_rigonly.blend"))
print("SAVED_ADRI_V2_RIGONLY")
