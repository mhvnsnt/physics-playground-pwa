import bpy, json, os, sys
p=os.path.expanduser("~/workspace/real-model-demo-v2/_kiriko/Kiriko blacked/Kiriko Blacked.blend")
print("OPENING", flush=True)
bpy.ops.wm.open_mainfile(filepath=p)
print("OPENED", flush=True)
out={"size":os.path.getsize(p),"objects":[]}
for o in bpy.data.objects:
    d={"name":o.name,"type":o.type,"dims":[round(x,5) for x in o.dimensions],"loc":[round(x,5) for x in o.location],"parent":o.parent.name if o.parent else None,"parent_bone":o.parent_bone or None,"scale":[round(x,4) for x in o.scale]}
    if o.type=='MESH':
        m=o.data; d.update({"verts":len(m.vertices),"polys":len(m.polygons),"mats":len(m.materials),
          "shapekeys":[k.name for k in m.shape_keys.key_blocks] if m.shape_keys else [],
          "vgroups":len(o.vertex_groups),"modifiers":[(md.type,md.name) for md in o.modifiers]})
    if o.type=='ARMATURE':
        a=o.data; d.update({"bones":len(a.bones),"pose_bones":len(o.pose.bones)})
    out["objects"].append(d); print(d, flush=True)
out["armatures"]={a.name:len(a.bones) for a in bpy.data.armatures}
out["actions"]=[a.name for a in bpy.data.actions]
out["images_n"]=len(bpy.data.images)
out["materials_n"]=len(bpy.data.materials)
print("ARM",out["armatures"],"ACT",out["actions"],"IMG",out["images_n"],"MAT",out["materials_n"], flush=True)
open(os.path.expanduser("~/workspace/lane12-physics-rugged-test/work/kiriko.json"),"w").write(json.dumps(out,indent=1,default=str))
print("DONE", flush=True)
