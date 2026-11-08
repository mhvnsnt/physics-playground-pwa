import bpy, time, os
scene=bpy.context.scene; scene.render.fps=24; scene.frame_start=1; scene.frame_end=24
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(3.0,0.0,0.5)); dom=bpy.context.active_object; dom.name="Lane12FluidDomain"
fd=dom.modifiers.new("Lane12Fluid","FLUID"); fd.fluid_type='DOMAIN'; ds=fd.domain_settings
ds.domain_type='LIQUID'; ds.resolution_max=32; ds.use_mesh=False
try: ds.cache_type='MODULAR'
except Exception as e: print("cache_type err", e)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.08, location=(3.0,0.0,0.8)); inf=bpy.context.active_object; inf.name="Lane12Inflow"
fi=inf.modifiers.new("Lane12Fluid","FLUID"); fi.fluid_type='FLOW'; fi.flow_settings.flow_type='LIQUID'; fi.flow_settings.flow_behavior='INFLOW'
bpy.context.view_layer.objects.active=dom; dom.select_set(True)
print("DOMAIN settings:", ds.domain_type, ds.resolution_max, ds.cache_type if hasattr(ds,'cache_type') else None, flush=True)
t0=time.time()
try:
    bpy.ops.fluid.bake_data()
    print("FLUID_OK wall", round(time.time()-t0,1), flush=True)
except Exception as e:
    print("FLUID_FAIL", repr(e), flush=True)
    # fallback: bake_all
    try:
        t0=time.time(); bpy.ops.fluid.bake_all(); print("FLUID_BAKEALL_OK wall", round(time.time()-t0,1), flush=True)
    except Exception as e2:
        print("FLUID_BAKEALL_FAIL", repr(e2), flush=True)
print("cache dir:", ds.cache_directory if hasattr(ds,'cache_directory') else None, flush=True)
import glob
cd=ds.cache_directory if hasattr(ds,'cache_directory') else ''
print("cache files:", glob.glob(os.path.join(cd,'*'))[:20] if cd else [], flush=True)
