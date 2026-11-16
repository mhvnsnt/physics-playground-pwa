import bpy
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/browser_downloads/sess-730209713/browser-download-20261103T170424.632030939Z-5-Daldri_Final_2.02_H9dlq2G.blend")
rig=bpy.data.objects['Daldri Rig']
names=[b.name for b in rig.pose.bones]
for pat in ["upper_arm_fk","forearm_fk","hand_fk","shoulder","chest","torso","hips","spine_fk","neck","head","breast","cheek"]:
    m=[n for n in names if pat in n]
    print(pat, m[:40], len(m))
# body bbox in world, rest pose
import mathutils
body=bpy.data.objects['Daldri Body']
mw=body.matrix_world
pts=[mw @ v.co for v in body.data.vertices]
print("body bbox min", tuple(min(p[i] for p in pts) for i in range(3)), "max", tuple(max(p[i] for p in pts) for i in range(3)))
print("rig location", tuple(rig.location), "scale", tuple(rig.scale))
cam=bpy.context.scene.camera
print("camera", cam.name if cam else None, cam.location if cam else None, cam.rotation_euler if cam else None)
for o in bpy.data.objects:
    if o.type=='LIGHT': print("light", o.name, o.data.type, o.location)
print("world", bpy.context.scene.world.name if bpy.context.scene.world else None)
print("render", bpy.context.scene.render.engine, bpy.context.scene.render.resolution_x, bpy.context.scene.render.resolution_y)
# IK/FK properties on rig?
print("rig custom props sample", [(k, rig.get(k)) for k in rig.keys() if not k.startswith('_')][:20])
for pb in rig.pose.bones:
    if pb.name in ('thigh_fk.L','upper_arm_fk.L','hips','torso','chest'):
        print(pb.name, "loc", tuple(pb.location), "rot_mode", pb.rotation_mode, "constraints", [c.type for c in pb.constraints])
