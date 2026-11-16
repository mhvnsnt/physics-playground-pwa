import bpy, math, os, json, sys
OUT="/home/hatch/workspace/walk-fix-2026-11-03/adri"
BVH="/home/hatch/workspace/walk-fix-2026-11-03/open-pack/07_01.bvh"
SRC="/home/hatch/workspace/walk-fix-2026-11-03/adri/adri_work.blend"
bpy.ops.wm.open_mainfile(filepath=SRC)
# memory caps (previous Adri job)
for img in bpy.data.images:
    try:
        if img.size[0]>1024 or img.size[1]>1024: img.scale(1024,1024)
    except Exception: pass
for o in bpy.data.objects:
    if o.type=='MESH':
        for m in o.modifiers:
            if m.type=='SUBSURF' and m.levels>1: m.levels=1
# hide widgets / floor disc
for o in bpy.data.objects:
    if o.name.startswith('WGT') or 'Plane' in o.name and o.type=='MESH':
        try: o.hide_render=True
        except Exception: pass
adri=[o for o in bpy.data.objects if o.type=='ARMATURE' and 'Adri' in o.name][0]
bpy.ops.import_anim.bvh(filepath=BVH)
bvh=[o for o in bpy.data.objects if o.type=='ARMATURE' and o is not adri and 'Hair' not in o.name][0]
sc=bpy.context.scene
sc.render.fps=30
# --- evaluate BVH: foot head Y per frame, arm/torso direction ---
def upd(f):
    sc.frame_set(f); bpy.context.view_layer.update()
def bone_head_world(arm, name):
    pb=arm.pose.bones[name]
    return arm.matrix_world @ pb.head
def bone_tail_dir(arm, name):
    pb=arm.pose.bones[name]
    h=arm.matrix_world @ pb.head; t=arm.matrix_world @ pb.tail
    v=t-h; l=v.length
    return v/l if l else v
frames=[]
for f in range(2, 318):
    upd(f)
    lf=bone_head_world(bvh,'LeftFoot'); rf=bone_head_world(bvh,'RightFoot')
    la=bone_tail_dir(bvh,'LeftArm'); ra=bone_tail_dir(bvh,'RightArm')
    # arm down score: tail direction should be ~ (0,0,-1) in Blender Z-up
    def downscore(d): return abs(d.x)+abs(d.y)+abs(d.z+1)
    frames.append({'f':f,'lfy':lf.z,'rfy':rf.z,'arm':downscore(la)+downscore(ra)})
# left strikes: local minima of lfy
strikes=[]
for i in range(1,len(frames)-1):
    if frames[i]['lfy']<=frames[i-1]['lfy'] and frames[i]['lfy']<=frames[i+1]['lfy']:
        strikes.append(frames[i])
print("STRIKES", [(s['f'],round(s['lfy'],2)) for s in strikes])
# pick consecutive pair with gap 90-170, preferring mid-file
pair=None
for a,b in zip(strikes, strikes[1:]):
    if 90 <= b['f']-a['f'] <= 170:
        pair=(a,b); break
if not pair: raise SystemExit("no gait pair")
s1,s2=pair
# neutral reference: frame between strikes with lowest arm score
mid=[x for x in frames if s1['f']<x['f']<s2['f']]
ref=min(mid, key=lambda x: x['arm'])
print("CYCLE", s1['f'], s2['f'], "REF", ref['f'], "ref_arm_score", round(ref['arm'],3))
# --- capture BVH Euler per bone at ref and cycle frames ---
MAP={
 'Hips':'hips','LowerBack':'torso','Spine':'spine_fk.002','Spine1':'chest','Neck':'neck','Head':'head',
 'LeftShoulder':'upper_arm_fk.L','LeftArm':'upper_arm_fk.L','LeftForeArm':'forearm_fk.L','LeftHand':'hand_fk.L',
 'RightShoulder':'upper_arm_fk.R','RightArm':'upper_arm_fk.R','RightForeArm':'forearm_fk.R','RightHand':'hand_fk.R',
 'LeftUpLeg':'thigh_fk.L','LeftLeg':'shin_fk.L','LeftFoot':'foot_fk.L','LeftToeBase':'toe_fk.L',
 'RightUpLeg':'thigh_fk.R','RightLeg':'shin_fk.R','RightFoot':'foot_fk.R','RightToeBase':'toe_fk.R',
}
def wrap(a):
    while a>math.pi: a-=2*math.pi
    while a<-math.pi: a+=2*math.pi
    return a
def bvh_euler(f):
    upd(f); out={}
    for bn in MAP:
        if bn in bvh.pose.bones:
            out[bn]=tuple(bvh.pose.bones[bn].rotation_euler)
    return out
