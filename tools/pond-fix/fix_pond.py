import bpy, json, os
SRC="/home/hatch/workspace/lane10-work/audit/pond_copy.glb"
OUTDIR="/home/hatch/workspace/pond-fix-work"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
report={"removed":[],"uv_fixed":{},"uv_after":{},"materials_before":sorted(m.name for m in bpy.data.materials)}
# 1. Remove foreign/hidden meshes + import artefact
for name in ["Mesh0000_003","Mesh0000_004","Icosphere"]:
    o=bpy.data.objects.get(name)
    if o:
        verts=len(o.data.vertices) if o.type=='MESH' else 0
        mats=[m.name if m else None for m in o.data.materials] if o.type=='MESH' else []
        bpy.data.objects.remove(o, do_unlink=True)
        report["removed"].append({"name":name,"verts":verts,"materials":mats})
# 2. UV repair: only loops shifted below -1 get +16 (measured shift, not a blind flip)
for o in bpy.data.objects:
    if o.type!='MESH': continue
    me=o.data
    for uv in me.uv_layers:
        fixed=0; total=len(uv.data)
        for lp in uv.data:
            u,v=lp.uv
            if u < -1 or v < -1:
                lp.uv = (u+16.0 if u < -1 else u, v+16.0 if v < -1 else v)
                fixed+=1
        report["uv_fixed"][o.name]={"layer":uv.name,"loops":total,"fixed":fixed}
        us=[lp.uv[0] for lp in uv.data]; vs=[lp.uv[1] for lp in uv.data]
        report["uv_after"][o.name]={"u_min":round(min(us),4),"u_max":round(max(us),4),"v_min":round(min(vs),4),"v_max":round(max(vs),4),
            "outside01":sum(1 for u,v in zip(us,vs) if u<0 or u>1 or v<0 or v>1)}
# 3. Purge now-unused materials (boots, penis) - do NOT reassign hair/eyes/goggles/outfit to a wrong texture
for m in list(bpy.data.materials):
    if m.users==0:
        report.setdefault("materials_purged",[]).append(m.name)
        bpy.data.materials.remove(m)
report["materials_after"]=sorted(m.name for m in bpy.data.materials)
report["objects_after"]=[{"name":o.name,"type":o.type,"verts":len(o.data.vertices) if o.type=='MESH' else None,
    "materials":[mm.name if mm else None for mm in o.data.materials] if o.type=='MESH' else []} for o in bpy.data.objects]
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
report["armature"]={"name":arm.name,"bones":len(arm.data.bones),"bone_names":[b.name for b in arm.data.bones]}
# save working copy (not for repo)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUTDIR,"pond_fixed_work.blend"))
# export phone GLB, no meshopt (loads without decoder lib), no animations (source has 0)
glb=os.path.join(OUTDIR,"Pond_fixed.glb")
bpy.ops.export_scene.gltf(filepath=glb, export_format='GLB', export_animations=False, export_force_sampling=False)
report["glb"]=glb; report["glb_bytes"]=os.path.getsize(glb)
json.dump(report, open(os.path.join(OUTDIR,"fix_report.json"),"w"), indent=1)
print(json.dumps(report,indent=1))
print("EXPORTED",glb,report["glb_bytes"])
