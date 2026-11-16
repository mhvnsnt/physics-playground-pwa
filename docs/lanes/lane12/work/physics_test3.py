import bpy, json, os, time, math, resource
from mathutils import Vector
from mathutils.bvhtree import BVHTree
W=os.path.expanduser("~/workspace/lane12-physics-rugged-test/work")
MAIN=os.path.join(W,"results.json"); res=json.load(open(MAIN))
def save():
    with open(MAIN,"w") as f: json.dump(res,f,indent=1,default=str)
def log(*a): print(*a, flush=True)
def rss(): return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,1)
KIR=os.path.join(W,"kiriko_work.blend")
HOOK=os.path.expanduser("~/workspace/browser_downloads/sess-1062573267/browser-download-20261103T175113.252892865Z-0-AnalHook_V1.0.0.blend")
bpy.ops.wm.open_mainfile(filepath=KIR)
scene=bpy.context.scene; scene.render.fps=24; scene.frame_start=1; scene.frame_end=24
with bpy.data.libraries.load(HOOK, link=False) as (df, dt):
    dt.objects=[o for o in df.objects if o in ("AnalHook_Armature","Hook")]
for o in dt.objects:
    if o is not None: bpy.context.collection.objects.link(o)
arm_hook=bpy.data.objects["AnalHook_Armature"]; hook=bpy.data.objects["Hook"]; body=bpy.data.objects["Kiriko Mesh"]
for name in ("Kiriko Hair Mesh","Kiriko Eyebrowns Mesh","Genesis 8 Female Eyelashes Mesh","PS Panty Mesh","Mask"):
    o=bpy.data.objects.get(name)
    if o: o.hide_viewport=True; o.hide_render=True
sub=[m for m in body.modifiers if m.type=='SUBSURF'][0]; sub.show_viewport=False; sub.show_render=False
gen=bpy.data.objects["Kiriko"]
pelvis_head=gen.matrix_world @ gen.data.bones["pelvis"].head_local
att_head=arm_hook.matrix_world @ arm_hook.pose.bones["Attachment"].head
base_loc=Vector(pelvis_head)-Vector(att_head)
arm_hook.location=base_loc; bpy.context.view_layer.update()
# --- baseline: evaluated body at frame 1, NO physics modifiers, vs data coords ---
def eval_world(obj):
    dg=bpy.context.evaluated_depsgraph_get(); ev=obj.evaluated_get(dg); m=ev.to_mesh(); mw=ev.matrix_world
    vs=[mw @ v.co for v in m.vertices]; ev.to_mesh_clear(); return vs
scene.frame_set(1); bpy.context.view_layer.update()
ev0=eval_world(body); data=[body.matrix_world @ v.co for v in body.data.vertices]
ds=[(ev0[i]-data[i]).length for i in range(len(data))]
res["pose_baseline"]={"note":"Evaluated body mesh at frame 1 with no physics modifier, minus raw mesh data coords. This is the pose/bind offset present in EVERY frame-1 measurement (softbody frame 1 and cloth frame 1 are identical, confirming it is not physics).",
  "mean_mm":round(sum(ds)/len(ds)*1000,4),"max_mm":round(max(ds)*1000,3),
  "verts_over_1mm":sum(1 for d in ds if d>0.001),"verts_over_5mm":sum(1 for d in ds if d>0.005)}
save(); log("BASELINE",res["pose_baseline"])
# --- shape-key aggregate (length-guarded) ---
sk=body.data.shape_keys; basis=[]; sk.key_blocks[0].data.foreach_get('co', basis)
n=len(body.data.vertices); perkey=[]; short=0
for kb in sk.key_blocks[1:]:
    co=[]; kb.data.foreach_get('co', co)
    if len(co)!=3*n:
        short+=1; continue
    mx=0.0; tot=0.0
    for i in range(n):
        dx=co[3*i]-basis[3*i]; dy=co[3*i+1]-basis[3*i+1]; dz=co[3*i+2]-basis[3*i+2]
        d=math.sqrt(dx*dx+dy*dy+dz*dz); tot+=d
        if d>mx: mx=d
    perkey.append(mx*1000)
