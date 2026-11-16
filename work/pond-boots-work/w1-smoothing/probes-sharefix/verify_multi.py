"""Multi-frame v7-vs-v10 geometry check: spine head Z, foot Z, torso angle."""
import bpy, sys, math
argv = sys.argv[sys.argv.index("--") + 1:]
path = argv[0]
bpy.ops.wm.open_mainfile(filepath=path)
rig = bpy.data.objects["tsuyu rig"]
pb = rig.pose.bones
scene = bpy.context.scene
def w(bn):
    b = pb[bn]
    return rig.matrix_world @ b.head
def torso_angle_deg():
    h = w("spine"); t = rig.matrix_world @ pb["spine.003"].tail
    d = t - h
    horiz = math.sqrt(d.x ** 2 + d.y ** 2)
    return round(math.degrees(math.atan2(d.z, horiz)), 1)
for f in (1871, 1896, 1926, 1946, 1999, 2028, 2079):
    scene.frame_set(f)
    bpy.context.view_layer.update()
    print("FRAME %d spineHeadZ=%.3f footL_Z=%.3f footR_Z=%.3f torsoAboveHoriz=%sdeg rootY=%.1f" % (
        f, w("spine").z, w("foot.L").z, w("foot.R").z, torso_angle_deg(),
        math.degrees(pb["Root"].rotation_euler.y)))
