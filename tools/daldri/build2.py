import bpy, math, json
from mathutils import Euler, Vector
SRC="/home/hatch/workspace/browser_downloads/sess-730209713/browser-download-20261103T170424.632030939Z-5-Daldri_Final_2.02_H9dlq2G.blend"
OUT="/home/hatch/workspace/daldri-work/daldri_work.blend"
bpy.ops.wm.open_mainfile(filepath=SRC)
scene=bpy.context.scene
packed=0
for im in bpy.data.images:
    if im.has_data and not im.packed_file:
        try: im.pack(); packed+=1
        except Exception as e: print("pack fail", im.name, e)
print("packed_new", packed, "images_total", len(bpy.data.images))
meta=bpy.data.objects.get('metarig')
if meta: meta.hide_render=True; meta.hide_viewport=True
rig=bpy.data.objects['Daldri Rig']
scene.frame_start=1; scene.frame_end=31; scene.render.fps=10
scene.render.use_simplify=True; scene.render.simplify_subdivision_render=1; scene.render.simplify_subdivision=1

def set_rot(pb, deg):
    e=Euler((math.radians(deg[0]),math.radians(deg[1]),math.radians(deg[2])),'XYZ')
    if pb.rotation_mode=='QUATERNION':
        pb.rotation_quaternion=e.to_quaternion()
    else:
        pb.rotation_euler=e
def key_rot(pb, frame):
    if pb.rotation_mode=='QUATERNION':
        pb.keyframe_insert(data_path="rotation_quaternion", frame=frame)
    else:
        pb.keyframe_insert(data_path="rotation_euler", frame=frame)
def set_pose(frame, poses):
    scene.frame_set(frame)
    for name,(rx,ry,rz,loc) in poses.items():
        pb=rig.pose.bones.get(name)
        if not pb: print("MISSING BONE", name); continue
        set_rot(pb,(rx,ry,rz))
        if loc is not None: pb.location=Vector(loc)
        key_rot(pb, frame)
        if loc is not None: pb.keyframe_insert(data_path="location", frame=frame)

B={'hips':(0,0,4,(0,0,0)),'torso':(0,0,3,None),'chest':(0,0,2,None),'spine_fk':(2,0,3,None),
 'thigh_fk.L':(-25,0,0,None),'shin_fk.L':(20,0,0,None),'foot_fk.L':(-10,0,0,None),
 'thigh_fk.R':(10,0,0,None),'shin_fk.R':(5,0,0,None),'foot_fk.R':(0,0,0,None),
 'upper_arm_fk.L':(20,0,0,None),'forearm_fk.L':(-15,0,0,None),
 'upper_arm_fk.R':(-25,0,0,None),'forearm_fk.R':(-20,0,0,None),
 'head':(0,5,-4,None),'neck':(0,0,-2,None)}
C={'hips':(0,0,-4,(0,0,-0.02)),'torso':(0,0,-3,None),'chest':(0,0,-2,None),'spine_fk':(2,0,-3,None),
 'thigh_fk.L':(10,0,0,None),'shin_fk.L':(5,0,0,None),'foot_fk.L':(0,0,0,None),
 'thigh_fk.R':(-25,0,0,None),'shin_fk.R':(20,0,0,None),'foot_fk.R':(-10,0,0,None),
 'upper_arm_fk.L':(-25,0,0,None),'forearm_fk.L':(-20,0,0,None),
 'upper_arm_fk.R':(20,0,0,None),'forearm_fk.R':(-15,0,0,None),
 'head':(0,-5,4,None),'neck':(0,0,2,None)}
allbones=set(list(B.keys())+list(C.keys()))
for b in allbones: set_pose(1,{b:(0,0,0,(0,0,0)) if b=='hips' else (0,0,0,None)})
set_pose(11,B); set_pose(21,C)
for b in allbones: set_pose(31,{b:(0,0,0,(0,0,0)) if b=='hips' else (0,0,0,None)})
# hips bob already in B/C via location keys; ensure 1/31 zero
print("AUTHORED done, missing check above")

def driver(frame):
    pts=[(1,0.0),(11,4.0),(21,-4.0),(31,0.0)]
    for (f0,v0),(f1,v1) in zip(pts, pts[1:]):
        if f0<=frame<=f1:
            t=(frame-f0)/(f1-f0); t=t*t*(3-2*t); return v0+(v1-v0)*t
    return 0.0
chains={
 "breast.L":{"bones":["breast.L","breastMid.L","breastAreola.L","breastNip.L"],"stiff":45.0,"damp":1.2,"scale":0.022},
 "breast.R":{"bones":["breast.R","breastMid.R","breastAreola.R","breastNip.R"],"stiff":45.0,"damp":1.2,"scale":0.022},
 "cheek.L":{"bones":["cheek.B.L.001","cheek.T.L.001"],"stiff":50.0,"damp":1.3,"scale":0.018},
 "cheek.R":{"bones":["cheek.B.R.001","cheek.T.R.001"],"stiff":50.0,"damp":1.3,"scale":0.018},
 "thigh.L":{"bones":["thigh_tweak.L"],"stiff":65.0,"damp":1.6,"scale":0.010},
 "thigh.R":{"bones":["thigh_tweak.R"],"stiff":65.0,"damp":1.6,"scale":0.010},
 "belly":{"bones":["tweak_spine"],"stiff":55.0,"damp":1.5,"scale":0.008},
}
jiggle={}
dt=0.1
for chain,cfg in chains.items():
    x=0.0; v=0.0; maxang=0.0; vals=[]
    for f in range(1,32):
        target=driver(f)*cfg["scale"]
        acc=(target-x)*cfg["stiff"]*dt - v*cfg["damp"]
        v+=acc*dt; x+=v*dt
        x=max(-0.12,min(0.12,x)); maxang=max(maxang,abs(x)); vals.append(x)
    jiggle[chain]={"stiff":cfg["stiff"],"damp":cfg["damp"],"gravity":-9.8,"max_rad":round(maxang,4),"max_deg":round(math.degrees(maxang),2),"bones":cfg["bones"],"note":"Verlet spring-damper bake, driver=hips sway deg; belly uses tweak_spine (no dedicated belly bone in file)"}
    for bi,bname in enumerate(cfg["bones"]):
        pb=rig.pose.bones.get(bname)
        if not pb: print("JIGGLE MISSING", bname); continue
        falloff=1.0 if len(cfg["bones"])==1 else 0.6+0.4*(bi/(len(cfg["bones"])-1))
        for f,val in zip(range(1,32), vals):
            scene.frame_set(f); set_rot(pb,(math.degrees(val*falloff),0,0)); key_rot(pb,f)
print("JIGGLE", json.dumps(jiggle,indent=2))
with open("/home/hatch/workspace/daldri-work/jiggle.json","w") as f: json.dump(jiggle,f,indent=2)
print("ACTIONS", [(a.name, list(a.frame_range)) for a in bpy.data.actions])
bpy.ops.wm.save_mainfile(filepath=OUT)
print("SAVED", OUT)