ps=sorted(perkey)
from collections import Counter
res["shapekey_system"]={"body_shapekey_total":len(sk.key_blocks),"body_drivers":len(sk.animation_data.drivers) if sk.animation_data else 0,
  "keys_with_mismatched_length_skipped":short,"keys_measured":len(perkey),
  "perkey_max_mm_min":round(min(perkey),3),"perkey_max_mm_median":round(ps[len(ps)//2],3),
  "perkey_max_mm_max":round(max(perkey),3),"perkey_max_mm_mean":round(sum(perkey)/len(perkey),3),
  "keys_max_over_1mm":sum(1 for x in perkey if x>1.0),"keys_max_over_10mm":sum(1 for x in perkey if x>10.0),
  "keys_max_over_50mm":sum(1 for x in perkey if x>50.0),
  "driver_types":dict(Counter(d.driver.type for d in sk.animation_data.drivers if d.driver)) if sk.animation_data else {}}
save(); log("SHAPEKEYS",res["shapekey_system"])
# --- rigid-body drop (unparented copy) ---
bpy.ops.rigidbody.world_add(); rw=scene.rigidbody_world; rw.point_cache.frame_start=1; rw.point_cache.frame_end=24
body.rigid_body.type='PASSIVE'; body.rigid_body.collision_shape='MESH'
drop=hook.copy(); drop.data=hook.data.copy(); bpy.context.collection.objects.link(drop)
drop.name="Lane12HookDrop"; drop.parent=None; bpy.context.view_layer.update()
start_loc=base_loc+Vector((0,0,0.25))
arm_hook.location=start_loc; bpy.context.view_layer.update(); drop.matrix_world=hook.matrix_world
drop.rigid_body.type='ACTIVE'; drop.rigid_body.mass=0.30; drop.rigid_body.collision_shape='MESH'; drop.rigid_body.collision_margin=0.001
arm_hook.location=base_loc; bpy.context.view_layer.update()
curve=[]; t0=time.time(); prev=None
for fr in range(1,25):
    scene.frame_set(fr); bpy.context.view_layer.update(); p=drop.matrix_world.translation
    vel=round((p.z-prev)*24,4) if prev is not None else None; prev=p.z
    curve.append({"frame":fr,"drop_world":[round(p.x,5),round(p.y,5),round(p.z,5)],"vz_m_s":vel})
    log("RB",fr,curve[-1])
low=min(curve, key=lambda c: c["drop_world"][2]); scene.frame_set(low["frame"]); bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get(); bt=BVHTree.FromObject(body, dg)
dv=eval_world(drop); dists=[bt.find_nearest(v) for v in dv]; dists=[d[3] for d in dists if d]
res["rigid_drop"]={"frames":24,"wall_s":round(time.time()-t0,1),"mass_kg_assigned":0.30,
  "start_armature_loc":[round(x,5) for x in start_loc],"lowest_frame":low,
  "min_surface_distance_at_lowest_mm":round(min(dists)*1000,3) if dists else None,
  "curve":curve,"rss_mb":rss()}
save()
# --- fluid low-res ---
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(3.0,0.0,0.5)); dom=bpy.context.active_object; dom.name="Lane12FluidDomain"
fd=dom.modifiers.new("Lane12Fluid","FLUID"); fd.fluid_type='DOMAIN'; ds=fd.domain_settings
ds.domain_type='LIQUID'; ds.resolution_max=32; ds.use_mesh=False
try: ds.cache_type='MODULAR'
except Exception: pass
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.08, location=(3.0,0.0,0.8)); inf=bpy.context.active_object; inf.name="Lane12Inflow"
fi=inf.modifiers.new("Lane12Fluid","FLUID"); fi.fluid_type='FLOW'; fi.flow_settings.flow_type='LIQUID'; fi.flow_settings.flow_behavior='INFLOW'
scene.frame_start=1; scene.frame_end=24; t0=time.time()
try:
    bpy.ops.fluid.bake_data()
    res["fluid"]={"domain_resolution":ds.resolution_max,"domain_size_m":1.0,"inflow_radius_m":0.08,"frames":24,
      "wall_s":round(time.time()-t0,1),"status":"bake_data completed","rss_mb":rss()}
except Exception as e:
    res["fluid"]={"domain_resolution":32,"frames":24,"wall_s":round(time.time()-t0,1),"status":"FAILED","error":str(e)}
save(); log("FLUID",res["fluid"])
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(W,"lane12_work.blend"))
res["work_blend"]=os.path.join(W,"lane12_work.blend"); save(); log("ALL DONE rss", rss())
