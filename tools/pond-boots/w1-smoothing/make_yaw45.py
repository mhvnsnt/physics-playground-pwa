import bpy, json, math
from mathutils import Vector, Euler

BLEND = '/home/hatch/workspace/models-do-top15/out/v471-pond-v5smooth.blend'
OUT = '/home/hatch/workspace/models-do-top15/out/v471-pond-v5smooth-yaw45.blend'
YAW_DEG = -45.0  # feet (+X) swing toward the camera (-Y); head recedes. Yaw about world Z.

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

# Euler-based per-frame deltas for the bones whose quaternion curves are dead leftovers.
for name in ['thigh.L', 'thigh.R', 'shin.L', 'shin.R', 'spine']:
    d = by[name]
    series = []
    for f in range(1868, 2104):
        e = [d[('rotation_euler', i)].evaluate(f) for i in range(3)]
        series.append(Euler(e, 'XYZ').to_quaternion())
    deltas = []
    for i in range(1, len(series)):
        q1 = Vector(series[i-1]).normalized(); q2 = Vector(series[i]).normalized()
        dd = min(1.0, abs(q1.dot(q2)))
        deltas.append(2*math.degrees(math.acos(dd)))
    srt = sorted(deltas)
    top = sorted(range(len(deltas)), key=lambda i: -deltas[i])[:5]
    print(f"EULER {name}: max={max(deltas):.1f} med={srt[len(srt)//2]:.2f} p95={srt[int(len(srt)*0.95)]:.2f} top={[(1868+i+1, round(float(deltas[i]), 1)) for i in top]}")

# Root bone rest orientation (for the record: which local axis is the tip).
rb = arm.pose.bones.get('Root')
print("Root bone matrix rest (col 0/1/2):",
      [tuple(round(v, 3) for v in rb.matrix_basis.col[i][:3]) for i in range(3)] if rb else None)
print("Armature obj rotation before:", tuple(round(math.degrees(a), 3) for a in arm.rotation_euler))

# Apply whole-body yaw at the OBJECT level: world Z rotation = yaw by definition.
# Belly stays up (no roll component), head/feet axis turns toward the camera.
arm.rotation_euler = (0.0, 0.0, math.radians(YAW_DEG))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print(f"SAVED yaw blend: {OUT} yaw_deg={YAW_DEG}")
print("Armature obj rotation after:", tuple(round(math.degrees(a), 3) for a in arm.rotation_euler))
