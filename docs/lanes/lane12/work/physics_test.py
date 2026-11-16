import bpy, json, os, time, math, resource
from mathutils import Vector
from mathutils.bvhtree import BVHTree
W=os.path.expanduser("~/workspace/lane12-physics-rugged-test/work")
OUT=os.path.join(W,"results.json")
res={}
def save():
    with open(OUT,"w") as f: json.dump(res,f,indent=1,default=str)
def log(*a):
    print(*a, flush=True)
def rss_mb():
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,1)
KIR=os.path.join(W,"kiriko_work.blend")
HOOK=os.path.expanduser("~/workspace/browser_downloads/sess-1062573267/browser-download-20261103T175113.252892865Z-0-AnalHook_V1.0.0.blend")
log("OPEN kiriko work copy"); bpy.ops.wm.open_mainfile(filepath=KIR)
scene=bpy.context.scene; scene.render.fps=24; scene.frame_start=1; scene.frame_end=48
# --- link AnalHook objects (working copy only; widgets excluded) ---
with bpy.data.libraries.load(HOOK, link=False) as (df, dt):
    dt.objects=[o for o in df.objects if o in ("AnalHook_Armature","Hook")]
for o in dt.objects:
    if o is not None: bpy.context.collection.objects.link(o)
    log("LINKED", o.name if o else None)
arm_hook=bpy.data.objects["AnalHook_Armature"]; hook=bpy.data.objects["Hook"]
body=bpy.data.objects["Kiriko Mesh"]
# hide heavy non-body meshes from sim scene (in-memory work copy only)
for name in ("Kiriko Hair Mesh","Kiriko Eyebrowns Mesh","Genesis 8 Female Eyelashes Mesh","PS Panty Mesh","Mask"):
    o=bpy.data.objects.get(name)
    if o: o.hide_viewport=True; o.hide_render=True
sub=[m for m in body.modifiers if m.type=='SUBSURF'][0]
sub.show_viewport=False; sub.show_render=False
log("body verts",len(body.data.vertices),"hook verts",len(hook.data.vertices))
# evaluated mesh vertex range helper
def eval_mesh(obj):
    dg=bpy.context.evaluated_depsgraph_get()
    ev=obj.evaluated_get(dg); m=ev.to_mesh()
    mw=ev.matrix_world
    vs=[mw @ v.co for v in m.vertices]
    ev.to_mesh_clear(); return vs
def mesh_volume(obj):
    import bmesh
    dg=bpy.context.evaluated_depsgraph_get()
    ev=obj.evaluated_get(dg); m=ev.to_mesh(); m.transform(ev.matrix_world)
    bm=bmesh.new(); bm.from_mesh(m); vol=bm.calc_volume(signed=True); bm.free(); ev.to_mesh_clear(); return vol
# --- attach frame ---
bpy.context.view_layer.update()
gen=bpy.data.objects["Kiriko"]
pelvis_head=gen.matrix_world @ gen.data.bones["pelvis"].head_local
att_head=arm_hook.matrix_world @ arm_hook.pose.bones["Attachment"].head
att_tail=arm_hook.matrix_world @ arm_hook.pose.bones["Attachment"].tail
res["attach"]={"genesis_pelvis_head":[round(x,5) for x in pelvis_head],
  "analhook_attachment_head_rest":[round(x,5) for x in att_head],
  "analhook_attachment_tail_rest":[round(x,5) for x in att_tail],
  "analhook_root_head":[round(x,5) for x in (arm_hook.matrix_world @ arm_hook.pose.bones["Root"].head)],
  "analhook_ballscale_head":[round(x,5) for x in (arm_hook.matrix_world @ arm_hook.pose.bones["Ball.Scale"].head)],
  "analhook_ballscale_scale":[round(x,3) for x in arm_hook.pose.bones["Ball.Scale"].scale]}
