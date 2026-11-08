import bpy
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/blender-top3-work/golden-thumbs-rigified.blend")
for o in bpy.data.objects:
    extra = ""
    if o.type == 'ARMATURE':
        extra = f"bones={len(o.data.bones)} dims={tuple(round(v,3) for v in o.dimensions)}"
    if o.type == 'MESH':
        extra = f"verts={len(o.data.vertices)} polys={len(o.data.polygons)} dims={tuple(round(v,3) for v in o.dimensions)}"
    print("OBJ", o.type, o.name, extra)
# metarig bone names count in edit-independent way
meta = bpy.data.objects.get("metarig")
if meta:
    print("METARIG_BONES", len(meta.data.bones), [b.name for b in meta.data.bones][:10], "...")
rig = bpy.data.objects.get("rig")
if rig:
    print("RIG_BONES", len(rig.data.bones))
    # sample key bones
    for n in ["spine", "spine.001", "head", "upper_arm.L", "thigh.L", "hand.L", "foot.L"]:
        b = rig.data.bones.get(n)
        print("RIGBONE", n, "exists" if b else "MISSING")
    print("RIG_DIMS", tuple(round(v,3) for v in rig.dimensions), "LOC", tuple(round(v,3) for v in rig.location))
char = bpy.data.objects.get("Character")
if char:
    print("CHAR parent:", char.parent.name if char.parent else None)
    print("CHAR vgroups:", len(char.vertex_groups))
