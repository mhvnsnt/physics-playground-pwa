import bpy, time, os, json
scene=bpy.context.scene; scene.render.fps=24; scene.frame_start=1; scene.frame_end=24
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(3.0,0.0,0.5)); dom=bpy.context.active_object; dom.name="Lane12FluidDomain"
fd=dom.modifiers.new("Lane12Fluid","FLUID"); fd.fluid_type='DOMAIN'; ds=fd.domain_settings
ds.domain_type='LIQUID'; ds.resolution_max=32; ds.use_mesh=False
try: ds.cache_type='MODULAR'
except Exception as e: print("cache_type err", e, flush=True)
ds.cache_directory=os.path.expanduser("~/workspace/lane12-physics-rugged-test/work/fluid_cache")
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.08, location=(3.0,0.0,0.8)); inf=bpy.context.active_object; inf.name="Lane12Inflow"
fi=inf.modifiers.new("Lane12Fluid","FLUID"); fi.fluid_type='FLOW'; fi.flow_settings.flow_type='LIQUID'; fi.flow_settings.flow_behavior='INFLOW'
bpy.context.view_layer.objects.active=dom; dom.select_set(True)
print("DOMAIN", ds.domain_type, ds.resolution_max, ds.cache_directory, flush=True)
t0=time.time(); status=""; err=""
try:
    bpy.ops.fluid.bake_data(); status="bake_data completed"
except Exception as e:
    status="bake_data FAILED"; err=repr(e)
    print("BAKE_DATA_FAIL", err, flush=True)
wall=round(time.time()-t0,1)
files=sorted(os.listdir(ds.cache_directory)) if os.path.isdir(ds.cache_directory) else []
nfiles=0; total=0
for root,_,fs in os.walk(ds.cache_directory):
    nfiles+=len(fs); total+=sum(os.path.getsize(os.path.join(root,f)) for f in fs)
out={"domain_resolution":32,"domain_size_m":1.0,"inflow_radius_m":0.08,"frames":24,"wall_s":wall,"status":status,"error":err,
     "cache_files":nfiles,"cache_bytes":total,"cache_dir":ds.cache_directory}
print("FLUID_RESULT", json.dumps(out), flush=True)
json.dump(out, open(os.path.expanduser("~/workspace/lane12-physics-rugged-test/work/fluid_result.json"),"w"), indent=1)
