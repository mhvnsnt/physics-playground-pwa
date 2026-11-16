import bpy, sys, os, json
argv=sys.argv[sys.argv.index("--")+1:]
blend, outdir=argv[0], argv[1]
bpy.ops.wm.open_mainfile(filepath=blend)
out={"armature_objects":[],"skinned_meshes":[],"unskinned_meshes":[]}
for o in bpy.data.objects:
    if o.type=='ARMATURE':
        out["armature_objects"].append({"name":o.name,"bones":len(o.data.bones),"bone_names":[b.name for b in o.data.bones][:200]})
    if o.type=='MESH':
        mods=[{"type":m.type,"object":m.object.name if getattr(m,'object',None) else None} for m in o.modifiers]
        vg=len(o.vertex_groups)
        if any(m["type"]=='ARMATURE' for m in mods):
            out["skinned_meshes"].append({"name":o.name,"vertex_groups":vg,"modifiers":mods})
        else:
            out["unskinned_meshes"].append({"name":o.name,"vertex_groups":vg,"modifiers":mods})
with open(os.path.join(outdir,"rig_check.json"),"w") as f: json.dump(out,f,indent=2)
print("RIG_CHECK", len(out["armature_objects"]), len(out["skinned_meshes"]), len(out["unskinned_meshes"]))
