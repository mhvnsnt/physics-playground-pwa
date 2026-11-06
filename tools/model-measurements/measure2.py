import bpy, sys, json, math
argv = sys.argv[sys.argv.index("--")+1:]
src, out, label = argv[0], argv[1], argv[2]
def hull(points):
    pts = sorted(set(points))
    if len(pts) < 3: return pts
    def cross(o,a,b): return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    lower=[]
    for p in pts:
        while len(lower)>=2 and cross(lower[-2],lower[-1],p) <= 0: lower.pop()
        lower.append(p)
    upper=[]
    for p in reversed(pts):
        while len(upper)>=2 and cross(upper[-2],upper[-1],p) <= 0: upper.pop()
        upper.append(p)
    return lower[:-1]+upper[:-1]
def perim_area(h):
    if len(h)<3: return 0.0,0.0
    p=a=0.0
    for i in range(len(h)):
        x1,y1=h[i]; x2,y2=h[(i+1)%len(h)]
        p+=math.hypot(x2-x1,y2-y1); a+=x1*y2-x2*y1
    return p, abs(a)/2.0
def clusters_xy(pts, gap):
    if not pts: return []
    s=sorted(pts, key=lambda p:p[0]); groups=[[s[0]]]
    for p in s[1:]:
        if p[0]-groups[-1][-1][0] > gap: groups.append([p])
        else: groups[-1].append(p)
    return [g for g in groups if len(g)>=4]
ARM_SUB=["upper_arm","forearm","lower_arm","hand","finger","thumb","wrist","upperarm","forearm"]
LEG_SUB=["thigh","shin","calf","foot","toe","leg"]
def is_arm(g):
    g=g.lower()
    return any(s in g for s in ARM_SUB) or ("arm" in g and "shoulder" not in g)
def is_leg(g):
    g=g.lower(); return any(s in g for s in LEG_SUB)
if src.lower().endswith(".blend"):
    bpy.ops.wm.open_mainfile(filepath=src)
else:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=src)
us=bpy.context.scene.unit_settings
deps=bpy.context.evaluated_depsgraph_get()
candidates=[]
for o in bpy.data.objects:
    if o.type!='MESH': continue
    n=o.name.lower()
    if any(s in n for s in ["icosphere","helper","sphere","wgt","gzm","widget","control","camera","light"]): continue
    has_arm = any(m.type=='ARMATURE' for m in o.modifiers)
    try:
        ev=o.evaluated_get(deps); me=ev.to_mesh()
    except Exception: continue
    candidates.append((o,ev,me,has_arm,len(me.vertices)))
    # do not clear yet
skinned=[c for c in candidates if c[3]]
chosen = skinned if skinned else sorted(candidates, key=lambda c:-c[4])[:1]
mesh_objs=[]; all_mesh=[]
for o,ev,me,has_arm,nv in candidates:
    all_mesh.append((o.name,nv,has_arm))
for o,ev,me,has_arm,nv in chosen:
    n=o.name.lower()
    if any(s in n for s in ["hair","eyelash","eyebrow","lash","brow","eye","teeth","tooth","tongue","claw","nail","shoe","boot","glove","sock"]): continue
    if any(s in n for s in ["top","shirt","pants","shorts","dress","skirt","bra","panty","underwear","jacket","coat","vest","sweater","hoodie","bikini","corset","stocking"]) and "body" not in n: continue
    mw=ev.matrix_world; verts=[]
    # vertex groups from original mesh (evaluated mesh may lose groups? use o.data)
    groups = o.data.vertices if hasattr(o.data,'vertices') else []
    for i,v in enumerate(me.vertices):
        # dominant group: use evaluated mesh groups if present, else original by index if counts match
        gname=""
        try:
            gs=me.vertices[i].groups
            if gs:
                gname=o.vertex_groups[max(gs, key=lambda g:g.weight)].name if o.vertex_groups else ""
        except Exception: pass
        w=mw @ v.co; verts.append((w.x,w.y,w.z,gname))
    if verts: mesh_objs.append((o.name,verts))
    ev.to_mesh_clear()
if not mesh_objs:
    with open(out,"w") as f: json.dump({"label":label,"error":"no body mesh","all_mesh":all_mesh,"source":src},f,indent=2)
    print("NO_BODY"); sys.exit(0)
allpts=[(p[0],p[1],p[2]) for _,vs in mesh_objs for p in vs]
allpts_g=[p for _,vs in mesh_objs for p in vs]
zs=[p[2] for p in allpts]; zmin,zmax=min(zs),max(zs); raw_h=zmax-zmin
if raw_h>3.5 and raw_h<300: scale_m=0.01; scale_note="Raw height %.2f units in centimetre range, treated as cm (x0.01)."%raw_h
elif raw_h<0.5: scale_m=1.0; scale_note="Raw height %.3f units below normal range, treated as metres and flagged uncalibrated."%raw_h
else:
    scale_m=1.0; scale_note="Units treated as metres."
    if us.length_unit=='CENTIMETERS': scale_m=0.01; scale_note="Scene length unit centimetres, x0.01."
    elif us.length_unit=='MILLIMETERS': scale_m=0.001; scale_note="Scene length unit millimetres, x0.001."
