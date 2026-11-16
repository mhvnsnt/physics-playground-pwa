"""Probe full euler series for chosen bones from a bake (no save)."""
import bpy, json, math, sys
from mathutils import Euler

argv = sys.argv[sys.argv.index("--") + 1:]
BLEND, FIRST, LAST = argv[0], int(argv[1]), int(argv[2])
NAMES = argv[3].split(",")

bpy.ops.wm.open_mainfile(filepath=BLEND)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
act = arm.animation_data.action
cb = act.layers[0].strips[0].channelbags[0]
from collections import defaultdict
by = defaultdict(dict)
for fc in cb.fcurves:
    dp = fc.data_path
    if 'pose.bones["' in dp:
        bone = dp.split('pose.bones["')[1].split('"]')[0]
        prop = dp.split('"].')[1]
        by[bone][(prop, fc.array_index)] = fc

for name in NAMES:
    d = by[name]
    vals = []
    for f in range(FIRST, LAST + 1):
        e = [d[('rotation_euler', i)].evaluate(f) for i in range(3)]
        vals.append([round(math.degrees(v), 1) for v in e])
    print(f"SERIES {name}:")
    for i, f in enumerate(range(FIRST, LAST + 1)):
        print(f"  f{f}: {vals[i]}")
