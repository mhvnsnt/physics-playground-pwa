import bpy, sys, os, math, json, re
argv=sys.argv[sys.argv.index("--")+1:]
glb, outdir, label = argv[0], argv[1], argv[2]
os.makedirs(outdir, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
arm=next((o for o in bpy.data.objects if o.type=='ARMATURE'),None)
meshes=[o for o in bpy.data.objects if o.type=='MESH']
# lights + world
bpy.context.scene.world=bpy.data.worlds.new("W"); bpy.context.scene.world.use_nodes=True
bg=bpy.context.scene.world.node_tree.nodes["Background"]; bg.inputs[0].default_value=(0.85,0.85,0.86,1); bg.inputs[1].default_value=1.0
bpy.ops.object.light_add(type='SUN',location=(2,-2,5)); bpy.context.active_object.data.energy=3
bpy.ops.object.light_add(type='AREA',location=(-3,-3,3)); bpy.context.active_object.data.energy=400
bpy.ops.object.light_add(type='AREA',location=(3,3,2)); bpy.context.active_object.data.energy=200
# camera fit front (-Y)
import mathutils
mins=[1e9]*3; maxs=[-1e9]*3
for o in meshes:
    for c in o.bound_box:
        w=o.matrix_world@mathutils.Vector(c)
        for i in range(3): mins[i]=min(mins[i],w[i]); maxs[i]=max(maxs[i],w[i])
cx,cy,cz=[(a+b)/2 for a,b in zip(mins,maxs)]; size=max(maxs[i]-mins[i] for i in range(3))
bpy.ops.object.camera_add(location=(cx, cy-size*1.7, cz+size*0.25)); cam=bpy.context.active_object; cam.data.lens=40
d=mathutils.Vector((cx,cy,cz))-cam.location; cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
bpy.context.scene.camera=cam
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=8; sc.cycles.device='CPU'; sc.render.resolution_x=480; sc.render.resolution_y=480
sc.render.image_settings.file_format='PNG'; sc.render.fps=30
# PASS 1: rest pose still
sc.frame_set(1); sc.render.filepath=os.path.join(outdir,f"{label}_pass1_tpose.png"); bpy.ops.render.render(write_still=True)
print("PASS1_DONE", label)
# PASS 2: authored life motion
if arm:
    bpy.context.view_layer.objects.active=arm; bpy.ops.object.mode_set(mode='POSE'); pb=arm.pose.bones
    def find(pats):
        for p in pats:
            for n in pb:
                if re.search(p,n.name,re.I): return n.name
        return None
    def findall(pats):
        out=[]
        for n in pb:
            if any(re.search(p,n.name,re.I) for p in pats): out.append(n.name)
        return out
    M={}
    M['hips']=find([r'^(hip|pelvis|hips)$',r'^hip$'])
    M['spine']=find([r'abdomenLower',r'DEF-spine\.001',r'spine\.001',r'Spine'])
    M['chest']=find([r'chestUpper',r'DEF-spine\.003',r'chest'])
    M['neck']=find([r'neckLower',r'neck'])
    M['head']=find([r'^head$',r'^head\.'])
    for side,pre in [('L',r'l|_L|\.L'),('R',r'r|_R|\.R')]:
        pass
    # generic side search by trying patterns with L/R markers
    def side_find(base_L, base_R, side):
        pats = base_L if side=='L' else base_R
        return find(pats)
    chains={}
    for s in ('L','R'):
        if s=='L': pats_c=[r'^lCollar',r'shoulder\.L',r'DEF-shoulder\.L']; pats_u=[r'^lShldrBend',r'upper_arm\.L',r'DEF-upper_arm\.L']; pats_f=[r'^lForearmBend',r'forearm\.L',r'DEF-forearm\.L']; pats_h=[r'^lHand',r'hand\.L',r'DEF-hand\.L']; pats_t=[r'^lThighBend',r'thigh\.L',r'DEF-thigh\.L']; pats_sh=[r'^lShin',r'shin\.L',r'DEF-shin\.L']; pats_ft=[r'^lFoot',r'foot\.L',r'DEF-foot\.L']; pats_to=[r'^lToe',r'toe\.L',r'DEF-toe\.L']
        else: pats_c=[r'^rCollar',r'shoulder\.R',r'DEF-shoulder\.R']; pats_u=[r'^rShldrBend',r'upper_arm\.R',r'DEF-upper_arm\.R']; pats_f=[r'^rForearmBend',r'forearm\.R',r'DEF-forearm\.R']; pats_h=[r'^rHand',r'hand\.R',r'DEF-hand\.R']; pats_t=[r'^rThighBend',r'thigh\.R',r'DEF-thigh\.R']; pats_sh=[r'^rShin',r'shin\.R',r'DEF-shin\.R']; pats_ft=[r'^rFoot',r'foot\.R',r'DEF-foot\.R']; pats_to=[r'^rToe',r'toe\.R',r'DEF-toe\.R']
        chains[s]={'collar':find(pats_c),'upper':find(pats_u),'fore':find(pats_f),'hand':find(pats_h),'thigh':find(pats_t),'shin':find(pats_sh),'foot':find(pats_ft),'toe':find(pats_to)}
    fingers=findall([r'Index',r'Mid',r'Ring',r'Pinky',r'Thumb',r'f_index',r'f_middle',r'f_ring',r'f_pinky',r'f_thumb'])
    jiggle=findall([r'Pectoral',r'Butt',r'pectoral'])
    eyes=findall([r'^[lr]Eye$',r'eye\.L',r'eye\.R'])
    jaw=find([r'lowerJaw',r'jaw'])
    print("CHAINS",json.dumps({"main":M,"chains":chains,"fingers":len(fingers),"jiggle":jiggle,"eyes":eyes,"jaw":jaw,"bones":len(pb)}))
    with open(os.path.join(outdir,f"{label}_bones.json"),"w") as f: json.dump({"bones_total":len(pb),"bone_names":[b.name for b in pb],"main":M,"chains":chains,"finger_bones":fingers,"jiggle_bones":jiggle,"eyes":eyes,"jaw":jaw},f,indent=1)
    act=bpy.data.actions.new(name="AUTHORED_LIFE"); arm.animation_data_create(); arm.animation_data.action=act
    def rot(name,frame,rx=0,ry=0,rz=0):
        if not name or name not in pb: return
        b=pb[name]; b.rotation_mode='XYZ'; bpy.context.view_layer.update()
        # set via pose: use rotation_euler directly then keyframe
        b.rotation_euler=(rx,ry,rz); b.keyframe_insert(data_path="rotation_euler",frame=frame)
    def setpose(frame, cfg):
        # cfg dict: key -> (rx,ry,rz)
        for k,v in cfg.items(): rot(k,frame,*v)
    # poses: A relaxed bent, B left arm up + right leg step, C right arm up + left leg lift, D=A
    def pose_for(kind):
        c={}
        c[M['spine']]=(0,0,0) if M['spine'] else (0,0,0)
        # use helper: build dict by bone name
        d={}
        if kind=='A':
            d={M['spine']:(0.05,0,0),M['chest']:(0.03,0,0),M['neck']:(0,0,0),M['head']:(0,0,0),
               chains['L']['collar']:(0,0,0.15),chains['L']['upper']:(0.25,0,0.2),chains['L']['fore']:(0.35,0,0),chains['L']['hand']:(0.1,0,0),
               chains['R']['collar']:(0,0,-0.15),chains['R']['upper']:(0.25,0,-0.2),chains['R']['fore']:(0.35,0,0),chains['R']['hand']:(0.1,0,0),
               chains['L']['thigh']:(-0.1,0,0),chains['L']['shin']:(0.2,0,0),chains['L']['foot']:(0.1,0,0),
               chains['R']['thigh']:(-0.1,0,0),chains['R']['shin']:(0.2,0,0),chains['R']['foot']:(0.1,0,0)}
            fing=0.25
        elif kind=='B':
            d={M['spine']:(0.15,0,0.1),M['chest']:(0.1,0,0.05),M['neck']:(0,0.1,0),M['head']:(0,0.25,0),
               chains['L']['collar']:(0,0,0.3),chains['L']['upper']:(-0.9,0,0.4),chains['L']['fore']:(1.0,0,0),chains['L']['hand']:(0.3,0,0),
               chains['R']['collar']:(0,0,-0.2),chains['R']['upper']:(0.4,0,-0.5),chains['R']['fore']:(0.9,0,0),chains['R']['hand']:(0.3,0,0),
               chains['L']['thigh']:(-0.15,0,0),chains['L']['shin']:(0.25,0,0),chains['L']['foot']:(0.1,0,0),
               chains['R']['thigh']:(-0.7,0,0),chains['R']['shin']:(1.1,0,0),chains['R']['foot']:(0.5,0,0)}
            fing=0.7
        else:
            d={M['spine']:(0.15,0,-0.1),M['chest']:(0.1,0,-0.05),M['neck']:(0,-0.1,0),M['head']:(0,-0.25,0),
               chains['L']['collar']:(0,0,0.2),chains['L']['upper']:(0.4,0,0.5),chains['L']['fore']:(0.9,0,0),chains['L']['hand']:(0.3,0,0),
               chains['R']['collar']:(0,0,-0.3),chains['R']['upper']:(-0.9,0,-0.4),chains['R']['fore']:(1.0,0,0),chains['R']['hand']:(0.3,0,0),
               chains['L']['thigh']:(-0.7,0,0),chains['L']['shin']:(1.1,0,0),chains['L']['foot']:(0.5,0,0),
               chains['R']['thigh']:(-0.15,0,0),chains['R']['shin']:(0.25,0,0),chains['R']['foot']:(0.1,0,0)}
            fing=0.7
        d={k:v for k,v in d.items() if k}
        for k,v in d.items(): rot(k,cur_frame,*v)
        for fb in fingers: rot(fb,cur_frame,fing,0,0)
        for jb in jiggle: rot(jb,cur_frame,0.05*math.sin(cur_frame*0.4),0,0)
        for eb in eyes: rot(eb,cur_frame,0,0.1 if kind=='B' else -0.1 if kind=='C' else 0,0)
        if jaw: rot(jaw,cur_frame,0.08 if kind!='A' else 0.02,0,0)
        # toes
        for s in ('L','R'):
            t=chains[s]['toe']
            if t: rot(t,cur_frame,0.3 if kind!='A' else 0.1,0,0)
    for cur_frame,kind in [(1,'A'),(31,'B'),(61,'C'),(91,'A')]:
        pose_for(kind)
    # intermediate breath/jiggle keys
    for fr in (11,21,41,51,71,81):
        if M['chest']: rot(M['chest'],fr,0.03*math.sin(fr*0.3),0,0)
        for jb in jiggle: rot(jb,fr,0.08*math.sin(fr*0.5),0,0)
    sc.frame_start=1; sc.frame_end=91
    print("ACTION_DONE", label, len(pb))
    # render video frames
    for fr in range(1,92,3):
        sc.frame_set(fr); sc.render.filepath=os.path.join(outdir,f"frame_{fr:04d}.png"); bpy.ops.render.render(write_still=True)
    print("FRAMES_DONE", label)
