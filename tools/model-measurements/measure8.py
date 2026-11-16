import bpy, sys, json, math
argv=sys.argv[sys.argv.index("--")+1:]; src,out,label=argv[0],argv[1],argv[2]
def hull(points):
    pts=sorted(set((round(x,6),round(y,6)) for x,y in points))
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
ARM=["upper_arm","forearm","lower_arm","hand","finger","thumb","wrist"]
LEG=["thigh","shin","calf","foot","toe","ankle"]
def is_arm(g):
    g=g.lower(); return any(s in g for s in ARM) or ("arm" in g and "shoulder" not in g)
def is_leg(g):
    g=g.lower(); return any(s in g for s in LEG)
if src.endswith(".blend"): bpy.ops.wm.open_mainfile(filepath=src)
else:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
us=bpy.context.scene.unit_settings
skip_name=["hair","eyelash","eyebrow","lash","brow","eye","teeth","tooth","tongue","claw","nail","wgt","gzm","widget","control","camera","light","shoe","boot","glove","sock","tennis","sneaker","heel","sandal","panty","bra","shirt","pants","shorts","dress","skirt","jacket","coat","vest","sweater","hoodie","bikini","corset","stocking","top","mask"]
body_tris=[]; all_mesh=[]; body_objs=[]
for o in bpy.data.objects:
    if o.type!='MESH': continue
    has_arm=any(m.type=='ARMATURE' for m in o.modifiers); all_mesh.append((o.name,len(o.data.vertices),has_arm))
    if not has_arm: continue
    n=o.name.lower()
    if any(s in n for s in skip_name): continue
    me=o.data; mw=o.matrix_world
    # vertex world + dominant group
    vw=[]; vg=[]
    for v in me.vertices:
        w=mw@v.co; vw.append((w.x,w.y,w.z))
        g=""
        if v.groups: g=o.vertex_groups[max(v.groups,key=lambda x:x.weight).group].name
        vg.append(g)
    body_objs.append(o.name)
    for poly in me.polygons:
        idx=poly.vertices
        for i in range(1,len(idx)-1):
            tri=[idx[0],idx[i],idx[i+1]]
            body_tris.append((vw[tri[0]],vw[tri[1]],vw[tri[2]],vg[tri[0]],vg[tri[1]],vg[tri[2]]))
if not body_tris:
    with open(out,"w") as f: json.dump({"label":label,"error":"no body tris","all_mesh":all_mesh,"source":src},f,indent=2); print("NO_BODY"); sys.exit(0)
zs=[p[2] for t in body_tris for p in t[:3]]; zmin,zmax=min(zs),max(zs); raw_h=zmax-zmin
if raw_h>3.5 and raw_h<300: scale_m=0.01; note="Raw height %.2f units in cm range, treated as cm."%raw_h
else: scale_m=1.0; note="Units treated as metres."
H=raw_h*scale_m
# bone landmarks
bones={}
for o in bpy.data.objects:
    if o.type=='ARMATURE':
        for pb in o.pose.bones:
            try: bones[pb.name]=pb.matrix.translation.copy()
            except: pass
def find_bone(*subs):
    for n,v in bones.items():
        if any(s in n.lower() for s in subs): return v
    return None
def frac_z(f): return zmin+f*raw_h
chest=find_bone("chest","spine.004","spine.003"); pelvis=find_bone("pelvis","hips"); neck=find_bone("neck"); ankle=find_bone("ankle","foot")
land={"bust_z":float(chest.z) if chest else frac_z(0.76),"waist_z":frac_z(0.61),"hip_z":float(pelvis.z) if pelvis else frac_z(0.53),"neck_z":float(neck.z) if neck else frac_z(0.87),"ankle_z":float(ankle.z) if ankle else frac_z(0.04)}
sh_bone=find_bone("shoulder")
land["shoulder_z"]=float(sh_bone.z) if sh_bone else frac_z(0.82)
# waist: try spine.002 bone
sp2=find_bone("spine.002","spine.001")
if sp2: land["waist_z"]=float(sp2.z)
def slice_intersect(zc, torso_only=True):
    pts=[]
    for (a,b,c,ga,gb,gc) in body_tris:
        if torso_only and (is_arm(ga) or is_arm(gb) or is_arm(gc) or is_leg(ga) or is_leg(gb) or is_leg(gc)): continue
        vs=[a,b,c]; zs2=[v[2] for v in vs]
        if not (min(zs2)<zc<max(zs2)): continue
        inter=[]
        for i in range(3):
            p=vs[i]; q=vs[(i+1)%3]
            if (p[2]-zc)*(q[2]-zc)<0:
                t=(zc-p[2])/(q[2]-p[2]); inter.append((p[0]+t*(q[0]-p[0]), p[1]+t*(q[1]-p[1])))
        if len(inter)==2: pts.extend(inter)
    return pts
def circ(zc):
    pts=slice_intersect(zc,True)
    if len(pts)<8: return None
    # central cluster by X: split into clusters with gap 0.08, pick largest area cluster near centre
    spts=sorted(pts,key=lambda p:p[0]); groups=[[spts[0]]]
    for p in spts[1:]:
        if p[0]-groups[-1][-1][0]>0.08: groups.append([p])
        else: groups[-1].append(p)
    groups=[g for g in groups if len(g)>=8]
    if not groups: return None
    cx=sum(p[0] for p in pts)/len(pts); best=None
    for g in groups:
        h=hull(g); p,a=perim_area(h); ccx=sum(q[0] for q in g)/len(g); score=a-abs(ccx-cx)*0.05
        if best is None or score>best[0]: best=(score,p,a,len(g),max(q[0] for q in g)-min(q[0] for q in g))
    return {"perimeter_m":best[1]*scale_m,"area_m2":best[2]*scale_m*scale_m,"points":best[3],"width_m":best[4]*scale_m,"slice_z_m":zc*scale_m}