# place hook so Attachment head == pelvis head
base_loc=Vector(pelvis_head)-Vector(att_head)
arm_hook.location=base_loc; bpy.context.view_layer.update()
res["attach"]["armature_location_for_coincident_heads"]=[round(x,5) for x in base_loc]
res["attach"]["hook_mesh_world_dims"]=[round(x,5) for x in hook.dimensions]
try: res["attach"]["hook_mesh_volume_m3"]=round(mesh_volume(hook),8)
except Exception as e: res["attach"]["hook_volume_error"]=str(e)
save(); log("ATTACH",res["attach"])
# --- contact / penetration sweep along hook local Y (world Y at rest orientation) ---
def body_tree():
    dg=bpy.context.evaluated_depsgraph_get()
    return BVHTree.FromObject(body, dg)
def inside_count(hook_vs, tree):
    # ray parity along +X per hook vert, up to 8 hits
    inside=0; depths=[]
    for v in hook_vs:
        hits=0; origin=Vector(v); far=0.0
        for _ in range(8):
            loc,nor,idx,dist=tree.ray_cast(origin, Vector((1,0,0)), 10.0)
            if loc is None: break
            hits+=1; origin=Vector(loc)+Vector((1e-4,0,0))
        if hits%2==1:
            inside+=1
            d=tree.find_nearest(v)
            if d: depths.append(d[3])
    return inside, (max(depths) if depths else 0.0)
def min_dist(hook_vs, tree):
    m=1e9
    for v in hook_vs:
        d=tree.find_nearest(v)
        if d and d[3]<m: m=d[3]
    return m
sweep=[]; t0=time.time()
for off_mm in range(-20,21,2):
    arm_hook.location=base_loc+Vector((0,off_mm/1000.0,0))
    bpy.context.view_layer.update()
    tree=body_tree(); hv=eval_mesh(hook)
    md=min_dist(hv,tree); ins,dep=inside_count(hv,tree)
    sweep.append({"offset_mm":off_mm,"min_surface_distance_mm":round(md*1000,3),
                  "hook_verts_inside_body":ins,"hook_verts_total":len(hv),
                  "max_inside_depth_mm":round(dep*1000,3)})
    log("SWEEP",off_mm,round(md*1000,3),ins)
res["contact_sweep"]={"axis":"world +Y from coincident-attach position, 2 mm steps",
  "time_s":round(time.time()-t0,1),"steps":sweep}
save()
# --- softbody deformation test ---
arm_hook.location=base_loc+Vector((0,0.03,0))
# keyframe collider motion 0.03 -> 0 over frames 1..24
scene.frame_set(1); arm_hook.keyframe_insert(data_path="location", frame=1)
arm_hook.location=base_loc; arm_hook.keyframe_insert(data_path="location", frame=24)
col=hook.modifiers.new("Lane12Collision","COLLISION"); col.settings.thickness_outer=0.005; col.settings.thickness_inner=0.005
sb=body.modifiers.new("Lane12Soft","SOFT_BODY")
s=sb.settings
try: s.mass=1.0
except Exception: pass
s.friction=0.5; s.speed=1.0
try:
    s.use_goal=True; s.goal_default=0.8; s.goal_spring=0.5; s.goal_friction=0.5
except Exception as e: res.setdefault("notes",[]).append("softbody goal set: "+str(e))
try: s.bending=0.5
except Exception: pass
res["softbody_settings"]={"mass":getattr(s,'mass',None),"friction":s.friction,"speed":s.speed,
  "goal_default":getattr(s,'goal_default',None),"goal_spring":getattr(s,'goal_spring',None),
  "bending":getattr(s,'bending',None),"gravity_scene_z":scene.gravity[2]}
