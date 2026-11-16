import bpy, sys, os, json
argv=sys.argv[sys.argv.index("--")+1:]
blend, outdir = argv[0], argv[1]
os.makedirs(outdir, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=blend)
# Identify main armature: largest bone count
arms=[o for o in bpy.data.objects if o.type=='ARMATURE']
main=max(arms, key=lambda o: len(o.data.bones)) if arms else None
kept=[]; removed=[]
for o in list(bpy.data.objects):
    if o==main: kept.append(o.name); continue
    if o.type=='MESH':
        has_arm=any(m.type=='ARMATURE' for m in o.modifiers)
        # keep skinned meshes, plus meshes with vertex groups matching main rig bones (skin weights)
        if has_arm:
            kept.append(o.name); continue
        removed.append(o.name); bpy.data.objects.remove(o, do_unlink=True)
    elif o.type=='ARMATURE':
        removed.append(o.name); bpy.data.objects.remove(o, do_unlink=True)
    else:
        # keep cameras/lights? phone GLB: drop scene cameras/lights, keep only character; record removal
        removed.append(o.name); bpy.data.objects.remove(o, do_unlink=True)
res={"main_armature":main.name if main else None,"main_bones":len(main.data.bones) if main else 0,"kept_meshes":kept,"removed_count":len(removed),"removed":removed}
# authored idle on own rig only
if main:
    pb=main.pose.bones
    def find(*keys):
        for b in pb:
            n=b.name.lower()
            if any(k in n for k in keys): return b.name
        return None
    hips=find("hip","pelvis"); spine=find("spine","chest")
    act=bpy.data.actions.new(name="AUTHORED_idle_bob")
    main.animation_data_create(); main.animation_data.action=act
    bpy.context.scene.frame_start=1; bpy.context.scene.frame_end=60
    def key(bone, frame, loc=None, rot=None):
        b=pb[bone]
        if loc is not None: b.location=loc; b.keyframe_insert(data_path="location", frame=frame)
        if rot is not None: b.rotation_euler=rot; b.keyframe_insert(data_path="rotation_euler", frame=frame)
    if hips:
        for f,v in [(1,0.0),(15,0.03),(30,0.0),(45,-0.02),(60,0.0)]: key(hips,f,loc=(0,0,v))
    if spine:
        for f,v in [(1,0.0),(30,0.04),(60,0.0)]: key(spine,f,rot=(v,0,0))
    res["hips"]=hips; res["spine"]=spine; res["authored_action"]="AUTHORED_idle_bob"
    try:
        ad=main.animation_data; tr=ad.nla_tracks.new(); tr.strips.new(name="AUTHORED_idle_bob", start=1, action=ad.action)
    except Exception as e: res["nla_error"]=str(e)
glb=os.path.join(outdir,"phone.glb")
bpy.ops.export_scene.gltf(filepath=glb, export_format='GLB', export_animations=True, export_force_sampling=True, export_nla_strips=True, export_optimize_animation_size=True, export_yup=True)
res["glb_bytes"]=os.path.getsize(glb)
import struct
with open(glb,'rb') as f: data=f.read()
clen,ctype=struct.unpack('<II', data[12:20]); j=json.loads(data[20:20+clen])
res["glb_json"]={"meshes":len(j.get('meshes',[])),"materials":len(j.get('materials',[])),"images":len(j.get('images',[])),"skins":[{"joints":len(s.get('joints',[]))} for s in j.get('skins',[])],"animations":[a.get('name') for a in j.get('animations',[])],"nodes":len(j.get('nodes',[]))}
with open(os.path.join(outdir,"phone_character.json"),"w") as f: json.dump(res,f,indent=2)
print("PHONE_DONE", json.dumps(res))
