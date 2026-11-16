import bpy, sys
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1])
for name in ['cobra_girl_head_MESH','cobra_girl_body_MESH','Tiny Eye 1.043','Cube','Cube.002']:
    me=bpy.data.meshes.get(name)
    if not me: continue
    print("VALIDATE",name, "result=", me.validate(verbose=True))
    # stats
    import math
    nanv=sum(1 for v in me.vertices if any(math.isnan(c) for c in v.co))
    print("  nan verts",nanv,"verts",len(me.vertices),"polys",len(me.polygons),"edges",len(me.edges))
    # duplicate positions exact
    pos={}
    dup=0
    for v in me.vertices:
        k=tuple(round(c,6) for c in v.co)
        if k in pos: dup+=1
        else: pos[k]=1
    print("  exact dup positions",dup)
    # zero area
    za=sum(1 for p in me.polygons if p.area==0)
    print("  zero area polys",za)
    # loose
    print("  loose verts (no linked poly)?", sum(1 for v in me.vertices if not v.link_faces) if False else "skip")
