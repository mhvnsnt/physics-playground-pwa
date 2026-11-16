import bpy, sys, json, math
argv=sys.argv[sys.argv.index("--")+1:]; src,out,label=argv[0],argv[1],argv[2]
def hull(points):
    pts=sorted(set(points))
    if len(pts)<3: return pts
    def cross(o,a,b): return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    lower=[]
    for p in pts:
        while len(lower)>=2 and cross(lower[-2],lower[-1],p)<=0: lower.pop()
        lower.append(p)
    upper=[]
    for p in reversed(pts):
        while len(upper)>=2 and cross(upper[-2],upper[-1],p)<=0: upper.pop()
        upper.append(p)
    return lower[:-1]+upper[:-1]
def perim_area(h):
    if len(h)<3: return 0.0,0.0
    p=a=0.0
    for i in range(len(h)):
        x1,y1=h[i]; x2,y2=h[(i+1)%len(h)]; p+=math.hypot(x2-x1,y2-y1); a+=x1*y2-x2*y1
    return p,abs(a)/2.0
def clusters(pts,gap):
    if not pts: return []
    s=sorted(pts,key=lambda p:p[0]); groups=[[s[0]]]
    for p in s[1:]:
        if p[0]-groups[-1][-1][0]>gap: groups.append([p])
        else: groups[-1].append(p)
    return [g for g in groups if len(g)>=4]
ARM=["upper_arm","forearm","lower_arm","hand","finger","thumb","wrist"]
def is_arm(g):
    g=g.lower(); return any(s in g for s in ARM) or ("arm" in g and "shoulder" not in g and "forearm" not in g)
def is_leg(g):
    g=g.lower(); return any(s in g for s in ["thigh","shin","calf","foot","toe","ankle"])
if src.endswith(".blend"): bpy.ops.wm.open_mainfile(filepath=src)
else:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
us=bpy.context.scene.unit_settings; deps=bpy.context.evaluated_depsgraph_get()
skip_name=["hair","eyelash","eyebrow","lash","brow","eye","teeth","tooth","tongue","claw","nail","wgt","gzm","widget","control","camera","light","shoe","boot","glove","sock","tennis","sneaker","heel","sandal","panty","bra","shirt","pants","shorts","dress","skirt","jacket","coat","vest","sweater","hoodie","bikini","corset","stocking","top","mask"]
candidates=[]
for o in bpy.data.objects:
    if o.type!='MESH': continue
    n=o.name.lower()
    if "icosphere" in n or "helper" in n or "sphere" in n and "body" not in n: continue
    has_arm=any(m.type=='ARMATURE' for m in o.modifiers)
    try: ev=o.evaluated_get(deps); me=ev.to_mesh()
    except: continue
    candidates.append((o,ev,me,has_arm))
skinned=[c for c in candidates if c[3]]; chosen=skinned if skinned else candidates[:1]
mesh_objs=[]; all_mesh=[]
for o,ev,me,has_arm in candidates: all_mesh.append((o.name,len(me.vertices),has_arm))
for o,ev,me,has_arm in chosen:
    n=o.name.lower()
    if any(s in n for s in skip_name): continue
    mw=ev.matrix_world; verts=[]
    for i,v in enumerate(me.vertices):
        gname=""
        try:
            gs=me.vertices[i].groups
            if gs: gname=o.vertex_groups[max(gs,key=lambda g:g.weight)].name if o.vertex_groups else ""
        except: pass
        w=mw@v.co; verts.append((w.x,w.y,w.z,gname))
    if verts: mesh_objs.append((o.name,verts))
    ev.to_mesh_clear()
if not mesh_objs:
    with open(out,"w") as f: json.dump({"label":label,"error":"no body mesh","all_mesh":all_mesh,"source":src},f,indent=2); print("NO_BODY"); sys.exit(0)
