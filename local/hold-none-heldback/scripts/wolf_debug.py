import bpy, json
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/hold-none-work/held-back/wolf_werewolf_rigged.blend")
for o in bpy.data.objects:
    print("OBJ", o.type, o.name, "loc", tuple(round(v,3) for v in o.location), "dims", tuple(round(v,3) for v in o.dimensions) if hasattr(o,'dimensions') else None, flush=True)
    if o.type=='ARMATURE':
        for b in o.data.bones:
            if b.name.startswith("DEF-") and any(k in b.name for k in ["spine","thigh","upper_arm","head"]):
                print("  BONE", b.name, "head", tuple(round(v,3) for v in o.matrix_world @ b.head_local), "tail", tuple(round(v,3) for v in o.matrix_world @ b.tail_local), flush=True)
    if o.type=='MESH':
        print("  mesh verts", len(o.data.vertices), "parent", o.parent.name if o.parent else None, "mods", [m.type for m in o.modifiers], flush=True)
