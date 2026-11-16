import bpy, sys, math
argv = sys.argv[sys.argv.index("--") + 1:]
path = argv[0]
bpy.ops.wm.open_mainfile(filepath=path)
rig = bpy.data.objects["tsuyu rig"]
pb = rig.pose.bones
scene = bpy.context.scene
def w(bn):
    return rig.matrix_world @ pb[bn].head
for f in (1896, 1946, 1999, 2047):
    scene.frame_set(f)
    bpy.context.view_layer.update()
    h = w("spine"); t = rig.matrix_world @ pb["spine.003"].tail
    d = t - h
    horiz = math.sqrt(d.x ** 2 + d.y ** 2)
    print("TORSO f%d aboveHoriz=%.1fdeg pelvisHeadZ=%.3f" % (f, math.degrees(math.atan2(d.z, horiz)), h.z))
