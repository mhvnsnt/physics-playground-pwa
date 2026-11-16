"""Probe the Root euler composition: which euler component / sign rolls the
belly from facing the camera (-Y) to facing up (+Z), without changing the
torso image angle (the tip)?

Loads the un-yawed v5smooth bake, goes to f1985, reads the Root's current
euler (0, tip, 0), then tries roll on euler[2] = +90 / -90 deg and also
euler[0] = +90 / -90 deg, and reports the spine local-Z (belly) direction
and the torso image angle for each. Does NOT save.
"""
import bpy
import math
from mathutils import Vector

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
    # belly = spine local Z in world space
    m = spine.matrix
    belly = Vector((m[0][2], m[1][2], m[2][2]))
    # torso image angle: angle of (head - pelvis) in the image plane (X-Z),
    # measured like the retarget's probe (atan2 of world X vs -Z)
    hp = Vector(head_b.matrix.translation)
    pp = Vector(pelvis_b.matrix.translation)
    d = hp - pp
    torso_img = math.degrees(math.atan2(d.x, -d.z))
    return belly, torso_img

for fr in (1985, 1867):
    scene.frame_set(fr)
    bpy.context.view_layer.update()
    base_euler = tuple(root.rotation_euler)
    tip = base_euler[1]
    print("=== frame %d base Root euler=(%.3f, %.3f, %.3f) tip=%.1f deg ===" % (
        fr, base_euler[0], base_euler[1], base_euler[2], math.degrees(tip)))
    b0, t0 = belly_and_torso()
    print("  baseline: belly=(%.3f, %.3f, %.3f) torso_img=%.1f" % (
        b0.x, b0.y, b0.z, t0))
    for label, axis, val in (("euler[2]=+90", 2, math.pi/2),
                             ("euler[2]=-90", 2, -math.pi/2),
                             ("euler[0]=+90", 0, math.pi/2),
                             ("euler[0]=-90", 0, -math.pi/2)):
        root.rotation_euler = (base_euler[0], base_euler[1], base_euler[2])
        e = list(root.rotation_euler)
        e[axis] = val
        root.rotation_euler = e
        b, t = belly_and_torso()
        print("  %s: belly=(%.3f, %.3f, %.3f) angle_from_up=%.1f torso_img=%.1f" % (
            label, b.x, b.y, b.z,
            math.degrees(math.acos(max(-1, min(1, b.z)))),
            t))
    # restore
    root.rotation_euler = base_euler
    bpy.context.view_layer.update()
print("PROBE_DONE (blend NOT saved)")
