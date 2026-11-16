import bpy, sys
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1])
for name in ['qhala_eyebrows','qhala_eyelashes','qhala_TinyEye','qhala_body','qhala_head']:
    o=bpy.data.objects.get(name)
    if not o: print(name,"MISSING"); continue
    from collections import Counter
    print(name, "mesh", o.data.name, "slots", [s.material.name if s.material else None for s in o.material_slots], "face mats", Counter(p.material_index for p in o.data.polygons), "mods", [(m.type,m.name,m.show_render) for m in o.modifiers], "shapekeys", list(o.data.shape_keys.key_blocks.keys())[:5], "... total", len(o.data.shape_keys.key_blocks) if o.data.shape_keys else 0)
    # rig bone names for controls
for arm in ['qhala_rig']:
    a=bpy.data.objects.get(arm)
    print("rig bones sample:", [b.name for b in a.pose.bones][:40])
    # find IK / target / control bones
    for pat in ['IK','ik','target','Target','master','Master','ctrl','CTRL','hip','spine','head','tongue']:
        hits=[b.name for b in a.pose.bones if pat in b.name]
        print(" ",pat,len(hits),hits[:20])
