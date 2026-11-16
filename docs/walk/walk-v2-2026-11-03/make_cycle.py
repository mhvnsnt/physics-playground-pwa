import bpy, json, math
BVH='/home/hatch/workspace/walk-v2-2026-11-03/137_38.bvh'
OUT='/home/hatch/workspace/walk-v2-2026-11-03/cycle_137_38.json'
S1,S2=813,1017
bpy.ops.import_anim.bvh(filepath=BVH)
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
sc=bpy.context.scene
BONES=('Hips','LowerBack','Spine','Spine1','Neck','Head','LeftArm','LeftForeArm','LeftHand','RightArm','RightForeArm','RightHand','LeftUpLeg','LeftLeg','LeftFoot','LeftToeBase','RightUpLeg','RightLeg','RightFoot','RightToeBase')
def euler_at(f):
    sc.frame_set(f); bpy.context.view_layer.update()
    return {bn: tuple(arm.pose.bones[bn].rotation_euler) for bn in BONES}
def hip_at(f):
    sc.frame_set(f); bpy.context.view_layer.update(); return tuple(arm.pose.bones['Hips'].location)
# ref: mid-cycle frame with arms most down
def taildir(name):
    pb=arm.pose.bones[name]; h=arm.matrix_world @ pb.head; t=arm.matrix_world @ pb.tail; v=t-h; return v/v.length
best=None
for f in range(S1,S2+1,10):
    sc.frame_set(f); bpy.context.view_layer.update()
    la,ra=taildir('LeftArm'),taildir('RightArm')
    score=abs(la.x)+abs(la.y)+abs(la.z+1)+abs(ra.x)+abs(ra.y)+abs(ra.z+1)
    if best is None or score<best[1]: best=(f,score)
ref_f=best[0]
ref_e=euler_at(ref_f); ref_hip=hip_at(ref_f)
print('REF', ref_f, round(best[1],3), 'REF_HIP', ref_hip)
cycle=list(range(S1,S2+1,4))
frames=[]
for bf in cycle:
    frames.append({'bvh_frame':bf,'euler':euler_at(bf),'hip_loc':hip_at(bf)})
# smooth: 3-point moving average on euler per bone (circular, loop-aware) to kill wobble, then loop-blend last 2 keys toward first
def wrap(a):
    while a>math.pi: a-=2*math.pi
    while a<-math.pi: a+=2*math.pi
    return a
n=len(frames)
for bn in BONES:
    vals=[frames[i]['euler'][bn] for i in range(n)]
    sm=[]
    for i in range(n):
        prev=vals[(i-1)%n]; cur=vals[i]; nxt=vals[(i+1)%n]
        sm.append(tuple(wrap(cur[k]+0.25*(wrap(prev[k]-cur[k])+wrap(nxt[k]-cur[k]))) for k in range(3)))
    for i in range(n): frames[i]['euler'][bn]=sm[i]
# loop blend: last key = average of last and first (so first==last pose), second-last pulled 50% toward first
for bn in BONES:
    f0=frames[0]['euler'][bn]; fl=frames[-1]['euler'][bn]
    frames[-1]['euler'][bn]=tuple(wrap((f0[k]+fl[k])/2) for k in range(3))
    f1=frames[-2]['euler'][bn]
    frames[-2]['euler'][bn]=tuple(wrap(f1[k]+0.5*wrap(f0[k]-f1[k])) for k in range(3))
# hip loc loop blend similarly (no wrap)
for k in range(3):
    frames[-1]['hip_loc']=(frames[-1]['hip_loc'][0],frames[-1]['hip_loc'][1],frames[-1]['hip_loc'][2])
json.dump({'source_bvh':BVH,'cycle_bvh_frames':[S1,S2],'ref_frame':ref_f,'ref_euler':ref_e,'ref_hip_loc':ref_hip,'cycle_keys':cycle,'frames':frames}, open(OUT,'w'))
print('SAVED', OUT, 'keys', n)
# loop check on smoothed euler
d=[]
for bn in BONES:
    d.append(max(abs(wrap(frames[0]['euler'][bn][k]-frames[-1]['euler'][bn][k])) for k in range(3)))
print('LOOP_MAX', max(d), 'LOOP_MEAN', sum(d)/len(d))
