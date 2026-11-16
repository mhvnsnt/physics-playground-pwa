import bpy, sys
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1])
me=bpy.data.meshes['cobra_girl_head_MESH']
before={p.index: (tuple(p.vertices), p.material_index, p.loop_total) for p in me.polygons}
print("before polys",len(before))
# check per-poly problems pre-validate
for idx,(verts,mat,lt) in before.items():
    if len(set(verts))!=len(verts): print("DUP VERT IN POLY",idx,verts)
    if mat>=3: print("BAD MAT",idx,mat)
    if any(v>=len(me.vertices) for v in verts): print("BAD VERT INDEX",idx,verts)
print("loops",len(me.loops),"poly loop start max",max(p.loop_start+p.loop_total for p in me.polygons))
print("vertex groups on head object:", [g.name for g in bpy.data.objects['qhala_head'].vertex_groups][:10])
res=me.validate(verbose=True)
print("validate result",res)
after={p.index: (tuple(p.vertices), p.material_index, p.loop_total) for p in me.polygons}
print("after polys",len(after))
for idx in before:
    if idx not in after: print("REMOVED POLY",idx,before[idx])
    elif before[idx]!=after[idx]: print("CHANGED POLY",idx,before[idx],"->",after[idx])
