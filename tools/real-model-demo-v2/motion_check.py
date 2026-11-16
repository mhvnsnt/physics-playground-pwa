import bpy, sys
path = sys.argv[sys.argv.index("--")+1]
bpy.ops.wm.open_mainfile(filepath=path)
for ob in bpy.data.objects:
    if ob.type=='ARMATURE':
        print("ARMOBJ|", ob.name, "action=", ob.animation_data.action.name if ob.animation_data and ob.animation_data.action else None, "nla=", len(ob.animation_data.nla_tracks) if ob.animation_data else 0)
        for tr in (ob.animation_data.nla_tracks if ob.animation_data else []):
            for st in tr.strips:
                print("  NLA|", tr.name, st.name, getattr(st,'action',None).name if getattr(st,'action',None) else None)
for name in ["BG3 Female Rig.001|Scene", "BG3 Female Rig Options"]:
    act=bpy.data.actions.get(name)
    if not act: continue
    # range of a hip/spine-like bone fcurve
    vals={}
    for layer in act.layers:
        for strip in layer.strips:
            for cb in strip.channelbags:
                for fc in cb.fcurves:
                    if 'root' in fc.data_path.lower() or 'pelvis' in fc.data_path.lower() or 'hips' in fc.data_path.lower() or 'spine' in fc.data_path.lower():
                        vs=[kp.co[1] for kp in fc.keyframe_points]
                        if vs: vals[fc.data_path]=(round(min(vs),3), round(max(vs),3), len(vs))
    print("MOTION|", name, list(vals.items())[:6])
