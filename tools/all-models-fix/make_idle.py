import bpy, math
from mathutils import Quaternion
SRC = "/home/hatch/workspace/all-models-fix/astra/astra_work.blend"
OUT = "/home/hatch/workspace/all-models-fix/astra/astra_idle.blend"
bpy.ops.wm.open_mainfile(filepath=SRC)
arm = bpy.data.objects['Armature_Astra']
bpy.context.view_layer.objects.active = arm
# keep all original actions alive on save (orphans are purged otherwise)
for act in bpy.data.actions:
    act.use_fake_user = True
act = bpy.data.actions.new(name="AUTHORED_idle_astra")
arm.animation_data_create()
arm.animation_data.action = act
pb = arm.pose.bones
def setloc(bone, val, frame):
    b = pb.get(bone)
    if not b: return False
    b.location = val; b.keyframe_insert(data_path="location", frame=frame); return True
def setquat(bone, axis, angle, frame):
    b = pb.get(bone)
    if not b: return False
    b.rotation_quaternion = Quaternion(axis, angle); b.keyframe_insert(data_path="rotation_quaternion", frame=frame); return True
def seteuler(bone, val, frame):
    b = pb.get(bone)
    if not b: return False
    b.rotation_euler = val; b.keyframe_insert(data_path="rotation_euler", frame=frame); return True
# 31-frame loop, frame 31 = frame 1 values. Astra is ~2.24 units tall (Spooki was
# ~20 with bob 0.25), so bob is scaled to 0.028. Angles are scale-free, kept gentle.
for f in range(1, 32):
    t = (f - 1) / 30.0 * 2 * math.pi
    s = math.sin(t)
    setloc("root", (0, 0, 0.028 * s), f)
    setquat("torso", (1, 0, 0), 0.02 * s, f)
    setquat("chest", (1, 0, 0), 0.015 * s, f)
    seteuler("shoulder.L", (0.04 * s, 0, 0), f)
    seteuler("shoulder.R", (-0.04 * s, 0, 0), f)
sc = bpy.context.scene; sc.frame_start = 1; sc.frame_end = 31
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("IDLE AUTHORED", OUT)
for act in bpy.data.actions:
    print("ACTION", act.name, act.frame_range[:], "fake_user", act.use_fake_user)
