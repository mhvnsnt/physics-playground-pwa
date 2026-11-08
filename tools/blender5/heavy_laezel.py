import bpy, os, sys, json
OUT="/home/hatch/workspace/rigify-finish-work"
res={"source":"laezel_real.glb body-mesh-only","steps":[]}
def step(n,ok,**kw): res["steps"].append({"step":n,"ok":ok,**kw})
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="/home/hatch/workspace/real-model-demo-v2/laezel_real.glb")
meshes=[o for o in bpy.data.objects if o.type=='MESH']
print("meshes:", [(o.name, len(o.data.vertices)) for o in meshes])
char=max(meshes, key=lambda o: len(o.data.vertices)) if meshes else None
res["mesh"]={"name":char.name,"verts":len(char.data.vertices),"polys":len(char.data.polygons),"dims":[round(v,4) for v in char.dimensions]} if char else None
step("import_body_glb", char is not None, **(res["mesh"] or {}))
bpy.ops.preferences.addon_enable(module='rigify')
bpy.ops.object.select_all(action='DESELECT')
try: bpy.ops.object.armature_human_metarig_add()
except Exception: bpy.ops.object.armature_basic_human_metarig_add()
meta=bpy.context.object
scale=char.dimensions[2]/(meta.dimensions[2] or 1)
meta.scale=(scale,scale,scale); bpy.context.view_layer.update()
step("metarig_height_fit", True, scale=round(scale,4), meta_height=round(meta.dimensions[2],4))
bpy.ops.object.mode_set(mode='POSE')
try:
    bpy.ops.pose.rigify_generate(); rig=bpy.context.object
    res["rig"]={"bones":len(rig.data.bones),"def":sum(1 for b in rig.data.bones if b.name.startswith('DEF-'))}
    step("rigify_generate", True, **res["rig"])
except Exception as e:
    res["rigify_generate_error"]=f"{type(e).__name__}: {e}"; step("rigify_generate", False, error=res["rigify_generate_error"]); rig=None
if rig is not None and char is not None:
    bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.select_all(action='DESELECT'); char.select_set(True); rig.select_set(True)
    bpy.context.view_layer.objects.active=rig
    try:
        bpy.ops.object.parent_set(type='ARMATURE_AUTO')
        nonempty=[]
        for g in char.vertex_groups:
            n=sum(1 for v in char.data.vertices if any(el.group==g.index and el.weight>0.01 for el in v.groups))
            if n: nonempty.append({"group":g.name,"verts":n})
        res["skinning"]={"vg_total":len(char.vertex_groups),"vg_nonempty":len(nonempty),"weighted":sum(1 for v in char.data.vertices if len(v.groups)>0),"verts":len(char.data.vertices),"top":sorted(nonempty, key=lambda x:-x["verts"])[:10]}
        step("parent_automatic_weights", True, **{k:v for k,v in res["skinning"].items() if k!="top"})
    except Exception as e:
        res["skinning_error"]=f"{type(e).__name__}: {e}"; step("parent_automatic_weights", False, error=res["skinning_error"])
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,"laezel-body-rigify.blend"))
    res["saved"]=os.path.join(OUT,"laezel-body-rigify.blend")
json.dump(res, open(os.path.join(OUT,"heavy_laezel_result.json"),"w"), indent=2)
print("HEAVY_DONE", json.dumps(res,indent=2)[:3000])
