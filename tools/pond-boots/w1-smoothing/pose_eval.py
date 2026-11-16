import bpy, math
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath='/home/hatch/workspace/models-do-top15/out/v471-pond-v3.blend')
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
act = arm.animation_data.action
strip = act.layers[0].strips[0]
cb = strip.channelbags[0]
# raw F-curve values for thigh.L euler
from collections import defaultdict
by = defaultdict(dict)
for fc in cb.fcurves:
    dp = fc.data_path
    if 'pose.bones["' in dp:
        bone = dp.split('pose.bones["')[1].split('"]')[0]
        prop = dp.split('"].')[1]
        by[bone][(prop, fc.array_index)] = fc
print("thigh.L raw euler values (deg) at frames:")
for f in [1868, 1900, 1930, 1985, 2041, 2103]:
    e = [math.degrees(by['thigh.L'][('rotation_euler',i)].evaluate(f)) for i in range(3)]
    print(f"  f{f}: {[round(x,2) for x in e]}")
print("shin.L raw euler values (deg):")
for f in [1868, 1900, 1930, 1985, 2041, 2103]:
    e = [math.degrees(by['shin.L'][('rotation_euler',i)].evaluate(f)) for i in range(3)]
    print(f"  f{f}: {[round(x,2) for x in e]}")
print("upper_arm.L raw euler values (deg):")
for f in [1868, 1900, 1930, 1941, 1985, 2041, 2103]:
    e = [math.degrees(by['upper_arm.L'][('rotation_euler',i)].evaluate(f)) for i in range(3)]
    print(f"  f{f}: {[round(x,2) for x in e]}")
print("forearm.L raw euler values (deg):")
for f in [1868, 1900, 1930, 1941, 1985, 2040, 2041, 2042, 2103]:
    e = [math.degrees(by['forearm.L'][('rotation_euler',i)].evaluate(f)) for i in range(3)]
    print(f"  f{f}: {[round(x,2) for x in e]}")
# TRUE pose: depsgraph evaluated bone world Y-axis angle (from straight down), like probe_295_limbs
deps = bpy.context.evaluated_depsgraph_get()
def world_angle(bone_name, f):
    bpy.context.scene.frame_set(f)
    deps.update()
    ev = arm.evaluated_get(deps)
    pb = ev.pose.bones[bone_name]
    # world Y axis of bone
    y = (pb.matrix @ Vector((0,1,0))) - (pb.matrix @ Vector((0,0,0)))
    y = y.normalized()
    # angle from straight down (0,-1,0) in world, projected on X-Z? use full 3D angle from down
    down = Vector((0,0,-1))
    ang = math.degrees(math.acos(max(-1.0, min(1.0, y.dot(down)))))
    return round(ang,1)
print("\nTRUE world bone angle from straight-down (deg) [depsgraph pose]:")
for b in ['thigh.L','thigh.R','shin.L','shin.R','upper_arm.L','upper_arm.R','forearm.L','forearm.R']:
    print(f"  {b}: " + " ".join(f"f{f}={world_angle(b,f)}" for f in [1868,1930,1985,2041,2103]))
# constraints on key bones (are IK active?)
print("\nConstraints on thigh/shin/forearm (in the blend as loaded):")
for bname in ['thigh.L','shin.L','forearm.L','upper_arm.L']:
    pb = arm.pose.bones[bname]
    for c in pb.constraints:
        print(f"  {bname}: {c.type} '{c.name}' muted={c.mute} influence={c.influence}")
