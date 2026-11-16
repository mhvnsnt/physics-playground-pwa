"""Probe the Root roll fix: try rotation_mode='ZYX' with euler=(0, tip, roll)
and the quaternion R = Ry(tip) @ Rz(roll), and report the belly direction
(spine local Z) and torso image angle at f1985 / f1867. Does NOT save.
Target: belly angle_from_up ~20 deg (matching the source front, 21.8 deg
at f1985) and torso_img unchanged from baseline.
"""
import bpy
import math
from mathutils import Vector, Matrix

scene = bpy.context.scene
arm = None
for ob in bpy.data.objects:
    if ob.type == 'ARMATURE':
        arm = ob
        break
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='POSE')
pb = arm.pose.bones
root = pb['Root']
spine = pb['spine']
head_b = pb['Face']
pelvis_b = pb['spine']

def belly_and_torso():
    bpy.context.view_layer.update()
    m = spine.matrix
    belly = Vector((m[0][2], m[1][2], m[2][2]))
    hp = Vector(head_b.matrix.translation)
    pp = Vector(pelvis_b.matrix.translation)
    d = hp - pp
    torso_img = math.degrees(math.atan2(d.x, -d.z))
    return belly, torso_img

for fr in (1985, 1867):
    scene.frame_set(fr)
    bpy.context.view_layer.update()
    base_mode = root.rotation_mode
    base_euler = tuple(root.rotation_euler)
    tip = base_euler[1]
    b0, t0 = belly_and_torso()
    print("=== frame %d base mode=%s euler=(%.3f, %.3f, %.3f) tip=%.1f ===" % (
        fr, base_mode, base_euler[0], base_euler[1], base_euler[2], math.degrees(tip)))
    print("  baseline: belly=(%.3f, %.3f, %.3f) angle_from_up=%.1f torso_img=%.1f" % (
        b0.x, b0.y, b0.z, math.degrees(math.acos(max(-1, min(1, b0.z)))), t0))
    # --- try ZYX euler ---
    for roll_deg in (90, -90):
        root.rotation_mode = 'ZYX'
        root.rotation_euler = (0.0, tip, math.radians(roll_deg))
        b, t = belly_and_torso()
        print("  ZYX euler=(0, tip, %+d): belly=(%.3f, %.3f, %.3f) angle_from_up=%.1f torso_img=%.1f" % (
            roll_deg, b.x, b.y, b.z,
            math.degrees(math.acos(max(-1, min(1, b.z)))), t))
    # --- try quaternion R = Ry(tip) @ Rz(roll) ---
    for roll_deg in (90, -90):
        R = Matrix.Rotation(tip, 4, 'Y') @ Matrix.Rotation(math.radians(roll_deg), 4, 'Z')
        root.rotation_mode = 'QUATERNION'
        root.rotation_quaternion = R.to_quaternion()
        b, t = belly_and_torso()
        print("  QUAT Ry(tip)@Rz(%+d): belly=(%.3f, %.3f, %.3f) angle_from_up=%.1f torso_img=%.1f" % (
            roll_deg, b.x, b.y, b.z,
            math.degrees(math.acos(max(-1, min(1, b.z)))), t))
    # restore
    root.rotation_mode = base_mode
    root.rotation_euler = base_euler
    bpy.context.view_layer.update()
print("PROBE_DONE (blend NOT saved)")
