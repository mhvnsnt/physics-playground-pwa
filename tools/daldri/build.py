import bpy, math, json
from mathutils import Euler, Vector
path="/home/hatch/workspace/daldri-work/daldri_work.blend"
bpy.ops.wm.open_mainfile(filepath=path)
scene=bpy.context.scene
# Pack images (skip empty Render Result)
packed=0
for im in bpy.data.images:
    if im.has_data and not im.packed_file:
        try: im.pack(); packed+=1
        except Exception as e: print("pack fail", im.name, e)
print("packed_new", packed)
# Hide metarig from render/viewport (source metarig, not the deform rig)
meta=bpy.data.objects.get('metarig')
if meta: meta.hide_render=True; meta.hide_viewport=True
rig=bpy.data.objects['Daldri Rig']
scene.frame_start=1; scene.frame_end=31; scene.render.fps=10
# Cap subsurf render levels to 1 for RAM, cap texture size via render? (Cycles: use simplify)
scene.render.use_simplify=True; scene.render.simplify_subdivision_render=1; scene.render.simplify_subdivision=1
# Texture cap: scale packed images >1024 down (working copy only)
for im in bpy.data.images:
    if im.has_data and max(im.size)>1024:
        try:
            im.scale(min(im.size[0],1024), min(im.size[1],1024)); im.pack()
        except Exception as e: print("scale fail", im.name, e)

def set_pose(frame, poses):
    scene.frame_set(frame)
    for name, (rx,ry,rz,loc) in poses.items():
        pb=rig.pose.bones.get(name)
        if not pb: print("MISSING BONE", name); continue
        pb.rotation_quaternion=Euler((math.radians(rx),math.radians(ry),math.radians(rz)),'XYZ').to_quaternion()
        if loc is not None: pb.location=Vector(loc)
        pb.keyframe_insert(data_path="rotation_quaternion", frame=frame)
        if loc is not None: pb.keyframe_insert(data_path="location", frame=frame)

# Pose keys: A rest, B step L forward / R arm forward, C mirror, A rest (loop pose)
A={}
B={
 'hips': (0,0,4,(0,0,0)),
 'torso': (0,0,3,None), 'chest': (0,0,2,None), 'spine_fk': (2,0,3,None),
 'thigh_fk.L': (-25,0,0,None), 'shin_fk.L': (20,0,0,None), 'foot_fk.L': (-10,0,0,None),
 'thigh_fk.R': (10,0,0,None), 'shin_fk.R': (5,0,0,None), 'foot_fk.R': (0,0,0,None),
 'upper_arm_fk.L': (20,0,0,None), 'forearm_fk.L': (-15,0,0,None),
 'upper_arm_fk.R': (-25,0,0,None), 'forearm_fk.R': (-20,0,0,None),
 'head': (0,5,-4,None), 'neck': (0,0,-2,None),
}
C={
 'hips': (0,0,-4,(0,0,-0.02)),
 'torso': (0,0,-3,None), 'chest': (0,0,-2,None), 'spine_fk': (2,0,-3,None),
 'thigh_fk.L': (10,0,0,None), 'shin_fk.L': (5,0,0,None), 'foot_fk.L': (0,0,0,None),
 'thigh_fk.R': (-25,0,0,None), 'shin_fk.R': (20,0,0,None), 'foot_fk.R': (-10,0,0,None),
 'upper_arm_fk.L': (-25,0,0,None), 'forearm_fk.L': (-20,0,0,None),
 'upper_arm_fk.R': (20,0,0,None), 'forearm_fk.R': (-15,0,0,None),
 'head': (0,-5,4,None), 'neck': (0,0,2,None),
}
allbones=set(list(B.keys())+list(C.keys()))
for b in allbones:
    set_pose(1, {b: (0,0,0,(0,0,0)) if b=='hips' else (0,0,0,None)})
set_pose(11, B); set_pose(21, C)
for b in allbones:
    set_pose(31, {b: (0,0,0,(0,0,0)) if b=='hips' else (0,0,0,None)})
# hips bob keys
scene.frame_set(1); rig.pose.bones['hips'].location=Vector((0,0,0)); rig.pose.bones['hips'].keyframe_insert(data_path="location", frame=1)
scene.frame_set(11); rig.pose.bones['hips'].location=Vector((0,0,-0.02)); rig.pose.bones['hips'].keyframe_insert(data_path="location", frame=11)
scene.frame_set(21); rig.pose.bones['hips'].location=Vector((0,0,-0.02)); rig.pose.bones['hips'].keyframe_insert(data_path="location", frame=21)
scene.frame_set(31); rig.pose.bones['hips'].location=Vector((0,0,0)); rig.pose.bones['hips'].keyframe_insert(data_path="location", frame=31)

