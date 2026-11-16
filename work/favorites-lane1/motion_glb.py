import bpy, sys, os, json, math
argv = sys.argv[sys.argv.index("--")+1:]
workblend, outdir = argv[0], argv[1]
os.makedirs(outdir, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=workblend)
res={"actions_before":[a.name for a in bpy.data.actions]}
# Find main armature: largest bone count
arms=[o for o in bpy.data.objects if o.type=='ARMATURE']
res["armatures"]=[(o.name,len(o.data.bones)) for o in arms]
arm=None
if arms:
    arm=max(arms, key=lambda o: len(o.data.bones))
    bpy.context.view_layer.objects.active=arm
    # authored idle: hips bob + spine sway + arm swing, 60 frames, labelled AUTHORED
    # find bone names loosely
    pb=arm.pose.bones
    def find(*keys):
        for b in pb:
            n=b.name.lower()
            if any(k in n for k in keys): return b.name
        return None
    hips=find("hip","pelvis","root")
    spine=find("spine","chest","torso")
    # create action
    act=bpy.data.actions.new(name="AUTHORED_idle_bob")
    arm.animation_data_create(); arm.animation_data.action=act
    sc=bpy.context.scene; sc.frame_start=1; sc.frame_end=60
    def key(bone, frame, loc=None, rot=None):
        b=pb[bone]
        if loc is not None: b.location=loc
        if rot is not None: b.rotation_euler=rot
        b.keyframe_insert(data_path="location", frame=frame) if loc is not None else None
        b.keyframe_insert(data_path="rotation_euler", frame=frame) if rot is not None else None
    # hips bob: use location z small, only if hips found; else use armature object location
    if hips:
        for f,v in [(1,0.0),(15,0.03),(30,0.0),(45,-0.02),(60,0.0)]:
            key(hips,f,loc=(0,0,v))
    if spine:
        for f,v in [(1,0.0),(30,0.04),(60,0.0)]:
            key(spine,f,rot=(v,0,0))
    # arm swing: shoulder bones
    for side,sign in [("l",1),("r",-1)]:
        # find arm bone containing side marker
        cand=None
        for b in pb:
            n=b.name.lower()
            if ("upper" in n or "shoulder" in n or "arm" in n) and (side in n or (".l" in n if side=="l" else ".r" in n)):
                cand=b.name; break
        if cand:
            for f,v in [(1,0.0),(15,0.12*sign),(30,0.0),(45,-0.12*sign),(60,0.0)]:
                key(cand,f,rot=(v,0,0))
    res["authored_action"]="AUTHORED_idle_bob"; res["hips"]=hips; res["spine"]=spine
    # make NLA strip so glTF exports it
    try:
        ad=arm.animation_data
        if ad and ad.action:
            track=ad.nla_tracks.new(); track.strips.new(name="AUTHORED_idle_bob", start=1, action=ad.action)
    except Exception as e: res["nla_error"]=str(e)
else:
    res["authored_action"]=None
# GLB export
glb=os.path.join(outdir,"phone.glb")
try:
    bpy.ops.export_scene.gltf(filepath=glb, export_format='GLB', export_animations=True, export_force_sampling=True, export_nla_strips=True, export_optimize_animation_size=True, export_yup=True)
    res["glb"]=glb; res["glb_bytes"]=os.path.getsize(glb)
except Exception as e:
    res["glb_error"]=str(e)
# parse GLB
if os.path.exists(glb):
    import struct
    with open(glb,'rb') as f: data=f.read()
    clen,ctype=struct.unpack('<II', data[12:20]); j=json.loads(data[20:20+clen])
    res["glb_json"]={"meshes":len(j.get('meshes',[])),"materials":len(j.get('materials',[])),"images":len(j.get('images',[])),"skins":[{"joints":len(s.get('joints',[]))} for s in j.get('skins',[])],"animations":[a.get('name') for a in j.get('animations',[])],"nodes":len(j.get('nodes',[]))}
with open(os.path.join(outdir,"motion_glb.json"),"w") as f: json.dump(res,f,indent=2)
print("MOTION_GLB_DONE", json.dumps(res))
