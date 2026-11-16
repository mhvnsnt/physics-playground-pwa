"""Roll check across ALL W1 frames (1868-2103): Root euler Z must be +90.0 deg."""
import bpy, sys, math
argv = sys.argv[sys.argv.index("--") + 1:]
path = argv[0]
bpy.ops.wm.open_mainfile(filepath=path)
rig = bpy.data.objects["tsuyu rig"]
act = max(bpy.data.actions, key=lambda a: sum(
    len(list(a.layers[0].strips[0].channelbag(s).fcurves))
    for s in a.slots) if a.slots else 0)
slot = list(act.slots)[0]
fcs = {(f.data_path, f.array_index): f
       for f in act.layers[0].strips[0].channelbag(slot).fcurves}
rz = fcs.get(('pose.bones["Root"].rotation_euler', 2))
ry = fcs.get(('pose.bones["Root"].rotation_euler', 1))
bad = []
for fr in range(1868, 2104):
    z = math.degrees(rz.evaluate(fr))
    if abs(z - 90.0) > 0.01:
        bad.append((fr, round(z, 2)))
print("ROLL_CHECK action=%s frames=%d bad=%d" % (act.name, 2103 - 1868 + 1, len(bad)))
print("ROLL_CHECK bad frames (first 10):", bad[:10])
print("ROLL_CHECK Root tip Y at f1896=%.1f f1946=%.1f f1999=%.1f f2047=%.1f" % (
    math.degrees(ry.evaluate(1896)), math.degrees(ry.evaluate(1946)),
    math.degrees(ry.evaluate(1999)), math.degrees(ry.evaluate(2047))))
