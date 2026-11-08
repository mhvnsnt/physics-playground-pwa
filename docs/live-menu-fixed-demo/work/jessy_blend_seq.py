import bpy, os
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/browser_downloads/sess-3768164200/browser-download-20261102T210359.398904204Z-0-Jessy_v2.blend")
arm=[o for o in bpy.data.objects if o.type=='ARMATURE' and o.name=='Rig.BloodySussy'][0]
sc=bpy.context.scene
bpy.context.view_layer.objects.active=arm; bpy.ops.object.mode_set(mode='POSE'); pb=arm.pose.bones
outdir="/home/hatch/workspace/live-menu-fixed-demo/work/jessy_seq"; os.makedirs(outdir, exist_ok=True)
def pose_dict(kind):
    d={}
    def put(k,v):
        if k in pb: d[k]=v
    if kind=='A':
        put('hips',(0,0,0)); put('torso',(0.05,0,0)); put('chest',(0.03,0,0)); put('neck',(0,0,0)); put('head',(0,0,0))
        put('upper_arm_fk.L',(0.25,0,0.2)); put('forearm_fk.L',(0.35,0,0)); put('hand_fk.L',(0.1,0,0))
        put('upper_arm_fk.R',(0.25,0,-0.2)); put('forearm_fk.R',(0.35,0,0)); put('hand_fk.R',(0.1,0,0))
        put('thigh_fk.L',(-0.1,0,0)); put('shin_fk.L',(0.2,0,0)); put('foot_fk.L',(0.1,0,0))
        put('thigh_fk.R',(-0.1,0,0)); put('shin_fk.R',(0.2,0,0)); put('foot_fk.R',(0.1,0,0))
    elif kind=='B':
        put('hips',(0,0,0.12)); put('torso',(0.12,0,0.15)); put('chest',(0.12,0,0.1)); put('neck',(0,0.1,0)); put('head',(0,0.35,0))
        put('upper_arm_fk.L',(-0.9,0,0.4)); put('forearm_fk.L',(1.0,0,0)); put('hand_fk.L',(0.3,0,0))
        put('upper_arm_fk.R',(0.4,0,-0.5)); put('forearm_fk.R',(0.9,0,0)); put('hand_fk.R',(0.3,0,0))
        put('thigh_fk.L',(-0.15,0,0)); put('shin_fk.L',(0.25,0,0)); put('foot_fk.L',(0.1,0,0))
        put('thigh_fk.R',(-0.7,0,0)); put('shin_fk.R',(1.1,0,0)); put('foot_fk.R',(0.5,0,0))
    else:
        put('hips',(0,0,-0.12)); put('torso',(0.12,0,-0.15)); put('chest',(0.12,0,-0.1)); put('neck',(0,-0.1,0)); put('head',(0,-0.35,0))
        put('upper_arm_fk.L',(0.4,0,0.5)); put('forearm_fk.L',(0.9,0,0)); put('hand_fk.L',(0.3,0,0))
        put('upper_arm_fk.R',(-0.9,0,-0.4)); put('forearm_fk.R',(1.0,0,0)); put('hand_fk.R',(0.3,0,0))
        put('thigh_fk.L',(-0.7,0,0)); put('shin_fk.L',(1.1,0,0)); put('foot_fk.L',(0.5,0,0))
        put('thigh_fk.R',(-0.15,0,0)); put('shin_fk.R',(0.25,0,0)); put('foot_fk.R',(0.1,0,0))
    return d
def lerp(a,b,t): return tuple(a[i]+(b[i]-a[i])*t for i in range(3))
seq=[('A','B',0.0),('A','B',0.5),('A','B',1.0),('B','C',0.5),('B','C',1.0),('C','A',0.5),('C','A',1.0)]
sc.render.engine='CYCLES'; sc.cycles.samples=8; sc.cycles.device='CPU'; sc.render.resolution_x=480; sc.render.resolution_y=480; sc.render.image_settings.file_format='PNG'
for idx,(k1,k2,t) in enumerate(seq):
    d1=pose_dict(k1); d2=pose_dict(k2)
    for b in pb:
        b.rotation_mode='XYZ'; b.rotation_euler=(0,0,0)
    for k in set(d1)|set(d2):
        pb[k].rotation_euler=lerp(d1.get(k,(0,0,0)), d2.get(k,(0,0,0)), t)
    bpy.context.view_layer.update()
    sc.render.filepath=os.path.join(outdir,f"jessy_{idx:02d}.png")
    bpy.ops.render.render(write_still=True)
    print("JESSY_FRAME", idx, k1, k2, t)
print("JESSY_SEQ_DONE")