rest=eval_mesh(body); restv=[body.matrix_world @ body.data.vertices[i].co for i in range(len(body.data.vertices))]
# rest reference: evaluated at frame 1 before sim advances (armature rest) -> use data coords transformed by body matrix (identity)
curve=[]; t0=time.time()
for fr in range(1,25):
    scene.frame_set(fr); bpy.context.view_layer.update()
    ev=eval_mesh(body)
    if len(ev)!=len(restv): curve.append({"frame":fr,"error":f"vert count {len(ev)} vs {len(restv)}"}); continue
    ds=[(ev[i]-restv[i]).length for i in range(len(ev))]
    curve.append({"frame":fr,"max_mm":round(max(ds)*1000,3),"mean_mm":round(sum(ds)/len(ds)*1000,4),
                  "verts_over_1mm":sum(1 for d in ds if d>0.001),"verts_over_5mm":sum(1 for d in ds if d>0.005)})
    log("SOFT",fr,curve[-1])
res["softbody"]={"frames":24,"wall_s":round(time.time()-t0,1),"sim_fps":round(24/max(time.time()-t0,1e-6),2),
  "peak_max_mm":max(c.get("max_mm",0) for c in curve),"curve":curve,"rss_mb":rss_mb()}
save()
body.modifiers.remove(sb); hook.modifiers.remove(col)
# --- cloth test ---
arm_hook.location=base_loc+Vector((0,0.03,0)); scene.frame_set(1); arm_hook.keyframe_insert(data_path="location", frame=1)
arm_hook.location=base_loc; arm_hook.keyframe_insert(data_path="location", frame=24)
col2=hook.modifiers.new("Lane12Collision","COLLISION"); col2.settings.thickness_outer=0.005; col2.settings.thickness_inner=0.005
cl=body.modifiers.new("Lane12Cloth","CLOTH"); cs=cl.settings
cs.mass=0.3; cs.tension_stiffness=15.0; cs.compression_stiffness=15.0; cs.shear_stiffness=15.0; cs.bending_stiffness=5.0
try: cs.air_damping=1.0
except Exception: pass
res["cloth_settings"]={"mass":cs.mass,"tension":cs.tension_stiffness,"compression":cs.compression_stiffness,
  "shear":cs.shear_stiffness,"bending":cs.bending_stiffness,"self_collision":cs.use_self_collision if hasattr(cs,'use_self_collision') else None}
curve=[]; t0=time.time()
for fr in range(1,25):
    scene.frame_set(fr); bpy.context.view_layer.update()
    ev=eval_mesh(body)
    if len(ev)!=len(restv): curve.append({"frame":fr,"error":f"vert count {len(ev)} vs {len(restv)}"}); continue
    ds=[(ev[i]-restv[i]).length for i in range(len(ev))]
    curve.append({"frame":fr,"max_mm":round(max(ds)*1000,3),"mean_mm":round(sum(ds)/len(ds)*1000,4),
                  "verts_over_1mm":sum(1 for d in ds if d>0.001),"verts_over_5mm":sum(1 for d in ds if d>0.005)})
    log("CLOTH",fr,curve[-1])
res["cloth"]={"frames":24,"wall_s":round(time.time()-t0,1),"sim_fps":round(24/max(time.time()-t0,1e-6),2),
  "peak_max_mm":max(c.get("max_mm",0) for c in curve),"curve":curve,"rss_mb":rss_mb()}
save()
body.modifiers.remove(cl); hook.modifiers.remove(col2)
# remove collider keyframes for later tests
try:
    ad=arm_hook.animation_data
    if ad and ad.action:
        for fc in list(ad.action.layers[0].strips[0].channelbag.fcurves):
            if fc.data_path=="location": ad.action.layers[0].strips[0].channelbag.fcurves.remove(fc)
except Exception as e: res.setdefault("notes",[]).append("keyframe cleanup: "+str(e))
# --- shape-key aggregate (data-level, no per-key naming in output) ---
import array as _arr
sk=body.data.shape_keys
basis=[]; sk.key_blocks[0].data.foreach_get('co', basis)
n=len(body.data.vertices); perkey=[]
for kb in sk.key_blocks[1:]:
    co=[]; kb.data.foreach_get('co', co)
    mx=0.0; tot=0.0
    for i in range(n):
        dx=co[3*i]-basis[3*i]; dy=co[3*i+1]-basis[3*i+1]; dz=co[3*i+2]-basis[3*i+2]
        d=math.sqrt(dx*dx+dy*dy+dz*dz); tot+=d
        if d>mx: mx=d
    perkey.append(mx*1000)
