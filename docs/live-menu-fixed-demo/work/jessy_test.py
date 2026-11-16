import bpy, os, mathutils
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="/home/hatch/workspace/all-models-work/phone-glbs/jessy_phone.glb")
meshes=[o for o in bpy.data.objects if o.type=='MESH' and o.name not in ('Icosphere','Icosphere.001')]
arm=[o for o in bpy.data.objects if o.type=='ARMATURE' and o.name=='Rig.BloodySussy'][0]
bpy.context.scene.world=bpy.data.worlds.new("W"); bpy.context.scene.world.use_nodes=True
bg=bpy.context.scene.world.node_tree.nodes["Background"]; bg.inputs[0].default_value=(0.85,0.85,0.86,1); bg.inputs[1].default_value=1.0
bpy.ops.object.light_add(type='SUN',location=(2,-2,5)); bpy.context.active_object.data.energy=3
bpy.ops.object.light_add(type='AREA',location=(-3,-3,3)); bpy.context.active_object.data.energy=400
mins=[1e9]*3; maxs=[-1e9]*3
for o in meshes:
    for c in o.bound_box:
        w=o.matrix_world@mathutils.Vector(c)
        for i in range(3): mins[i]=min(mins[i],w[i]); maxs[i]=max(maxs[i],w[i])
cx,cy,cz=[(a+b)/2 for a,b in zip(mins,maxs)]; size=max(maxs[i]-mins[i] for i in range(3))
print("SIZE",size,"CENTER",cx,cy,cz)
bpy.ops.object.camera_add(location=(cx, cy-size*1.2, cz+size*0.15)); cam=bpy.context.active_object; cam.data.lens=40
d=mathutils.Vector((cx,cy,cz))-cam.location; cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
bpy.context.scene.camera=cam
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=8; sc.cycles.device='CPU'; sc.render.resolution_x=480; sc.render.resolution_y=480; sc.render.image_settings.file_format='PNG'
bpy.context.view_layer.objects.active=arm; bpy.ops.object.mode_set(mode='POSE'); pb=arm.pose.bones
# list IK bones
for n in ['hand_ik.L','hand_ik.R','foot_ik.L','foot_ik.R','upper_arm_ik.L','thigh_ik.L','shin_ik.L']:
    if n in pb: print("IKBONE",n, pb[n].location.copy(), pb[n].rotation_mode)
def rot(name,rx,ry,rz):
    if name in pb:
        pb[name].rotation_mode='XYZ'; pb[name].rotation_euler=(rx,ry,rz); print("ROT",name,(rx,ry,rz))
rot('hips',0,0,0.12); rot('torso',0.12,0,0.15); rot('chest',0.12,0,0.1); rot('neck',0,0.1,0); rot('head',0,0.35,0)
rot('upper_arm_fk.L',-0.9,0,0.4); rot('forearm_fk.L',1.0,0,0); rot('upper_arm_fk.R',0.4,0,-0.5); rot('forearm_fk.R',0.9,0,0)
rot('thigh_fk.L',-0.15,0,0); rot('shin_fk.L',0.25,0,0); rot('thigh_fk.R',-0.7,0,0); rot('shin_fk.R',1.1,0,0)
# IK target moves (pose-space location offsets)
for name,off in [('hand_ik.L',(0,0.3,0.3)),('hand_ik.R',(0,-0.1,-0.2)),('foot_ik.R',(0,0.25,0.1))]:
    if name in pb:
        pb[name].location = pb[name].location + mathutils.Vector(off); print("IKMOVE",name,off)
bpy.context.view_layer.update()
sc.render.filepath="/home/hatch/workspace/live-menu-fixed-demo/work/jessy_test.png"
bpy.ops.render.render(write_still=True)
print("TEST_DONE")
