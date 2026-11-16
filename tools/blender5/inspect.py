import bpy, json, math
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/local-models/primaries/golden-thumbs-feminine-humanoid-base-mesh.blend")
out={}
for o in bpy.data.objects:
    out.setdefault(o.type, []).append(o.name)
print("OBJECTS", out)
for o in bpy.data.objects:
    if o.type=='MESH':
        me=o.data
        xs=[v.co.x for v in me.vertices]; ys=[v.co.y for v in me.vertices]; zs=[v.co.z for v in me.vertices]
        print(f"MESH {o.name} verts={len(me.vertices)} polys={len(me.polygons)} x={min(xs):.3f}..{max(xs):.3f} y={min(ys):.3f}..{max(ys):.3f} z={min(zs):.3f}..{max(zs):.3f} loc={tuple(o.location)} scale={tuple(o.scale)}")
        # sample extremes
        def v_at(axis, val, which):
            cand=[v for v in me.vertices if abs(getattr(v.co,axis)-val)<0.02]
            return cand[0].co[:] if cand else None
        print(" topZ", max(me.vertices, key=lambda v: v.co.z).co[:])
        print(" botZ", min(me.vertices, key=lambda v: v.co.z).co[:])
        print(" minX", min(me.vertices, key=lambda v: v.co.x).co[:])
        print(" maxX", max(me.vertices, key=lambda v: v.co.x).co[:])
        print(" minY", min(me.vertices, key=lambda v: v.co.y).co[:])
        print(" maxY", max(me.vertices, key=lambda v: v.co.y).co[:])
