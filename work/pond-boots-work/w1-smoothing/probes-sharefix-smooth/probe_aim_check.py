"""Aim check: bone matrix Y-column (world long axis) vs head->tail vs _dt target."""
import bpy, sys, math, csv
argv = sys.argv[sys.argv.index("--") + 1:]
path, frame = argv[0], int(argv[1])
bpy.ops.wm.open_mainfile(filepath=path)
rig = bpy.data.objects["tsuyu rig"]
pb = rig.pose.bones
scene = bpy.context.scene
scene.frame_set(frame)
bpy.context.view_layer.update()
rows = {int(float(r["frame"])) + 1: r for r in
        csv.DictReader(open("/home/hatch/workspace/pond-boots-work/w1-smoothing/v471_pose_smooth.csv"))}
r = rows[frame]
def seg(x1, y1, x2, y2):
    return math.atan2(float(r[x2 + "_x"]) - float(r[x1 + "_x"]),
                      -(float(r[y2 + "_y"]) - float(r[y1 + "_y"])))
segs = {"thigh.L": seg("l_hip", "l_hip", "l_knee", "l_knee"),
        "thigh.R": seg("r_hip", "r_hip", "r_knee", "r_knee"),
        "shin.L": seg("l_knee", "l_knee", "l_ankle", "l_ankle"),
        "shin.R": seg("r_knee", "r_knee", "r_ankle", "r_ankle")}
for bn, ang in segs.items():
    b = pb[bn]
    # matrix Y column = bone long axis in armature space
    my = b.matrix.to_3x3() @ __import__("mathutils").Vector((0.0, 1.0, 0.0))
    h, t = b.head, b.tail
    d = (t - h)
    dn = d.normalized()
    dt = __import__("mathutils").Vector((math.sin(ang), 0.0, -math.cos(ang)))
    print("%s f%d srcAng=%6.1f _dt=(%5.2f,%5.2f,%5.2f) matrixY=(%5.2f,%5.2f,%5.2f) headTail=(%5.2f,%5.2f,%5.2f) dot(matrixY,_dt)=%5.2f" % (
        bn, frame, math.degrees(ang), dt.x, dt.y, dt.z, my.x, my.y, my.z,
        dn.x, dn.y, dn.z, my.dot(dt)))
print("Root euler deg:", [round(math.degrees(a), 1) for a in pb["Root"].rotation_euler])
