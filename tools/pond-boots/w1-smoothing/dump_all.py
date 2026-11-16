import bpy, json, math
from mathutils import Vector, Euler
bpy.ops.wm.open_mainfile(filepath='/home/hatch/workspace/models-do-top15/out/v471-pond-v3.blend')
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
act = arm.animation_data.action
strip = act.layers[0].strips[0]
cb = strip.channelbags[0]
fcurves = cb.fcurves
from collections import defaultdict
by = defaultdict(dict)
for fc in fcurves:
    dp = fc.data_path
    if 'pose.bones["' in dp:
        bone = dp.split('pose.bones["')[1].split('"]')[0]
        prop = dp.split('"].')[1]
        by[bone][(prop, fc.array_index)] = fc
# rotation mode per bone + delta stats for every bone with rotation curves
res = []
for name, d in by.items():
    bone = arm.pose.bones[name]
    mode = bone.rotation_mode
    series = []
    for f in range(1868, 2104):
        if ('rotation_quaternion',0) in d:
            q = [d[('rotation_quaternion',i)].evaluate(f) for i in range(4)]
        elif ('rotation_euler',0) in d:
            e = [d[('rotation_euler',i)].evaluate(f) for i in range(3)]
            q = list(Euler(e, mode if mode in ('XYZ','XZY','YXZ','YZX','ZXY','ZYX') else 'XYZ').to_quaternion())
        else:
            q = None
        if q: series.append(q)
    if not series: continue
    deltas = []
    for i in range(1, len(series)):
        q1 = Vector(series[i-1]).normalized(); q2 = Vector(series[i]).normalized()
        dd = min(1.0, abs(q1.dot(q2)))
        deltas.append(2*math.degrees(math.acos(dd)))
    srt = sorted(deltas)
    res.append((name, mode, round(max(deltas),1), round(srt[len(srt)//2],2), round(srt[int(len(srt)*0.95)],1)))
res.sort(key=lambda r: -r[2])
print("BONE | mode | max ddeg/f | median | p95")
for r in res: print(f"{r[0]:28s} {r[1]:10s} max={r[2]:7.1f} med={r[3]:6.2f} p95={r[4]:6.1f}")
# also: which bones have rotation_euler curves but rotation_mode QUATERNION (dead curves)?
print("\nDEAD-CURVE CHECK (euler curves but mode != euler):")
for name, d in by.items():
    bone = arm.pose.bones[name]
    if ('rotation_euler',0) in d and bone.rotation_mode == 'QUATERNION':
        print("  ", name, "mode=QUATERNION but has rotation_euler curves")
print("\nBones with NO curves at all (sample):", [b.name for b in arm.pose.bones if b.name not in by][:40])
json.dump(res, open('/home/hatch/workspace/pond-boots-work/w1-smoothing/bake_all.json','w'), indent=1)
