import bpy, sys, json, os
for src in sys.argv[sys.argv.index("--")+1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    try: bpy.ops.wm.open_mainfile(filepath=src)
    except Exception as e: print("OPEN_RAISED", os.path.basename(src), str(e)[:100], flush=True)
    out=[]
    for a in bpy.data.actions:
        # count keyframe points across fcurves, and animated data paths sample
        kp=sum(len(fc.keyframe_points) for fc in a.layers[0].strips[0].channelbags[0].fcurves) if a.layers and a.layers[0].strips and a.layers[0].strips[0].channelbags else 0
        try:
            fr=a.frame_range
        except Exception: fr=(0,0)
        out.append({"name":a.name,"frames":[float(fr[0]),float(fr[1])],"keyframes":kp})
    print(json.dumps({"file":os.path.basename(src),"actions":out}), flush=True)
