import bpy, math, json, sys, os
BVH=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else '/home/hatch/workspace/walk-v2-2026-11-03/137_38.bvh'
OUT=sys.argv[sys.argv.index('--')+2] if '--' in sys.argv else '/home/hatch/workspace/walk-v2-2026-11-03/cycle_137_38.json'
bpy.ops.import_anim.bvh(filepath=BVH)
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
sc=bpy.context.scene; sc.render.fps=120
def upd(f):
    sc.frame_set(f); bpy.context.view_layer.update()
def head(arm,name):
    pb=arm.pose.bones[name]; return arm.matrix_world @ pb.head
def taildir(arm,name):
    pb=arm.pose.bones[name]; h=arm.matrix_world @ pb.head; t=arm.matrix_world @ pb.tail; v=t-h; return v/v.length
n=int(sc.frame_end) if sc.frame_end>10 else 2020
# BVH import sets frame range; use action frame range
act=arm.animation_data.action
fr=list(range(int(act.frame_range[0]), int(act.frame_range[1])+1))
print('BVH_FRAMES', fr[0], fr[-1], len(fr))
frames=[]
for f in fr:
    upd(f)
    lf=head(arm,'LeftFoot'); rf=head(arm,'RightFoot')
    frames.append({'f':f,'lfy':lf.z,'rfy':rf.z})
# left foot strikes = local minima of lfy, with prominence: lfy < neighbours averaged
strikes=[]
for i in range(2,len(frames)-2):
    v=frames[i]['lfy']
    if v<=frames[i-1]['lfy'] and v<=frames[i+1]['lfy'] and v < (frames[i-2]['lfy']+frames[i+2]['lfy'])/2 - 0.005:
        strikes.append(frames[i])
print('STRIKES', [(s['f'], round(s['lfy'],3)) for s in strikes[:40]])
# choose consecutive strike pair with gap 200-320 BVH frames (2 steps ~1.7-2.7s at 120fps), in middle third
pairs=[(a,b) for a,b in zip(strikes, strikes[1:]) if 200 <= b['f']-a['f'] <= 320]
print('PAIRS', [(a['f'],b['f']) for a,b in pairs])
# prefer pair whose mid is closest to file middle and with lowest strike height variance
midfile=(fr[0]+fr[-1])/2
pairs.sort(key=lambda p: abs((p[0]['f']+p[1]['f'])/2 - midfile))
s1,s2=pairs[0]
print('CYCLE', s1['f'], s2['f'])
# capture euler + hip loc at ref (mid-cycle, lowest arm score) and cycle
def upd_arm(f):
    upd(f)
def euler_at(f):
    upd(f); return {bn: tuple(arm.pose.bones[bn].rotation_euler) for bn in arm.pose.bones if bn in (
        'Hips','LowerBack','Spine','Spine1','Neck','Head','LeftArm','LeftForeArm','LeftHand','RightArm','RightForeArm','RightHand',
        'LeftUpLeg','LeftLeg','LeftFoot','LeftToeBase','RightUpLeg','RightLeg','RightFoot','RightToeBase')}
# ref: frame in cycle with arms closest to down (tail dir near -Z)
best=None
for f in range(s1['f'], s2['f']+1, 10):
    upd(f); la=taildir(arm,'LeftArm'); ra=taildir(arm,'RightArm')
    score=abs(la.x)+abs(la.y)+abs(la.z+1)+abs(ra.x)+abs(ra.y)+abs(ra.z+1)
    if best is None or score<best[1]: best=(f,score)
ref_f=best[0]
print('REF', ref_f, round(best[1],3))
ref_e=euler_at(ref_f); upd(ref_f); ref_hip=tuple(arm.pose.bones['Hips'].location)
# downsample: every 4 BVH frames -> 30fps, cycle keys
cycle=list(range(s1['f'], s2['f']+1, 4))
out={'source_bvh': BVH, 'cycle_bvh_frames':[s1['f'],s2['f']], 'ref_frame':ref_f, 'ref_euler':ref_e, 'ref_hip_loc':ref_hip, 'cycle_keys':cycle, 'frames':[]}
for bf in cycle:
    e=euler_at(bf); upd(bf); hl=tuple(arm.pose.bones['Hips'].location)
    out['frames'].append({'bvh_frame':bf,'euler':e,'hip_loc':hl})
with open(OUT,'w') as fh: json.dump(out,fh)
print('SAVED', OUT, 'keys', len(cycle))
