import bpy, mathutils
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/browser_downloads/sess-3768164200/browser-download-20261102T210359.398904204Z-0-Jessy_v2.blend")
arm=[o for o in bpy.data.objects if o.type=='ARMATURE' and o.name=='Rig.BloodySussy'][0]
sc=bpy.context.scene
print("CAM", sc.camera.name if sc.camera else None, "ENGINE", sc.render.engine, "RES", sc.render.resolution_x, sc.render.resolution_y)
print("LIGHTS", [o.name for o in bpy.data.objects if o.type=='LIGHT'])
# check IK/FK switch props on a few bones
bpy.context.view_layer.objects.active=arm; bpy.ops.object.mode_set(mode='POSE'); pb=arm.pose.bones
for n in ['upper_arm_ik.L','upper_arm_fk.L','thigh_ik.L']:
    if n in pb:
        print("BONEPROPS", n, {k: pb[n].get(k) for k in pb[n].keys() if not k.startswith('_')})
def rot(name,rx,ry,rz):
    if name in pb:
        pb[name].rotation_mode='XYZ'; pb[name].rotation_euler=(rx,ry,rz); print("ROT",name)
rot('hips',0,0,0.12); rot('torso',0.12,0,0.15); rot('chest',0.12,0,0.1); rot('neck',0,0.1,0); rot('head',0,0.35,0)
rot('upper_arm_fk.L',-0.9,0,0.4); rot('forearm_fk.L',1.0,0,0); rot('hand_fk.L',0.3,0,0)
rot('upper_arm_fk.R',0.4,0,-0.5); rot('forearm_fk.R',0.9,0,0); rot('hand_fk.R',0.3,0,0)
rot('thigh_fk.L',-0.15,0,0); rot('shin_fk.L',0.25,0,0); rot('foot_fk.L',0.1,0,0)
rot('thigh_fk.R',-0.7,0,0); rot('shin_fk.R',1.1,0,0); rot('foot_fk.R',0.5,0,0)
bpy.context.view_layer.update()
sc.render.engine='CYCLES'; sc.cycles.samples=8; sc.cycles.device='CPU'; sc.render.resolution_x=480; sc.render.resolution_y=480; sc.render.image_settings.file_format='PNG'
sc.render.filepath="/home/hatch/workspace/live-menu-fixed-demo/work/jessy_blend_test.png"
bpy.ops.render.render(write_still=True)
print("BLEND_TEST_DONE")
