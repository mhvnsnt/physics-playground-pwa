import bpy, sys, os, math, json, re, mathutils
argv=sys.argv[sys.argv.index("--")+1:]
glb, outdir = argv[0], argv[1]
os.makedirs(outdir, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
meshes=[o for o in bpy.data.objects if o.type=='MESH']
arms=[o for o in bpy.data.objects if o.type=='ARMATURE']
arm=max(arms, key=lambda o: len(o.pose.bones))
print("ARM", arm.name, len(arm.pose.bones))
bpy.context.scene.world=bpy.data.worlds.new("W"); bpy.context.scene.world.use_nodes=True
bg=bpy.context.scene.world.node_tree.nodes["Background"]; bg.inputs[0].default_value=(0.85,0.85,0.86,1); bg.inputs[1].default_value=1.0
bpy.ops.object.light_add(type='SUN',location=(2,-2,5)); bpy.context.active_object.data.energy=3
bpy.ops.object.light_add(type='AREA',location=(-3,-3,3)); bpy.context.active_object.data.energy=400
bpy.ops.object.light_add(type='AREA',location=(3,3,2)); bpy.context.active_object.data.energy=200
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
sc.render.image_settings.file_format='PNG'; sc.render.fps=10
bpy.context.view_layer.objects.active=arm; bpy.ops.object.mode_set(mode='POSE'); pb=arm.pose.bones
def find(pats):
    for p in pats:
        for n in pb:
            if re.search(p,n.name,re.I): return n.name
    return None
def findall(pats):
    return [n.name for n in pb if any(re.search(p,n.name,re.I) for p in pats)]
# Kiriko (Diffeomorphic) + Jessy (Rigify FK) maps
M={}
M['hips']=find([r'^(hip|hips|pelvis)$'])
M['spine']=find([r'abdomenLower',r'spine_fk\.001',r'spine_fk$',r'DEF-spine\.001'])
M['chest']=find([r'chestUpper',r'^chest$',r'spine_fk\.002'])
M['neck']=find([r'neckLower',r'^neck$'])
M['head']=find([r'^head$'])
ch={}
for s,pre in [('L',r'l|_L|\.L'),('R',r'r|_R|\.R')]:
    pass
def side(base, s):
    # base: list of patterns per side already specific
    return find(base)
if 'Jessy' in glb or 'jessy' in glb:
    ch={'L':{'upper':'upper_arm_fk.L','fore':'forearm_fk.L','hand':'hand_fk.L','thigh':'thigh_fk.L','shin':'shin_fk.L','foot':'foot_fk.L','toe':'toe_fk.L','collar':None},
        'R':{'upper':'upper_arm_fk.R','fore':'forearm_fk.R','hand':'hand_fk.R','thigh':'thigh_fk.R','shin':'shin_fk.R','foot':'foot_fk.R','toe':'toe_fk.R','collar':None}}
else:
    ch={'L':{'collar':find([r'^lCollar']),'upper':find([r'^lShldrBend']),'fore':find([r'^lForearmBend']),'hand':find([r'^lHand']),'thigh':find([r'^lThighBend']),'shin':find([r'^lShin']),'foot':find([r'^lFoot']),'toe':find([r'^lToe'])},
        'R':{'collar':find([r'^rCollar']),'upper':find([r'^rShldrBend']),'fore':find([r'^rForearmBend']),'hand':find([r'^rHand']),'thigh':find([r'^rThighBend']),'shin':find([r'^rShin']),'foot':find([r'^rFoot']),'toe':find([r'^rToe'])}}
fingers=findall([r'Index',r'Mid',r'Ring',r'Pinky',r'Thumb',r'f_index',r'f_middle',r'f_ring',r'f_pinky',r'f_thumb'])
jiggle=findall([r'Pectoral',r'Butt',r'breast\.'])
eyes=findall([r'^[lr]Eye$',r'eye\.L',r'eye\.R',r'^Eye\.[LR]$'])
jaw=find([r'lowerJaw',r'jaw'])
print("MAP",json.dumps({"main":M,"chains":ch,"fingers":len(fingers),"jiggle":jiggle,"eyes":eyes,"jaw":jaw}))
def pose_dict(kind):
    d={}
    def put(k,v):
        if k: d[k]=v
    if kind=='A':
        put(M['spine'],(0.05,0,0)); put(M['chest'],(0.03,0,0)); put(M['head'],(0,0,0))
        put(ch['L']['upper'],(0.25,0,0.2)); put(ch['L']['fore'],(0.35,0,0)); put(ch['L']['hand'],(0.1,0,0))
        put(ch['R']['upper'],(0.25,0,-0.2)); put(ch['R']['fore'],(0.35,0,0)); put(ch['R']['hand'],(0.1,0,0))
        put(ch['L']['thigh'],(-0.1,0,0)); put(ch['L']['shin'],(0.2,0,0)); put(ch['L']['foot'],(0.1,0,0))
        put(ch['R']['thigh'],(-0.1,0,0)); put(ch['R']['shin'],(0.2,0,0)); put(ch['R']['foot'],(0.1,0,0))
        fing=0.25; heady=0
    elif kind=='B':
        put(M['spine'],(0.15,0,0.1)); put(M['chest'],(0.1,0,0.05)); put(M['head'],(0,0.25,0))
        put(ch['L']['upper'],(-0.9,0,0.4)); put(ch['L']['fore'],(1.0,0,0)); put(ch['L']['hand'],(0.3,0,0))
        put(ch['R']['upper'],(0.4,0,-0.5)); put(ch['R']['fore'],(0.9,0,0)); put(ch['R']['hand'],(0.3,0,0))
        put(ch['L']['thigh'],(-0.15,0,0)); put(ch['L']['shin'],(0.25,0,0)); put(ch['L']['foot'],(0.1,0,0))
        put(ch['R']['thigh'],(-0.7,0,0)); put(ch['R']['shin'],(1.1,0,0)); put(ch['R']['foot'],(0.5,0,0))
        fing=0.7; heady=0.25
    else:
        put(M['spine'],(0.15,0,-0.1)); put(M['chest'],(0.1,0,-0.05)); put(M['head'],(0,-0.25,0))
        put(ch['L']['upper'],(0.4,0,0.5)); put(ch['L']['fore'],(0.9,0,0)); put(ch['L']['hand'],(0.3,0,0))
        put(ch['R']['upper'],(-0.9,0,-0.4)); put(ch['R']['fore'],(1.0,0,0)); put(ch['R']['hand'],(0.3,0,0))
        put(ch['L']['thigh'],(-0.7,0,0)); put(ch['L']['shin'],(1.1,0,0)); put(ch['L']['foot'],(0.5,0,0))
        put(ch['R']['thigh'],(-0.15,0,0)); put(ch['R']['shin'],(0.25,0,0)); put(ch['R']['foot'],(0.1,0,0))
        fing=0.7; heady=-0.25
    return d, fing
def lerp(a,b,t): return tuple(a[i]+(b[i]-a[i])*t for i in range(3))
seq=[('A','B',0.0),('A','B',0.5),('A','B',1.0),('B','C',0.5),('B','C',1.0),('C','A',0.5),('C','A',1.0)]
for idx,(k1,k2,t) in enumerate(seq):
    d1,f1=pose_dict(k1); d2,f2=pose_dict(k2)
    for b in pb:
        b.rotation_mode='XYZ'; b.rotation_euler=(0,0,0)
    keys=set(d1)|set(d2)
    for k in keys:
        v1=d1.get(k,(0,0,0)); v2=d2.get(k,(0,0,0))
        pb[k].rotation_euler=lerp(v1,v2,t)
    fing=f1+(f2-f1)*t
    for fb in fingers:
        if fb in pb: pb[fb].rotation_euler=(fing,0,0)
    bpy.context.view_layer.update()
    sc.render.filepath=os.path.join(outdir,f"pose_{idx:02d}.png")
    bpy.ops.render.render(write_still=True)
    print("FRAME_DONE", idx, k1, k2, t)
print("ALL_DONE")
