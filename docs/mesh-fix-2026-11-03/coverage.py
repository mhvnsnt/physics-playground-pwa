import bpy, sys, json
path=sys.argv[sys.argv.index('--')+1]; out=sys.argv[sys.argv.index('--')+2]
bpy.ops.wm.open_mainfile(filepath=path)
res={}
for o in bpy.data.objects:
    if o.type!='MESH' or o.name.startswith('WGT-'): continue
    me=o.data; total=len(me.vertices)
    if total==0: continue
    # vertex groups with any weight: use groups per vertex via me.vertices[i].groups
    covered=0; groupnames=set()
    for v in me.vertices:
        if v.groups: covered+=1; groupnames.update(o.vertex_groups[g.group].name for g in v.groups if g.group < len(o.vertex_groups))
    # modifiers armature
    arms=[m.object.name for m in o.modifiers if m.type=='ARMATURE' and m.object]
    res[o.name]={"verts":total,"covered":covered,"pct":round(100*covered/total,1) if total else 0,"groups_used":len(groupnames),"arm_mod":arms,"shapekeys":len(me.shape_keys.key_blocks) if me.shape_keys else 0}
json.dump(res,open(out,'w'),indent=1)
print("COV",json.dumps(res)[:1500])