allpts=[(x,y,z) for _,vs in mesh_objs for x,y,z,g in vs]; allg=[p for _,vs in mesh_objs for p in vs]
zs=[p[2] for p in allpts]; zmin,zmax=min(zs),max(zs); raw_h=zmax-zmin
if raw_h>3.5 and raw_h<300: scale_m=0.01; note="Raw height %.2f units in cm range, treated as cm."%raw_h
else: scale_m=1.0; note="Units treated as metres."
H=raw_h*scale_m
# bone landmarks (pose bones, world)
bones={}
for o in bpy.data.objects:
    if o.type=='ARMATURE':
        for pb in o.pose.bones:
            try: bones[pb.name]=pb.matrix.translation.copy()
            except: pass
def find_bone(*subs, exclude=[]):
    best=None
    for n,v in bones.items():
        ln=n.lower()
        if any(s in ln for s in subs) and not any(e in ln for e in exclude):
            # prefer DEF / main, not MCH/ORG/WGT
            score=0
            if ln.startswith("def-"): score+=2
            if "mch" in ln or "org" in ln: score-=2
            if best is None or score>best[0]: best=(score,v)
    return best[1] if best else None
def avg_bone(*subs):
    vals=[]
    for side in [".l",".r","_l","_r",".L",".R"]:
        pass
    # collect all matching, average by side? simple: average all matching bone positions (left+right average to centre for symmetric bones is ok for Z)
    vs=[]
    for n,v in bones.items():
        if any(s in n.lower() for s in subs): vs.append(v)
    if not vs: return None
    return (sum(v.x for v in vs)/len(vs), sum(v.y for v in vs)/len(vs), sum(v.z for v in vs)/len(vs))
chest=find_bone("chest","spine.004","spine.003")
pelvis=find_bone("pelvis","hips","hip")
neck=find_bone("neck")
head=find_bone("head")
shoulder_l=find_bone("shoulder.l","shoulder_l"); shoulder_r=find_bone("shoulder.r","shoulder_r")
ankle=find_bone("ankle","foot")
def bone_z(b): return float(b.z) if b is not None else None
landmarks={}
# Use bone Z if available, else fractions of body height (from feet zmin)
def frac_z(f): return zmin+f*raw_h
landmarks["bust_z"]=bone_z(chest) if chest else frac_z(0.76)
landmarks["waist_z"]= (bone_z(find_bone("spine.002","spine.001")) if find_bone("spine.002","spine.001") else frac_z(0.61))
landmarks["hip_z"]=bone_z(pelvis) if pelvis else frac_z(0.53)
landmarks["neck_z"]=bone_z(neck) if neck else frac_z(0.87)
landmarks["shoulder_z"]= (shoulder_l.z if shoulder_l else frac_z(0.82))
landmarks["ankle_z"]=bone_z(ankle) if ankle else frac_z(0.04)
def slice_pts(zc, half, torso_only=False, leg_only=False):
    lo,hi=zc-half, zc+half; out=[]
    for (x,y,z,g) in allg:
        if not (lo<=z<=hi): continue
        if torso_only and (is_arm(g) or is_leg(g)): continue
        if leg_only and not is_leg(g): continue
        out.append((x,y))
    return out
def central_circ(zc):
    pts=slice_pts(zc,0.025,torso_only=True)
    if len(pts)<8: return None
    cx=sum(p[0] for p in pts)/len(pts)
    cls=clusters(pts,0.08)
    if not cls: return None
    # central cluster: centroid closest to cx, with largest area
    best=None
    for cl in cls:
        h=hull(cl); p,a=perim_area(h); ccx=sum(q[0] for q in cl)/len(cl)
        score=a - abs(ccx-cx)*0.1
        if best is None or score>best[0]: best=(score,p,a,len(cl))
    return {"perimeter_m":best[1]*scale_m,"area_m2":best[2]*scale_m*scale_m,"points":best[3],"slice_z_m":zc*scale_m}
