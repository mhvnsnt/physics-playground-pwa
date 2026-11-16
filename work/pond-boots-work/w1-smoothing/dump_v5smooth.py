import bpy, json, math
from mathutils import Vector, Euler

bpy.ops.wm.open_mainfile(filepath='/home/hatch/workspace/models-do-top15/out/v471-pond-v5smooth.blend')
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
print("ARMATURE:", arm.name, "obj rotation_euler:", tuple(round(math.degrees(a), 3) for a in arm.rotation_euler),
      "obj location:", tuple(round(v, 3) for v in arm.location))
act = arm.animation_data.action
print("ACTION:", act.name)
cb = act.layers[0].strips[0].channelbags[0]
fcurves = cb.fcurves
from collections import defaultdict
by = defaultdict(dict)
for fc in fcurves:
    dp = fc.data_path
    if 'pose.bones["' in dp:
        bone = dp.split('pose.bones["')[1].split('"]')[0]
        prop = dp.split('"].')[1]
        by[bone][(prop, fc.array_index)] = fc
print("bones with curves:", len(by))
targets = ['Root', 'thigh.L', 'thigh.R', 'shin.L', 'shin.R', 'upper_arm.L', 'upper_arm.R',
           'forearm.L', 'forearm.R', 'spine', 'spine.001', 'pelvis.L', 'pelvis.R']
out = {}
for name in targets:
    if name not in by:
        print(name, "NO CURVES"); continue
    d = by[name]
    series = []
    for f in range(1868, 2104):
        if ('rotation_quaternion', 0) in d:
            q = [d[('rotation_quaternion', i)].evaluate(f) for i in range(4)]
        elif ('rotation_euler', 0) in d:
            e = [d[('rotation_euler', i)].evaluate(f) for i in range(3)]
            q = list(Euler(e, 'XYZ').to_quaternion())
        else:
            q = [1, 0, 0, 0]
        series.append(q)
    deltas = []
    for i in range(1, len(series)):
        q1 = Vector(series[i-1]).normalized(); q2 = Vector(series[i]).normalized()
        dd = min(1.0, abs(q1.dot(q2)))
        deltas.append(2*math.degrees(math.acos(dd)))
    srt = sorted(deltas)
    top = sorted(range(len(deltas)), key=lambda i: -deltas[i])[:8]
    out[name] = dict(max_delta=round(max(deltas), 2), median_delta=round(srt[len(srt)//2], 2),
                     p95_delta=round(srt[int(len(srt)*0.95)], 2),
                     top=[(1868+i+1, round(float(deltas[i]), 1)) for i in top])
    print(f"{name}: max={max(deltas):.1f} med={srt[len(srt)//2]:.2f} p95={srt[int(len(srt)*0.95)]:.2f} top={[(1868+i+1, round(float(deltas[i]), 1)) for i in top]}")
    nkeys = {}
    for (prop, idx), fc in d.items():
        nkeys[prop] = nkeys.get(prop, 0) + sum(1 for kp in fc.keyframe_points if 1868 <= kp.co.x <= 2103)
    print("   keys in window:", nkeys)

# Raw euler values at the old snap frames, to show the hold-then-snap is gone.
for name in ['forearm.L', 'upper_arm.L', 'forearm.R', 'upper_arm.R', 'Root']:
    d = by[name]
    vals = {}
    for f in [1868, 1930, 1941, 1985, 2040, 2041, 2103]:
        e = [d[('rotation_euler', i)].evaluate(f) for i in range(3)]
        vals[f] = [round(math.degrees(v), 1) for v in e]
    print(f"EULER {name}:", json.dumps(vals))
    out[name + "_euler_deg"] = vals

json.dump(out, open('/home/hatch/workspace/pond-boots-work/w1-smoothing/bake_v5smooth_deltas.json', 'w'), indent=1)
print("WROTE bake_v5smooth_deltas.json")
