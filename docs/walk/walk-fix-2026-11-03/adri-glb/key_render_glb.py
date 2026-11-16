import bpy, math, json, os, mathutils
OUT="/home/hatch/workspace/walk-fix-2026-11-03/adri-glb"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="/home/hatch/workspace/hold-none-work/phone-glbs/adri_phone.glb")
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
print("ARM", arm.name, len(arm.data.bones), "IMAGES", len(bpy.data.images), "MESHES", [o.name for o in bpy.data.objects if o.type=='MESH'])
sc=bpy.context.scene; sc.render.fps=30
bpy.context.view_layer.objects.active=arm; bpy.ops.object.mode_set(mode='POSE')
pb=arm.pose.bones
data=json.load(open("/home/hatch/workspace/walk-fix-2026-11-03/adri/cmu07_cycle.json"))
ref=data['ref_euler']; ref_hip=data['ref_hip_loc']
MAP={'LowerBack':'DEF-spine','Spine':'DEF-spine.001','Spine1':'DEF-spine.003','Neck':'neck','Head':'head',
 'LeftArm':'DEF-upper_arm.L','LeftForeArm':'DEF-forearm.L','LeftHand':'DEF-hand.L',
 'RightArm':'DEF-upper_arm.R','RightForeArm':'DEF-forearm.R','RightHand':'DEF-hand.R',
 'LeftUpLeg':'DEF-thigh.L','LeftLeg':'DEF-shin.L','LeftFoot':'DEF-foot.L','LeftToeBase':'DEF-toe.L',
 'RightUpLeg':'DEF-thigh.R','RightLeg':'DEF-shin.R','RightFoot':'DEF-foot.R','RightToeBase':'DEF-toe.R'}
def wrap(a):
    while a>math.pi: a-=2*math.pi
    while a<-math.pi: a+=2*math.pi
    return a
act=bpy.data.actions.new(name="WALK_RETARGETED_CMU07_01")
if not arm.animation_data: arm.animation_data_create()
arm.animation_data.action=act
for k,fr in enumerate(data['frames']):
    out=k+1
    hl=fr['hip_loc']; sway=(hl[0]-ref_hip[0])*0.02; bob=(hl[1]-ref_hip[1])*0.02
    if 'hips' in pb:
        pb['hips'].location=(sway, bob, 0); pb['hips'].keyframe_insert(data_path="location", frame=out)
    for bn,an in MAP.items():
        if an not in pb or bn not in fr['euler'] or bn not in ref: continue
        d=[wrap(fr['euler'][bn][i]-ref[bn][i]) for i in range(3)]
        if an in ('DEF-spine','DEF-spine.001','DEF-spine.003'):
            d=[v*0.7 for v in d]; d[2]*=1.3
        b=pb[an]; b.rotation_mode='XYZ'; b.rotation_euler=d; b.keyframe_insert(data_path="rotation_euler", frame=out)
sc.frame_start=1; sc.frame_end=len(data['frames'])
def pose_at(f):
    sc.frame_set(f); bpy.context.view_layer.update(); out={}
    for an in set(MAP.values()):
        if an in pb: out[an]=tuple(pb[an].rotation_euler)
    return out
p1=pose_at(1); pN=pose_at(len(data['frames']))
diffs=[max(abs(wrap(p1[a][i]-pN[a][i])) for i in range(3)) for a in p1 if a in pN]
print("GLB_LOOP_MAX", max(diffs), "GLB_LOOP_MEAN", sum(diffs)/len(diffs))
bpy.ops.object.mode_set(mode='OBJECT')
# camera fit + lights + world
for o in bpy.data.objects:
    if o.name=='Icosphere':
        try: o.hide_render=True
        except Exception: pass
meshes=[o for o in bpy.data.objects if o.type=='MESH' and o.name!='Icosphere']
mins=[1e9]*3; maxs=[-1e9]*3
for o in meshes:
    for c in o.bound_box:
        w=o.matrix_world @ mathutils.Vector(c)
        for i in range(3): mins[i]=min(mins[i],w[i]); maxs[i]=max(maxs[i],w[i])
cx,cy,cz=[(a+b)/2 for a,b in zip(mins,maxs)]; size=max(maxs[i]-mins[i] for i in range(3))
print("BBOX", mins, maxs, "size", size)
bpy.ops.object.camera_add(location=(cx, cy-size*1.35, cz+size*0.12)); cam=bpy.context.active_object; cam.data.lens=40
# floor plane at feet (min Z of body bbox)
bpy.ops.mesh.primitive_plane_add(size=size*2, location=(cx, cy, mins[2])); fl=bpy.context.active_object
fl.name='WalkFloor'; mat=bpy.data.materials.new('FloorMat'); mat.use_nodes=True; bsdf=mat.node_tree.nodes.get('Principled BSDF'); bsdf.inputs[0].default_value=(0.55,0.55,0.56,1); fl.data.materials.append(mat)
d=mathutils.Vector((cx,cy,cz))-cam.location; cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); sc.camera=cam
sc.world=bpy.data.worlds.new("W"); sc.world.use_nodes=True; bg=sc.world.node_tree.nodes["Background"]; bg.inputs[0].default_value=(0.85,0.85,0.86,1); bg.inputs[1].default_value=1.0
bpy.ops.object.light_add(type='SUN', location=(2,-2,5)); bpy.context.active_object.data.energy=3
bpy.ops.object.light_add(type='AREA', location=(-3,-3,3)); bpy.context.active_object.data.energy=400
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=8
try: sc.cycles.use_denoising=False
except Exception: pass
sc.render.resolution_x=480; sc.render.resolution_y=480; sc.render.image_settings.file_format='PNG'
os.makedirs(os.path.join(OUT,"frames"), exist_ok=True)
for f in range(1, sc.frame_end+1):
    sc.frame_set(f); sc.render.filepath=os.path.join(OUT,"frames",f"f{f:03d}.png"); bpy.ops.render.render(write_still=True); print("FRAME_DONE", f, flush=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,"adri_glb_walk.blend"))
print("GLB_RENDER_DONE", sc.frame_end)