ref_e=bvh_euler(ref['f'])
# hips location at ref (armature space)
upd(ref['f']); ref_hip_loc=tuple(bvh.pose.bones['Hips'].location)
print("REF_HIP_LOC", ref_hip_loc)
# Adri rest hips world height
bpy.context.view_layer.objects.active=adri; bpy.ops.object.mode_set(mode='POSE')
pb=adri.pose.bones
upd(1)
adri_hip_world=adri.matrix_world @ pb['hips'].head
print("ADRI_HIP_WORLD", tuple(adri_hip_world))
# downsample cycle: every 4 BVH frames (120->30fps)
cycle_frames=list(range(s1['f'], s2['f']+1, 4))
print("CYCLE_KEYS", len(cycle_frames), cycle_frames[:5], cycle_frames[-5:])
# build action
act=bpy.data.actions.new(name="WALK_RETARGETED_CMU07_01")
if not adri.animation_data: adri.animation_data_create()
adri.animation_data.action=act
ikfk=[n.name for n in pb if 'IK_FK' in n.keys()]
print("IKFK", ikfk)
# scale for hips bob/sway: BVH hips loc units vs Adri units - use ratio of hip heights
# BVH hips head world Z at ref:
upd(ref['f']); bvh_hip_z=(bvh.matrix_world @ bvh.pose.bones['Hips'].head).z
scale = (adri_hip_world.z / bvh_hip_z) if bvh_hip_z else 0.01
print("HIP_SCALE", scale, "bvh_hip_z", bvh_hip_z)
keys=[]
for k,bf in enumerate(cycle_frames):
    out_frame=k+1
    e=bvh_euler(bf)
    upd(bf); hip_loc=tuple(bvh.pose.bones['Hips'].location)
    # hips: keep X sway + Z bob (Blender: BVH loc is in armature space? pose bone location for root is offset from rest)
    # Use delta from ref, scaled, forward (Y in Blender BVH? root travel was along Z in earlier probe - actually loc tuple was (x,y,z) with z changing)
    # To be safe: strip the largest travel axis, keep the other two as bob/sway.
    dx=(hip_loc[0]-ref_hip_loc[0])*scale; dy=(hip_loc[1]-ref_hip_loc[1])*scale; dz=(hip_loc[2]-ref_hip_loc[2])*scale
    # travel axis = axis with largest total range in cycle (compute later, here use dz as travel per earlier probe: loc z changed 5.8 over 29 frames, x/y small)
    # So in-place: hips loc = (dx, dy, 0) in Adri pose space? Adri hips pose location is local, not world - small offsets are fine.
    for ibn in ikfk:
        pb[ibn]['IK_FK']=1.0
        try: pb[ibn].keyframe_insert(data_path='["IK_FK"]', frame=out_frame)
        except Exception: pass
    # hips location: use bob (z in BVH loc? ambiguous) - apply dx to X, dy to Y? Adri hips local axes: use (dx, 0, dy*0.5) as a conservative bob/sway, and record it.
    # Actually: set hips location to (dx, dy, 0) in pose space and let visual check decide.
    pb['hips'].location=(dx, dy, 0)
    pb['hips'].keyframe_insert(data_path="location", frame=out_frame)
    for bn, an in MAP.items():
        if bn=='Hips' or an not in pb: continue
        if bn not in e or bn not in ref_e: continue
        d=[wrap(e[bn][i]-ref_e[bn][i]) for i in range(3)]
        # hip sway emphasis: torso/chest/hips Z (lateral) *1.3, only for spine chain
        if an in ('torso','chest','spine_fk.002'):
            d[2]*=1.3
        # spine scale down to avoid overbend
        if an in ('torso','spine_fk.002','chest'):
            d=[v*0.7 for v in d]
        b=pb[an]; b.rotation_mode='XYZ'; b.rotation_euler=d
        b.keyframe_insert(data_path="rotation_euler", frame=out_frame)
    keys.append(out_frame)
sc.frame_start=1; sc.frame_end=len(cycle_frames)
# loop check: compare first vs last keyed rotations
def pose_at(fr):
    upd(fr); out={}
    for an in set(MAP.values()):
        if an in pb: out[an]=tuple(pb[an].rotation_euler)
    return out
p1=pose_at(1); pN=pose_at(len(cycle_frames))
diffs=[]
for an in p1:
    if an in pN:
        diffs.append(max(abs(wrap(p1[an][i]-pN[an][i])) for i in range(3)))
print("LOOP_MAX_DIFF_RAD", max(diffs) if diffs else None, "MEAN", sum(diffs)/len(diffs) if diffs else None)
with open(os.path.join(OUT,"walk_meta.json"),"w") as f:
    json.dump({"source":"CMU Graphics Lab Motion Capture Database, subject 07 trial 01 (07_01.bvh), via una-dinosauria/cmu-mocap BVH conversion",
    "licence":"CMU: free for all uses, may not be resold as motion data directly; attribution: data obtained from mocap.cs.cmu.edu, created with funding from NSF EIA-0196217",
    "bvh_cycle_frames":[s1['f'],s2['f']],"ref_frame":ref['f'],"out_frames":len(cycle_frames),"fps":30,
    "loop_max_diff_rad":max(diffs) if diffs else None,"loop_mean_diff_rad":sum(diffs)/len(diffs) if diffs else None,
    "hips_in_place":"forward travel stripped, bob/sway kept scaled","hip_sway_emphasis":"spine chain lateral x1.3, spine scale 0.7"}, f, indent=1)
# remove BVH armature from render? keep in file but hide
bvh.hide_render=True
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,"adri_walk.blend"))
print("SAVED", os.path.join(OUT,"adri_walk.blend"))
