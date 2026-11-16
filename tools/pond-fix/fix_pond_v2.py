import bpy, json, os
SRC="/home/hatch/workspace/lane10-work/audit/pond_copy.glb"
OUTDIR="/home/hatch/workspace/pond-fix-work"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
report={"removed":[],"kept_boots":{},"uv_fixed":{},"uv_after":{}}
# Inspect boots mesh weights before touching it
o003=bpy.data.objects.get("Mesh0000_003")
if o003:
    vg={}
    for v in o003.data.vertices:
        for g in v.groups:
            vg[o003.vertex_groups[g.group].name]=vg.get(o003.vertex_groups[g.group].name,0)+1
    report["kept_boots"]={"verts":len(o003.data.vertices),"materials":[m.name if m else None for m in o003.data.materials],
        "vertex_groups_top":sorted(vg.items(), key=lambda kv:-kv[1])[:12]}
# Delete ONLY the wedge + import artefact, plus their mesh data blocks
for name in ["Mesh0000_004","Icosphere"]:
    o=bpy.data.objects.get(name)
    if o:
        me=o.data if o.type=='MESH' else None
        verts=len(me.vertices) if me else 0
        mats=[m.name if m else None for m in me.materials] if me else []
        bpy.data.objects.remove(o, do_unlink=True)
        if me and me.users==0:
            bpy.data.meshes.remove(me)
        report["removed"].append({"name":name,"verts":verts,"materials":mats})
# UV repair: only loops shifted below -1 get +16
for o in bpy.data.objects:
    if o.type!='MESH': continue
    me=o.data
    for uv in me.uv_layers:
        fixed=0
        for lp in uv.data:
            u,v=lp.uv
            if u < -1 or v < -1:
                lp.uv=(u+16.0 if u < -1 else u, v+16.0 if v < -1 else v); fixed+=1
        report["uv_fixed"][o.name]={"loops":len(uv.data),"fixed":fixed}
        us=[lp.uv[0] for lp in uv.data]; vs=[lp.uv[1] for lp in uv.data]
        report["uv_after"][o.name]={"u_min":round(min(us),4),"u_max":round(max(us),4),"v_min":round(min(vs),4),"v_max":round(max(vs),4),
            "outside01":sum(1 for u,v in zip(us,vs) if u<0 or u>1 or v<0 or v>1)}
# Purge orphan materials/images: penis material should now be unused (its only mesh deleted + mesh data removed)
for m in list(bpy.data.materials):
    if m.users==0:
        report.setdefault("materials_purged",[]).append(m.name); bpy.data.materials.remove(m)
for im in list(bpy.data.images):
    if im.users==0:
        report.setdefault("images_purged",[]).append(im.name); bpy.data.images.remove(im)
report["materials_after"]=sorted(m.name for m in bpy.data.materials)
report["images_after"]=sorted(im.name for im in bpy.data.images)
report["objects_after"]=[{"name":o.name,"type":o.type,"verts":len(o.data.vertices) if o.type=='MESH' else None,
    "materials":[mm.name if mm else None for mm in o.data.materials] if o.type=='MESH' else []} for o in bpy.data.objects]
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
report["armature"]={"name":arm.name,"bones":len(arm.data.bones)}
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUTDIR,"pond_fixed_v2_work.blend"))
glb=os.path.join(OUTDIR,"Pond_fixed_v2.glb")
bpy.ops.export_scene.gltf(filepath=glb, export_format='GLB', export_animations=False, export_force_sampling=False)
report["glb"]=glb; report["glb_bytes"]=os.path.getsize(glb)
json.dump(report, open(os.path.join(OUTDIR,"fix_report_v2.json"),"w"), indent=1)
print(json.dumps(report,indent=1)); print("EXPORTED",glb,report["glb_bytes"])