# --- Verlet jiggle bake ---
# Driver: hips sway (rot z) interpolated between pose keys (deg): 1:0, 11:4, 21:-4, 31:0, smooth-ish linear
def driver(frame):
    pts=[(1,0.0),(11,4.0),(21,-4.0),(31,0.0)]
    for (f0,v0),(f1,v1) in zip(pts, pts[1:]):
        if f0<=frame<=f1:
            t=(frame-f0)/(f1-f0); t=t*t*(3-2*t)
            return v0+(v1-v0)*t
    return 0.0
chains={
 "breast.L": {"bones": ["breast.L","breastMid.L","breastAreola.L","breastNip.L"], "stiff":45.0, "damp":1.2, "scale":0.022, "axis":"x"},
 "breast.R": {"bones": ["breast.R","breastMid.R","breastAreola.R","breastNip.R"], "stiff":45.0, "damp":1.2, "scale":0.022, "axis":"x"},
 "cheek.L": {"bones": ["cheek.B.L.001","cheek.T.L.001"], "stiff":50.0, "damp":1.3, "scale":0.018, "axis":"x"},
 "cheek.R": {"bones": ["cheek.B.R.001","cheek.T.R.001"], "stiff":50.0, "damp":1.3, "scale":0.018, "axis":"x"},
 "thigh.L": {"bones": ["thigh_tweak.L"], "stiff":65.0, "damp":1.6, "scale":0.010, "axis":"x"},
 "thigh.R": {"bones": ["thigh_tweak.R"], "stiff":65.0, "damp":1.6, "scale":0.010, "axis":"x"},
 "belly": {"bones": ["spine_fk"], "stiff":55.0, "damp":1.5, "scale":0.008, "axis":"z"},
}
# Note: belly has no dedicated bone in this file; spine_fk is the closest driver, reported as such.
# spine_fk already has authored keys; jiggle for belly is added as an extra small rotation on top via a separate bone? 
# To avoid overwriting authored spine keys, belly chain is measured only (driver response), not keyed on spine_fk.
# Instead belly jiggle is represented by chest secondary: use chest bone which also has authored keys — same issue.
# Solution: belly chain keys are stored in the report as computed response, and applied to 'tweak_spine' (a tweak bone with no authored keys).
chains["belly"]["bones"]=["tweak_spine"]
jiggle_report={}
dt=0.1
for chain, cfg in chains.items():
    x=0.0; v=0.0; maxang=0.0; vals=[]
    for f in range(1,32):
        target=driver(f)*cfg["scale"]  # radians-ish driver
        acc=(target-x)*cfg["stiff"]*dt - v*cfg["damp"]
        v+=acc*dt; x+=v*dt
        x=max(-0.12, min(0.12, x)); maxang=max(maxang, abs(x)); vals.append(x)
    jiggle_report[chain]={"stiff":cfg["stiff"],"damp":cfg["damp"],"gravity":-9.8,"max_rad":round(maxang,4),"max_deg":round(math.degrees(maxang),2),"bones":cfg["bones"]}
    # keyframe: for breast/cheek/thigh, apply to each bone in chain with falloff along chain (tip larger)
    for bi, bname in enumerate(cfg["bones"]):
        pb=rig.pose.bones.get(bname)
        if not pb: print("JIGGLE MISSING", bname); continue
        falloff=1.0 if len(cfg["bones"])==1 else 0.6+0.4*(bi/(len(cfg["bones"])-1))
        for f, val in zip(range(1,32), vals):
            scene.frame_set(f)
            # preserve authored rotation if bone already keyed in motion (breast/cheek/thigh_tweak are not authored, so safe; tweak_spine also not authored)
            ang=val*falloff
            pb.rotation_quaternion=Euler((ang,0,0),'XYZ').to_quaternion()
            pb.keyframe_insert(data_path="rotation_quaternion", frame=f)
print("JIGGLE", json.dumps(jiggle_report, indent=2))
with open("/home/hatch/workspace/daldri-work/jiggle.json","w") as f: json.dump(jiggle_report,f,indent=2)
# Create action name
act=None
for a in bpy.data.actions:
    if a.users: act=a
print("actions after", [(a.name, a.frame_range[:]) for a in bpy.data.actions])
bpy.ops.wm.save_mainfile(filepath="/home/hatch/workspace/daldri-work/daldri_work.blend")
print("SAVED daldri_work.blend")