bust=central_circ(landmarks["bust_z"]); waist=central_circ(landmarks["waist_z"]); hip=central_circ(landmarks["hip_z"]); neckc=central_circ(landmarks["neck_z"])
# thigh at mid-thigh bone or 0.40 height
thigh=None
tz=frac_z(0.40)
pts=slice_pts(tz,0.02,leg_only=True)
if len(pts)>=8:
    cx=sum(p[0] for p in pts)/len(pts); per=[]
    for side in [[p for p in pts if p[0]<cx],[p for p in pts if p[0]>=cx]]:
        if len(side)>=4:
            h=hull(side); p,a=perim_area(h); per.append(p*scale_m)
    if per: thigh={"perimeter_m":sum(per)/len(per),"legs":per}
# shoulder width from bones if available else central width
if shoulder_l and shoulder_r:
    shoulder_w=math.dist((shoulder_l.x,shoulder_l.y,shoulder_l.z),(shoulder_r.x,shoulder_r.y,shoulder_r.z))*scale_m; shoulder_method="distance between left and right shoulder bone heads"
else:
    pts=slice_pts(landmarks["shoulder_z"],0.02,torso_only=True); shoulder_w=(max(p[0] for p in pts)-min(p[0] for p in pts))*scale_m if pts else None; shoulder_method="torso width at shoulder slice"
# arm / leg lengths from armature data bones (average left/right if both)
def bone_len_avg(*subs):
    vals=[]
    for o in bpy.data.objects:
        if o.type=='ARMATURE':
            for b in o.data.bones:
                if any(s in b.name.lower() for s in subs): vals.append(b.length*scale_m)
    return sum(vals)/len(vals) if vals else None
arm_len=None
ua=bone_len_avg("upper_arm","upperarm"); fa=bone_len_avg("forearm","lower_arm")
if ua and fa: arm_len=ua+fa
leg_len=None
th=bone_len_avg("thigh"); sh=bone_len_avg("shin")
if th and sh: leg_len=th+sh
inseam=None
if pelvis and ankle: inseam=(pelvis.z-ankle.z)*scale_m
# volume: integrate central cluster above hip, leg clusters below hip, step 2% height
vol=0.0; step=0.02*raw_h; hip_z=landmarks["hip_z"]
for i in range(50):
    zc=zmin+(0.01+i*0.02)*raw_h
    if zc>hip_z:
        c=central_circ(zc)
        if c: vol+=c["area_m2"]*step*scale_m
    else:
        pts=slice_pts(zc,0.01,leg_only=False)
        # use all clusters but torso_only to exclude arms (arms are above hip anyway)
        pts2=slice_pts(zc,0.01,torso_only=True)
        if len(pts2)<8: continue
        sw=max(p[0] for p in pts2)-min(p[0] for p in pts2); a=0.0
        for cl in clusters(pts2,0.08):
            h=hull(cl); _,aa=perim_area(h); a+=aa
        vol+=a*scale_m*scale_m*step*scale_m
result={"label":label,"source":src,"scale_note":note,"mesh_objects_used":[n for n,_ in mesh_objs],"all_mesh":all_mesh,
 "height_m":H,"raw_height_units":raw_h,"landmarks_z_raw":landmarks,
 "bust":bust,"waist":waist,"hip":hip,"neck":neckc,"thigh_mid":thigh,
 "shoulder_width_m":shoulder_w,"shoulder_method":shoulder_method,
 "arm_length_m":arm_len,"leg_length_m":leg_len,"inseam_m":inseam,
 "volume_slice_m3":vol,"weight_kg_slice":vol*985.0 if vol else None,
 "armature_bone_counts":{o.name:len(o.data.bones) for o in bpy.data.objects if o.type=='ARMATURE'}}
with open(out,"w") as f: json.dump(result,f,indent=2)
print("MEASURE_DONE", json.dumps(result)[:3000])
