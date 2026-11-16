import bpy, sys
path = sys.argv[sys.argv.index("--")+1]
bpy.ops.wm.open_mainfile(filepath=path)
for ob in bpy.data.objects:
    if ob.type=='MESH':
        print(f"MESHOBJ|{ob.name}|polys={len(ob.data.polygons)}|verts={len(ob.data.vertices)}|parent={ob.parent.name if ob.parent else None}|arm_mod={[m.object.name for m in ob.modifiers if m.type=='ARMATURE']}")
