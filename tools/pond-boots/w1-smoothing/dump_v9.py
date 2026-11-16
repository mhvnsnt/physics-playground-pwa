"""Corrected bake dump, v9 variant (quaternion-aware).

METER: Quaternion.rotation_difference() per frame (the corrected meter).
Bones keyed as rotation_euler (v2-v8) are read from euler curves;
bones keyed as rotation_quaternion (v9 forearms) are read from the
quaternion curves directly. Never Vector(quaternion) (drops the 4th
component) and never read dead curves first.
Usage: blender -b <blend> --python dump_v9.py -- <blend> <first> <last> <out.json>
"""
import bpy, json, math, sys
from mathutils import Euler, Quaternion

argv = sys.argv[sys.argv.index("--") + 1:]
BLEND, FIRST, LAST, OUT = argv[0], int(argv[1]), int(argv[2]), argv[3]

bpy.ops.wm.open_mainfile(filepath=BLEND)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
print("ARMATURE:", arm.name, "obj rot:", tuple(round(math.degrees(a), 2) for a in arm.rotation_euler))
act = arm.animation_data.action
print("ACTION:", act.name)
cb = act.layers[0].strips[0].channelbags[0]
from collections import defaultdict
by = defaultdict(dict)
for fc in cb.fcurves:
    dp = fc.data_path
    if 'pose.bones["' in dp:
        bone = dp.split('pose.bones["')[1].split('"]')[0]
        prop = dp.split('"].')[1]
        by[bone][(prop, fc.array_index)] = fc
print("bones with curves:", len(by))

targets = ['Root', 'thigh.L', 'thigh.R', 'shin.L', 'shin.R', 'foot.L', 'foot.R',
           'upper_arm.L', 'upper_arm.R', 'forearm.L', 'forearm.R',
           'shoulder.L', 'shoulder.R', 'spine', 'spine.001', 'spine.002', 'spine.003',
           'pelvis.L', 'pelvis.R', 'neck', 'head']
out = {}
for name in targets:
    if name not in by:
        out[name] = {"curves": False}
        print(name, "NO CURVES")
        continue
    d = by[name]
    bone = arm.pose.bones[name]
    mode = bone.rotation_mode
    # v9: quaternion-mode bones (forearms) read the quaternion curves
    # directly; euler-mode bones read euler. Never the dead leftovers.
    use_quat = (mode == "QUATERNION" and ('rotation_quaternion', 0) in d)
    if not use_quat and ('rotation_euler', 0) not in d:
        out[name] = {"curves": True, "mode": mode, "no_euler": True}
        print(name, "has curves but NO rotation_euler (mode", mode, ")")
        continue
    series = []
    for f in range(FIRST, LAST + 1):
        if use_quat:
            q = [d[('rotation_quaternion', i)].evaluate(f) for i in range(4)]
            series.append(Quaternion(q))
        else:
            e = [d[('rotation_euler', i)].evaluate(f) for i in range(3)]
            series.append(Euler(e, mode if mode in ('XYZ', 'XZY', 'YXZ', 'YZX', 'ZXY', 'ZYX') else 'XYZ').to_quaternion())
    deltas = [series[i].rotation_difference(series[i - 1]).angle for i in range(1, len(series))]
    deltas = [math.degrees(x) for x in deltas]
    srt = sorted(deltas)
    # euler ranges (deg) per component (euler bones only)
    eranges = {}
    if not use_quat:
        for ci, comp in enumerate('XYZ'):
            vals = [d[('rotation_euler', ci)].evaluate(f) for f in range(FIRST, LAST + 1)]
            eranges[comp] = round(math.degrees(max(vals) - min(vals)), 1)
    top = sorted(range(len(deltas)), key=lambda i: -deltas[i])[:6]
    nkeys = {}
    for (prop, idx), fc in d.items():
        nkeys[prop] = nkeys.get(prop, 0) + sum(1 for kp in fc.keyframe_points if FIRST <= kp.co.x <= LAST)
    out[name] = dict(mode=mode, keyed=("quaternion" if use_quat else "euler"),
                     max_delta=round(max(deltas), 2),
                     median_delta=round(srt[len(srt) // 2], 2),
                     p95_delta=round(srt[int(len(srt) * 0.95)], 2),
                     euler_range_deg=eranges,
                     top=[(FIRST + i + 1, round(float(deltas[i]), 1)) for i in top],
                     keys_in_window=nkeys)
    print(f"{name}: mode={mode} keyed={'quat' if use_quat else 'euler'} max={max(deltas):.1f} med={srt[len(srt)//2]:.2f} p95={srt[int(len(srt)*0.95)]:.2f} range={eranges} top={[(FIRST+i+1, round(float(deltas[i]),1)) for i in top]} keys={nkeys}")

# euler values at the flip window f56-64 for the left forearm + right side
for name in ['forearm.L', 'upper_arm.L', 'forearm.R', 'upper_arm.R', 'thigh.L', 'thigh.R']:
    if name in by and ('rotation_euler', 0) in by[name]:
        d = by[name]
        vals = {}
        for f in [1, 45, 56, 57, 60, 63, 64, 92]:
            e = [d[('rotation_euler', i)].evaluate(f) for i in range(3)]
            vals[f] = [round(math.degrees(v), 1) for v in e]
        print(f"EULER {name}:", json.dumps(vals))
        out[name + "_euler_deg"] = vals

json.dump(out, open(OUT, 'w'), indent=1)
print("WROTE", OUT)