perkey_sorted=sorted(perkey)
res["shapekey_system"]={"body_shapekey_total":len(sk.key_blocks),"body_drivers":len(sk.animation_data.drivers) if sk.animation_data else 0,
  "perkey_max_mm_min":round(min(perkey),3),"perkey_max_mm_median":round(perkey_sorted[len(perkey)//2],3),
  "perkey_max_mm_max":round(max(perkey),3),"perkey_max_mm_mean":round(sum(perkey)/len(perkey),3),
  "keys_max_over_1mm":sum(1 for x in perkey if x>1.0),"keys_max_over_10mm":sum(1 for x in perkey if x>10.0),
  "keys_max_over_50mm":sum(1 for x in perkey if x>50.0),
  "driver_types":{}}
if sk.animation_data:
    from collections import Counter
    res["shapekey_system"]["driver_types"]=dict(Counter(d.driver.type for d in sk.animation_data.drivers if d.driver))
save(); log("SHAPEKEYS done", res["shapekey_system"])
# --- rigid-body drop test ---
bpy.ops.rigidbody.world_add()
rw=scene.rigidbody_world; rw.point_cache.frame_start=1; rw.point_cache.frame_end=48
body.rigid_body.type='PASSIVE'; body.rigid_body.collision_shape='MESH'
hook.rigid_body.type='ACTIVE'; hook.rigid_body.mass=0.30; hook.rigid_body.collision_shape='MESH'
hook.rigid_body.collision_margin=0.001
arm_hook.location=base_loc+Vector((0,0,0.25))
bpy.context.view_layer.update()
# note: rigid body follows object, armature parent may interfere; record hook object world pos per frame
curve=[]; t0=time.time()
for fr in range(1,49):
    scene.frame_set(fr); bpy.context.view_layer.update()
    p=hook.matrix_world.translation
    curve.append({"frame":fr,"hook_world":[round(p.x,5),round(p.y,5),round(p.z,5)]})
    log("RB",fr,curve[-1])
res["rigid_drop"]={"frames":48,"wall_s":round(time.time()-t0,1),"start_offset_m":0.25,
  "mass_kg_assigned":0.30,"curve":curve,"rss_mb":rss_mb()}
save()
# --- fluid low-res test (generic domain, empty space, not character-linked) ---
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(3.0,0.0,0.5))
dom=bpy.context.active_object; dom.name="Lane12FluidDomain"
fd=dom.modifiers.new("Lane12Fluid","FLUID"); fd.fluid_type='DOMAIN'
ds=fd.domain_settings; ds.domain_type='LIQUID'; ds.resolution_max=32; ds.use_mesh=False
try: ds.cache_type='MODULAR'
except Exception: pass
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.08, location=(3.0,0.0,0.8))
inf=bpy.context.active_object; inf.name="Lane12Inflow"
fi=inf.modifiers.new("Lane12Fluid","FLUID"); fi.fluid_type='FLOW'; fi.flow_settings.flow_type='LIQUID'; fi.flow_settings.flow_behavior='INFLOW'
scene.frame_start=1; scene.frame_end=24
t0=time.time()
try:
    bpy.ops.fluid.bake_data()
    res["fluid"]={"domain_resolution":ds.resolution_max,"domain_size_m":1.0,"inflow_radius_m":0.08,
      "frames":24,"wall_s":round(time.time()-t0,1),"status":"bake_data completed","rss_mb":rss_mb()}
except Exception as e:
    res["fluid"]={"domain_resolution":32,"frames":24,"wall_s":round(time.time()-t0,1),"status":"FAILED","error":str(e)}
save(); log("FLUID",res["fluid"])
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(W,"lane12_work.blend"))
res["work_blend"]=os.path.join(W,"lane12_work.blend")
save(); log("ALL DONE rss", rss_mb())