def search_circ(zlo,zhi,mode):
    best=None
    z=zlo
    while z<=zhi+1e-6:
        c=circ(z)
        if c:
            if best is None or (mode=="max" and c["perimeter_m"]>best["perimeter_m"]) or (mode=="min" and c["perimeter_m"]<best["perimeter_m"]): best=c
        z+=0.02*raw_h
    return best
bust=circ(land["bust_z"])
waist=search_circ(land["hip_z"]+0.05, land["bust_z"]-0.05, "min")
def search_hip():
    best=None; z=land["hip_z"]-0.10
    while z<=land["hip_z"]+0.10+1e-6:
        c=circ(z)
        if c and c["width_m"]<0.70:
            if best is None or c["perimeter_m"]>best["perimeter_m"]: best=c
        z+=0.02*raw_h
    return best
hip=search_hip()
neckc=circ(land["neck_z"]+0.06)
# thigh: leg tris only, per leg
def thigh_circ():
    zc=land["hip_z"]-0.10*raw_h; pts=[]
    for (a,b,c,ga,gb,gc) in body_tris:
        if not (is_leg(ga) or is_leg(gb) or is_leg(gc)): continue
        vs=[a,b,c]; zs2=[v[2] for v in vs]
        if not (min(zs2)<zc<max(zs2)): continue
        inter=[]
        for i in range(3):
            p=vs[i]; q=vs[(i+1)%3]
            if (p[2]-zc)*(q[2]-zc)<0:
                t=(zc-p[2])/(q[2]-p[2]); inter.append((p[0]+t*(q[0]-p[0]), p[1]+t*(q[1]-p[1])))
        if len(inter)==2: pts.extend(inter)
    if len(pts)<8: return None
    cx=sum(p[0] for p in pts)/len(pts); per=[]
    for side in [[p for p in pts if p[0]<cx],[p for p in pts if p[0]>=cx]]:
        if len(side)>=8:
            h=hull(side); p,a=perim_area(h); per.append(p*scale_m)
    return {"perimeter_m":sum(per)/len(per) if per else None,"legs":per} if per else None
thigh=thigh_circ()
# shoulder width: central cluster width at shoulder slice (use circ width, but circ at shoulder)
sh_l=None; sh_r=None
for n,v in bones.items():
    ln=n.lower()
    if "shoulder" in ln and (ln.endswith(".l") or ln.endswith("_l")): sh_l=v
    if "shoulder" in ln and (ln.endswith(".r") or ln.endswith("_r")): sh_r=v
if sh_l and sh_r:
    shoulder_c={"width_m":math.dist((sh_l.x,sh_l.y,sh_l.z),(sh_r.x,sh_r.y,sh_r.z))*scale_m}
else:
    shoulder_c=circ(land["shoulder_z"])
# volume: integrate central area above hip, leg area below hip
vol=0.0; step=0.02*raw_h; hip_z=land["hip_z"]
for i in range(50):
    zc=zmin+(0.01+i*0.02)*raw_h
    if zc>hip_z:
        c=circ(zc)
        if c: vol+=c["area_m2"]*step*scale_m
    else:
        # leg+torso area: use all torso tris intersect hull area (sum clusters)
        pts=slice_intersect(zc,True)
        if len(pts)<8: continue
        spts=sorted(pts,key=lambda p:p[0]); groups=[[spts[0]]]
        for p in spts[1:]:
            if p[0]-groups[-1][-1][0]>0.08: groups.append([p])
            else: groups[-1].append(p)
        a=0.0
        for g in groups:
            if len(g)>=8:
                h=hull(g); _,aa=perim_area(h); a+=aa
        vol+=a*scale_m*scale_m*step*scale_m
# bone lengths (DEF only)
def bone_len(subs):
    vals=[]
    for o in bpy.data.objects:
        if o.type=='ARMATURE':
            for b in o.data.bones:
                ln=b.name.lower()
                if ln.startswith("def-") and any(s in ln for s in subs): vals.append(b.length*scale_m)
    return sum(vals)/len(vals) if vals else None
ua=bone_len(["upper_arm"]); fa=bone_len(["forearm"]); th=bone_len(["thigh"]); sh=bone_len(["shin"])
arm_len=(ua+fa) if ua and fa else None; leg_len=(th+sh) if th and sh else None
inseam=(float(pelvis.z)-float(ankle.z))*scale_m if pelvis and ankle else None
result={"label":label,"source":src,"scale_note":note,"mesh_objects_used":body_objs,"all_mesh":all_mesh,
 "height_m":H,"raw_height_units":raw_h,"landmarks_z_raw":land,
 "bust":bust,"waist":waist,"hip":hip,"neck":neckc,"thigh_mid":thigh,
 "shoulder_width_m":shoulder_c["width_m"] if shoulder_c else None,
 "arm_length_m":arm_len,"leg_length_m":leg_len,"inseam_m":inseam,
 "volume_slice_m3":vol,"weight_kg_slice":vol*985.0 if vol else None,
 "armature_bone_counts":{o.name:len(o.data.bones) for o in bpy.data.objects if o.type=='ARMATURE'}}
with open(out,"w") as f: json.dump(result,f,indent=2)
print("MEASURE_DONE", json.dumps(result)[:2000])
