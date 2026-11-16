import bpy, math, json, os
OUT="/home/hatch/workspace/walk-fix-2026-11-03/adri"
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT,"adri_work.blend"))
for img in bpy.data.images:
    try:
        if img.size[0]>1024 or img.size[1]>1024: img.scale(1024,1024)
    except Exception: pass
for o in bpy.data.objects:
    if o.type=='MESH':
        for m in o.modifiers:
            if m.type=='SUBSURF' and m.levels>1: m.levels=1
for o in bpy.data.objects:
    if o.name.startswith('WGT'):
        try: o.hide_render=True
        except Exception: pass
adri=[o for o in bpy.data.objects if o.type=='ARMATURE' and 'Adri' in o.name][0]
sc=bpy.context.scene; sc.render.fps=30
bpy.context.view_layer.objects.active=adri; bpy.ops.object.mode_set(mode='POSE')
pb=adri.pose.bones
data=json.load(open(os.path.join(OUT,"cmu07_cycle.json")))
ref=data['ref_euler']; ref_hip=data['ref_hip_loc']
MAP={
 'LowerBack':'torso','Spine':'spine_fk.002','Spine1':'chest','Neck':'neck','Head':'head',
 'LeftArm':'upper_arm_fk.L','LeftForeArm':'forearm_fk.L','LeftHand':'hand_fk.L',
 'RightArm':'upper_arm_fk.R','RightForeArm':'forearm_fk.R','RightHand':'hand_fk.R',
 'LeftUpLeg':'thigh_fk.L','LeftLeg':'shin_fk.L','LeftFoot':'foot_fk.L','LeftToeBase':'toe_fk.L',
 'RightUpLeg':'thigh_fk.R','RightLeg':'shin_fk.R','RightFoot':'foot_fk.R','RightToeBase':'toe_fk.R',
}
def wrap(a):
    while a>math.pi: a-=2*math.pi
    while a<-math.pi: a+=2*math.pi
    return a
act=bpy.data.actions.new(name="WALK_RETARGETED_CMU07_01")
if not adri.animation_data: adri.animation_data_create()
adri.animation_data.action=act
ikfk=[n.name for n in pb if 'IK_FK' in n.keys()]
for k,fr in enumerate(data['frames']):
    out=k+1
    for ibn in ikfk:
        pb[ibn]['IK_FK']=1.0
        try: pb[ibn].keyframe_insert(data_path='["IK_FK"]', frame=out)
        except Exception: pass
    hl=fr['hip_loc']
    # BVH pose loc axes: 0=sideways sway, 1=up bob, 2=forward travel (stripped for in-place loop)
    sway=(hl[0]-ref_hip[0])*0.02; bob=(hl[1]-ref_hip[1])*0.02
    pb['hips'].location=(sway, bob, 0)
    pb['hips'].keyframe_insert(data_path="location", frame=out)
    for bn,an in MAP.items():
        if an not in pb or bn not in fr['euler'] or bn not in ref: continue
        d=[wrap(fr['euler'][bn][i]-ref[bn][i]) for i in range(3)]
        if an in ('torso','chest','spine_fk.002'):
            d=[v*0.7 for v in d]; d[2]*=1.3
        b=pb[an]; b.rotation_mode='XYZ'; b.rotation_euler=d
        b.keyframe_insert(data_path="rotation_euler", frame=out)
sc.frame_start=1; sc.frame_end=len(data['frames'])
# loop check
def pose_at(f):
    sc.frame_set(f); bpy.context.view_layer.update(); out={}
    for an in set(MAP.values()):
        if an in pb: out[an]=tuple(pb[an].rotation_euler)
    return out
p1=pose_at(1); pN=pose_at(len(data['frames']))
diffs=[max(abs(wrap(p1[a][i]-pN[a][i])) for i in range(3)) for a in p1 if a in pN]
print("LOOP_MAX", max(diffs), "LOOP_MEAN", sum(diffs)/len(diffs))
bpy.ops.object.mode_set(mode='OBJECT')
# camera / lights: use file's own if present, else add simple studio
if not sc.camera:
    import mathutils
    meshes=[o for o in bpy.data.objects if o.type=='MESH']
    mins=[1e9]*3; maxs=[-1e9]*3
    for o in meshes:
        for c in o.bound_box:
            w=o.matrix_world @ mathutils.Vector(c)
            for i in range(3): mins[i]=min(mins[i],w[i]); maxs[i]=max(maxs[i],w[i])
    cx,cy,cz=[(a+b)/2 for a,b in zip(mins,maxs)]; size=max(maxs[i]-mins[i] for i in range(3))
    bpy.ops.object.camera_add(location=(cx, cy-size*1.7, cz+size*0.25)); cam=bpy.context.active_object; cam.data.lens=40
    d=mathutils.Vector((cx,cy,cz))-cam.location; cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); sc.camera=cam
    bpy.ops.object.light_add(type='SUN', location=(2,-2,5)); bpy.context.active_object.data.energy=3
sc.render.engine='BLENDER_EEVEE'; sc.render.resolution_x=480; sc.render.resolution_y=480
sc.render.image_settings.file_format='PNG'
os.makedirs(os.path.join(OUT,"frames"), exist_ok=True)
for f in range(1, len(data['frames'])+1):
    sc.frame_set(f); sc.render.filepath=os.path.join(OUT,"frames",f"f{f:03d}.png"); bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,"adri_walk.blend"))
print("SAVED_WALK", len(data['frames']))
