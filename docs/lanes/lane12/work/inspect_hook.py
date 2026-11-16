import bpy, json, os
p=os.path.expanduser("~/workspace/browser_downloads/sess-1062573267/browser-download-20261103T175113.252892865Z-0-AnalHook_V1.0.0.blend")
bpy.ops.wm.open_mainfile(filepath=p)
out={"size":os.path.getsize(p),"objects":[]}
for o in bpy.data.objects:
    d={"name":o.name,"type":o.type,"dims":[round(x,5) for x in o.dimensions],"loc":[round(x,5) for x in o.location],"parent":o.parent.name if o.parent else None,"parent_bone":o.parent_bone or None}
    if o.type=='MESH':
        m=o.data; d.update({"verts":len(m.vertices),"polys":len(m.polygons),"mats":[mm.name for mm in m.materials],"shapekeys":[k.name for k in m.shape_keys.key_blocks] if m.shape_keys else [],"vgroups":[g.name for g in o.vertex_groups],"modifiers":[(md.type,md.name) for md in o.modifiers]})
    if o.type=='ARMATURE':
        a=o.data; d.update({"bones":len(a.bones),"bone_names":[b.name for b in a.bones],"pose_bones":[b.name for b in o.pose.bones]})
    if o.type=='EMPTY': d.update({"empty_type":o.empty_display_type})
    out["objects"].append(d)
    print(d, flush=True)
out["armatures"]={a.name:len(a.bones) for a in bpy.data.armatures}
out["actions"]=[a.name for a in bpy.data.actions]
out["materials"]=[m.name for m in bpy.data.materials]
out["images"]=[i.name for i in bpy.data.images]
print("ARM",out["armatures"],"ACT",out["actions"], flush=True)
open(os.path.expanduser("~/workspace/lane12-physics-rugged-test/work/hook.json"),"w").write(json.dumps(out,indent=1,default=str))
print("DONE", flush=True)
