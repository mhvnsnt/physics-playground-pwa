"""Baked limb image-plane angles: atan2(dX, -dZ) of world head->tail, vs source CSV."""
import bpy, sys, math
argv = sys.argv[sys.argv.index("--") + 1:]
path = argv[0]
bpy.ops.wm.open_mainfile(filepath=path)
rig = bpy.data.objects["tsuyu rig"]
pb = rig.pose.bones
scene = bpy.context.scene
def img_ang(bn):
    b = pb[bn]
    h = rig.matrix_world @ b.head
    t = rig.matrix_world @ b.tail
    return math.degrees(math.atan2(t.x - h.x, -(t.z - h.z)))
for f in (1896, 1946, 1999, 2047):
    scene.frame_set(f)
    bpy.context.view_layer.update()
    print("FRAME %d thighL=%6.1f thighR=%6.1f shinL=%6.1f shinR=%6.1f torso(spine->spine.003tail)=%6.1f" % (
        f, img_ang("thigh.L"), img_ang("thigh.R"), img_ang("shin.L"), img_ang("shin.R"),
        math.degrees(math.atan2(
            (rig.matrix_world @ pb["spine.003"].tail).x - (rig.matrix_world @ pb["spine"].head).x,
            -((rig.matrix_world @ pb["spine.003"].tail).z - (rig.matrix_world @ pb["spine"].head).z)))))