H=raw_h*scale_m
def slice_xy(frac, half=0.015, torso_only=False, leg_only=False):
    zc=zmin+frac*raw_h; lo=zc-half*raw_h; hi=zc+half*raw_h; out=[]
    for (x,y,z,g) in allpts_g:
        if not (lo<=z<=hi): continue
        if torso_only and is_arm(g): continue
        if leg_only and not is_leg(g): continue
        out.append((x,y))
    return out
def circ(frac, torso_only=False, leg_only=False):
    pts=slice_xy(frac, torso_only=torso_only, leg_only=leg_only)
    if len(pts)<8: return None
    sw=max(p[0] for p in pts)-min(p[0] for p in pts)
    tot_p=tot_a=0.0
    for cl in clusters_xy(pts, max(0.05, sw*0.18)):
        h=hull(cl); p,a=perim_area(h); tot_p+=p; tot_a+=a
    return {"perimeter_m":tot_p*scale_m,"area_m2":tot_a*scale_m*scale_m,"points":len(pts)}
def width_at(frac, torso_only=True):
    pts=slice_xy(frac,0.02,torso_only=torso_only)
    if not pts: return None
    return (max(p[0] for p in pts)-min(p[0] for p in pts))*scale_m
bust=circ(0.76,torso_only=True); waist=circ(0.61,torso_only=True); hip=circ(0.53,torso_only=True)
# thigh: per leg, average perimeter
thigh=None
pts=slice_xy(0.40,0.015,leg_only=True)
if len(pts)>=8:
    # split by x sign relative to centre
    cx=sum(p[0] for p in pts)/len(pts)
    per=[]
    for side in [ [p for p in pts if p[0]<cx], [p for p in pts if p[0]>=cx] ]:
        if len(side)>=4:
            h=hull(side); p,a=perim_area(h); per.append(p*scale_m)
    if per: thigh={"perimeter_m":sum(per)/len(per),"legs":per,"points":len(pts)}
# mesh volume via bmesh for chosen meshes (evaluated, triangulated approx using original polygons)
vol_mesh=0.0
for o,ev,me,has_arm,nv in chosen:
    # use evaluated mesh polygons
    try:
        mw=ev.matrix_world; v=0.0
        for poly in me.polygons:
            vs=[mw @ me.vertices[i].co for i in poly.vertices]
            for i in range(1,len(vs)-1):
                a,b,c=vs[0],vs[i],vs[i+1]
                v+= (a.x*(b.y*c.z-b.z*c.y)-a.y*(b.x*c.z-b.z*c.x)+a.z*(b.x*c.y-b.y*c.x))/6.0
        vol_mesh+=abs(v)*scale_m**3
    except Exception: pass
# slice volume (torso+legs, arms excluded) as cross-check
vol_slice=0.0; step=0.02*raw_h
for i in range(50):
    frac=0.01+i*0.02; pts=slice_xy(frac,0.01,torso_only=True)
    if len(pts)<8: continue
    sw=max(p[0] for p in pts)-min(p[0] for p in pts) if pts else 0.3; a=0.0
    for cl in clusters_xy(pts, max(0.05, sw*0.18)):
        h=hull(cl); _,aa=perim_area(h); a+=aa
    vol_slice+=a*scale_m*scale_m*step*scale_m
arm_info={}
for o in bpy.data.objects:
    if o.type=='ARMATURE':
        arm_info[o.name]={"bone_count":len(o.data.bones)}
result={"label":label,"source":src,"scale_note":scale_note,"unit_length":us.length_unit,
 "mesh_objects_used":[n for n,_ in mesh_objs],"all_mesh":all_mesh,
 "raw_height_units":raw_h,"height_m":H,
 "bust":bust,"waist":waist,"hip":hip,"thigh_mid":thigh,
 "shoulder_width_m":width_at(0.82),"neck_width_m":width_at(0.87),
 "volume_mesh_m3":vol_mesh,"volume_slice_m3":vol_slice,
 "weight_kg_mesh":vol_mesh*985.0 if vol_mesh else None,
 "weight_kg_slice":vol_slice*985.0 if vol_slice else None,
 "armatures":arm_info,"zmin":zmin,"zmax":zmax}
with open(out,"w") as f: json.dump(result,f,indent=2)
print("MEASURE_DONE", json.dumps(result)[:2500])
