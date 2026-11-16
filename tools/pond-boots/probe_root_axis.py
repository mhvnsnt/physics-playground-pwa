import bpy, math, mathutils

arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode="POSE")
pb = arm.pose.bones
root = pb["Root"]
print("ROOT rest matrix basis (columns = local X,Y,Z in armature space):")
m = root.bone.matrix_local
for i, name in enumerate(["X", "Y", "Z"]):
    col = (m[0][i], m[1][i], m[2][i])
    print("  local %s -> (%.3f, %.3f, %.3f)" % (name, col[0], col[1], col[2]))
print("ROOT head:", tuple(round(v, 3) for v in root.bone.head_local),
      "tail:", tuple(round(v, 3) for v in root.bone.tail_local))
print("ROOT rotation_mode:", root.rotation_mode)

def face_head():
    return tuple(round(v, 3) for v in pb["Face"].head)

# rest position of the head
bpy.context.scene.frame_set(1)
bpy.context.view_layer.update()
print("Face head at rest:", face_head())

for axis in range(3):
    root.rotation_mode = "XYZ"
    root.rotation_euler = (0, 0, 0)
    root.rotation_euler[axis] = 0.5
    bpy.context.view_layer.update()
    print("Root rot axis %d +0.5 rad -> Face head:" % axis, face_head())
    root.rotation_euler = (0, 0, 0)
bpy.context.view_layer.update()
print("Face head back to rest:", face_head())
