"""Leg geometry probe: thigh/shin/foot head+tail world Z at W1 tops, for one blend."""
import bpy, sys, math
argv = sys.argv[sys.argv.index("--") + 1:]
path = argv[0]
bpy.ops.wm.open_mainfile(filepath=path)
rig = bpy.data.objects["tsuyu rig"]
pb = rig.pose.bones
scene = bpy.context.scene
def w(bn, end="head"):
    b = pb[bn]
    p = b.head if end == "head" else b.tail
    return rig.matrix_world @ p
for f in (1896, 1946, 1999, 2047):
    scene.frame_set(f)
    bpy.context.view_layer.update()
    print("FRAME %d" % f)
    for bn in ("thigh.L", "thigh.R", "shin.L", "shin.R", "foot.L", "foot.R"):
        print("  %-8s headZ=%.3f tailZ=%.3f" % (bn, w(bn).z, w(bn, "tail").z))
    print("  pelvis(spine) headZ=%.3f  Root tipY=%.1f" % (
        w("spine").z, math.degrees(pb["Root"].rotation_euler.y)))
