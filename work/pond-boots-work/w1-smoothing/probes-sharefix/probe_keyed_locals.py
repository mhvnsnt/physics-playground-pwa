"""Read keyed local rotations for thigh/shin/foot + Root at W1 tops, for one blend."""
import bpy, sys, math
argv = sys.argv[sys.argv.index("--") + 1:]
path = argv[0]
bpy.ops.wm.open_mainfile(filepath=path)
rig = bpy.data.objects["tsuyu rig"]
# find the baked action (largest fcurve count)
act = max(bpy.data.actions, key=lambda a: sum(
    len(list(a.layers[0].strips[0].channelbag(s).fcurves))
    for s in a.slots) if a.slots else 0)
print("ACTION:", act.name)
slot = list(act.slots)[0]
fcs = {(f.data_path, f.array_index): f
       for f in act.layers[0].strips[0].channelbag(slot).fcurves}
def ev(dp, idx, frame):
    f = fcs.get((dp, idx))
    return f.evaluate(frame) if f else None
for frame in (1896, 1946, 1999, 2047):
    print("FRAME %d" % frame)
    for bone in ("Root", "thigh.L", "thigh.R", "shin.L", "shin.R"):
        dp = 'pose.bones["%s"].rotation_euler' % bone
        vals = [ev(dp, i, frame) for i in range(3)]
        if any(v is None for v in vals):
            dpq = 'pose.bones["%s"].rotation_quaternion' % bone
            qv = [ev(dpq, i, frame) for i in range(4)]
            print("  %-8s quat %s" % (bone, [round(v, 3) if v is not None else None for v in qv]))
        else:
            print("  %-8s euler deg %s" % (bone, [round(math.degrees(v), 1) for v in vals]))
    # spine.001 (share target) euler if keyed
    dp = 'pose.bones["spine.001"].rotation_euler'
    vals = [ev(dp, i, frame) for i in range(3)]
    print("  spine.001 euler deg %s" % ([round(math.degrees(v), 1) for v in vals] if all(v is not None for v in vals) else "not-euler-keyed"))
