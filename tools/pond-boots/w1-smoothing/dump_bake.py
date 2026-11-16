import bpy, json, math
from mathutils import Vector, Euler
bpy.ops.wm.open_mainfile(filepath='/home/hatch/workspace/models-do-top15/out/v471-pond-v3.blend')
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
act = arm.animation_data.action
print("ACTION:", act.name)
strip = act.layers[0].strips[0]
print("strip type:", type(strip).__name__, "dir:", [a for a in dir(strip) if 'channel' in a.lower() or 'fcurve' in a.lower()])
cb = strip.channelbags[0]
print("channelbag:", type(cb))
fcurves = cb.fcurves
print("fcurves:", len(fcurves))
from collections import defaultdict
by = defaultdict(dict)
for fc in fcurves:
    dp = fc.data_path
    if 'pose.bones["' in dp:
        bone = dp.split('pose.bones["')[1].split('"]')[0]
        prop = dp.split('"].')[1]
        by[bone][(prop, fc.array_index)] = fc
print("bones with curves:", len(by))
targets = ['Root','thigh.L','thigh.R','shin.L','shin.R','upper_arm.L','upper_arm.R','forearm.L','forearm.R','spine','spine.001','spine.002','spine.003','spine.004','spine.005','pelvis.L','pelvis.R']
out = {}
for name in targets:
    if name not in by: print(name, "NO CURVES"); continue
    d = by[name]
    series = []
    for f in range(1868, 2104):
        if ('rotation_quaternion',0) in d:
            q = [d[('rotation_quaternion',i)].evaluate(f) for i in range(4)]
        elif ('rotation_euler',0) in d:
            e = [d[('rotation_euler',i)].evaluate(f) for i in range(3)]
            q = list(Euler(e, 'XYZ').to_quaternion())
        else:
            q = [1,0,0,0]
        series.append(q)
    deltas = []
    for i in range(1, len(series)):
        q1 = Vector(series[i-1]).normalized(); q2 = Vector(series[i]).normalized()
        dd = min(1.0, abs(q1.dot(q2)))
        deltas.append(2*math.degrees(math.acos(dd)))
    srt = sorted(deltas)
    top = sorted(range(len(deltas)), key=lambda i: -deltas[i])[:8]
    out[name] = dict(max_delta=round(max(deltas),2), median_delta=round(srt[len(srt)//2],2),
                     p95_delta=round(srt[int(len(srt)*0.95)],2),
                     top=[(1868+i+1, round(float(deltas[i]),1)) for i in top])
    print(f"{name}: max={max(deltas):.1f} med={srt[len(srt)//2]:.2f} p95={srt[int(len(srt)*0.95)]:.2f} top={[(1868+i+1, round(float(deltas[i]),1)) for i in top]}")
    nkeys = {}
    for (prop, idx), fc in d.items():
        nkeys[prop] = nkeys.get(prop, 0) + sum(1 for kp in fc.keyframe_points if 1868 <= kp.co.x <= 2103)
    print("   keys in window:", nkeys)
json.dump(out, open('/home/hatch/workspace/pond-boots-work/w1-smoothing/bake_deltas.json','w'), indent=1)
