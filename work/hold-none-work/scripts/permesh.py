import bpy, sys, json, os
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--")+1])
for o in bpy.data.objects:
    if o.type=='MESH':
        print(json.dumps({"mesh":o.name,"tris":len(o.data.polygons),"verts":len(o.data.vertices),
          "parent":o.parent.name if o.parent else None,
          "mods":[m.type for m in o.modifiers],
          "vg_nonempty":sum(1 for g in o.vertex_groups if any(v.weight>0 for v in o.data.vertices for _ in [0] if False)) if False else len(o.vertex_groups),
          "shapekeys":len(o.data.shape_keys.key_blocks) if o.data.shape_keys else 0}), flush=True)
    elif o.type=='ARMATURE':
        print(json.dumps({"armature":o.name,"bones":len(o.data.bones)}), flush=True)
