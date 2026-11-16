"""Print baked forearm euler X for frames 15-26 (probe the f20 spike)."""
import bpy
import math
import sys

blend = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.open_mainfile(filepath=blend)
arm = None
for ob in bpy.data.objects:
    if ob.type == "ARMATURE":
        arm = ob
        break
act = arm.animation_data.action
print("action:", act.name)
for bone in ("forearm.L", "forearm.R", "upper_arm.L", "upper_arm.R"):
    fc = {}
    for fcu in act.layers[0].strips[0].channelbags[0].fcurves:
        if fcu.data_path == f'pose.bones["{bone}"].rotation_euler':
            fc[fcu.array_index] = fcu
    vals = []
    for f in range(15, 27):
        e = [fc[i].evaluate(f) if i in fc else 0.0 for i in range(3)]
        vals.append((f, round(math.degrees(e[0]), 1)))
    print(bone, vals)
