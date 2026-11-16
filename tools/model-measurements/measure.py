import bpy, sys, os, json, math
# args after --
argv = sys.argv[sys.argv.index("--")+1:]
src = argv[0]; out = argv[1]; label = argv[2]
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
    p=0.0; a=0.0
    for i in range(len(h)):
        x1,y1=h[i]; x2,y2=h[(i+1)%len(h)]
        p+=math.hypot(x2-x1,y2-y1); a+=x1*y2-x2*y1
    return p, abs(a)/2.0
def clusters_xy(pts, gap):
    # split sorted by x into clusters where x-gap > gap
    if not pts: return []
    s=sorted(pts, key=lambda p:p[0]); groups=[[s[0]]]
    for p in s[1:]:
        if p[0]-groups[-1][-1][0] > gap: groups.append([p])
        else: groups[-1].append(p)
    # clusters with <4 pts are noise
    return [g for g in groups if len(g)>=4]

if src.lower().endswith(".blend"):
    bpy.ops.wm.open_mainfile(filepath=src)
else:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=src)

# scene unit info
us = bpy.context.scene.unit_settings
unit_info = {"system": us.system, "length_unit": us.length_unit, "scale_length": us.scale_length}
# depsgraph evaluated meshes
deps = bpy.context.evaluated_depsgraph_get()
mesh_objs=[]
skip_sub = ["hair","eyelash","eyebrow","lash","brow","eye","teeth","tooth","tongue","claw","nail","wgt","gzm","widget","control","camera","light","shoe","boot","glove","sock"]
skip_cloth = ["top","shirt","pants","shorts","dress","skirt","bra","panty","underwear","jacket","coat","vest","sweater","hoodie","bikini","corset","stocking","heel","sandal"]
all_mesh=[]
for o in bpy.data.objects:
    if o.type!='MESH': continue
    try:
        ev = o.evaluated_get(deps)
        me = ev.to_mesh()
    except Exception as e:
        continue
    n = o.name.lower()
    all_mesh.append((o.name, len(me.vertices)))
    if any(s in n for s in skip_sub): continue
    # keep body-ish: if name suggests clothing, skip only if also not body
    if any(s in n for s in skip_cloth) and "body" not in n: continue
    verts=[]
    mw = ev.matrix_world
    for v in me.vertices:
        w = mw @ v.co
        verts.append((w.x,w.y,w.z))
    if verts: mesh_objs.append((o.name, verts))
    ev.to_mesh_clear()
if not mesh_objs:
    print(json.dumps({"label":label,"error":"no body mesh found","all_mesh":all_mesh[:30]}))
    with open(out,"w") as f: json.dump({"label":label,"error":"no body mesh found","all_mesh":all_mesh[:30],"source":src},f,indent=2)
    sys.exit(0)
allpts=[p for _,vs in mesh_objs for p in vs]
zs=[p[2] for p in allpts]; xs=[p[0] for p in allpts]; ys=[p[1] for p in allpts]
zmin,zmax=min(zs),max(zs); raw_h=zmax-zmin
# scale detection
scale_note=""
if raw_h>3.5 and raw_h<300:
    scale_m=0.01; scale_note="Raw height in Blender units was %.2f, in the centimetre range, so units were treated as centimetres (x0.01 m)."%raw_h
elif raw_h<0.5:
    scale_m=1.0; scale_note="Raw height %.3f units is below normal human range; treated as metres anyway and flagged uncalibrated."%raw_h
else:
    scale_m=1.0; scale_note="Units treated as metres (glTF metres, or Blender metric with scale 1)."
    if us.length_unit=='CENTIMETERS': scale_m=0.01; scale_note="Scene length unit is centimetres, so x0.01 m."
    elif us.length_unit=='MILLIMETERS': scale_m=0.001; scale_note="Scene length unit is millimetres, so x0.001 m."
H=raw_h*scale_m
def slice_pts(frac, half=0.015):
    zc=zmin+frac*raw_h; lo=zc-half*raw_h; hi=zc+half*raw_h
    return [(p[0],p[1]) for p in allpts if lo<=p[2]<=hi]
def circ(frac):
    pts=slice_pts(frac)
    if len(pts)<8: return None
    # shoulder width estimate for cluster gap
    sw = (max(p[0] for p in pts)-min(p[0] for p in pts)) if pts else 0.3
    tot_p=0.0; tot_a=0.0
    for cl in clusters_xy(pts, max(0.05, sw*0.18)):
        h=hull(cl); p,a=perim_area(h); tot_p+=p; tot_a+=a
    return {"perimeter_m": tot_p*scale_m, "area_m2": tot_a*scale_m*scale_m, "points": len(pts)}
def width_at(frac):
    pts=slice_pts(frac,0.02)
    if not pts: return None
    return (max(p[0] for p in pts)-min(p[0] for p in pts))*scale_m
bust=circ(0.76); waist=circ(0.61); hip=circ(0.53); thigh=circ(0.40)
# volume integration: 2% slices, cluster areas
vol=0.0; slice_step=0.02*raw_h
for i in range(50):
    frac=0.01+i*0.02
    pts=slice_pts(frac,0.01)
    if len(pts)<8: continue
    sw=(max(p[0] for p in pts)-min(p[0] for p in pts)) if pts else 0.3
    a=0.0
    for cl in clusters_xy(pts, max(0.05, sw*0.18)):
        h=hull(cl); _,aa=perim_area(h); a+=aa
    vol+=a*scale_m*scale_m*slice_step*scale_m
density=985.0
weight_kg=vol*density
# armature bone lengths
arm_info={}
for o in bpy.data.objects:
    if o.type=='ARMATURE':
        bl={}
        for b in o.data.bones:
            bl[b.name]=float(b.length)*scale_m
        arm_info[o.name]=bl
def chain_len(names_sub):
    total=0.0; found=[]
    for arm,bl in arm_info.items():
        for n,l in bl.items():
            ln=n.lower()
            if any(s in ln for s in names_sub):
                # avoid double counting left/right? sum both sides then average later is messy; just report per-bone list in raw
                pass
    return found
result={
 "label":label,"source":src,"unit_info":unit_info,"scale_note":scale_note,
 "mesh_objects_used":[n for n,_ in mesh_objs],"all_mesh_top":sorted(all_mesh,key=lambda x:-x[1])[:15],
 "raw_height_units":raw_h,"height_m":H,
 "bust":bust,"waist":waist,"hip":hip,"thigh_mid":thigh,
 "shoulder_width_m":width_at(0.82),"neck_m":width_at(0.87),
 "volume_m3":vol,"weight_kg_est":weight_kg,
 "armatures":{k:{"bone_count":len(v)} for k,v in arm_info.items()},
 "zmin":zmin,"zmax":zmax,
}
with open(out,"w") as f: json.dump(result,f,indent=2)
print("MEASURE_DONE", json.dumps(result)[:2000])
