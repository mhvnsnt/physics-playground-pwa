import bpy, sys
path = sys.argv[sys.argv.index("--")+1]
bpy.ops.wm.open_mainfile(filepath=path)
for act in bpy.data.actions:
    try: fr = act.frame_range
    except Exception: fr = [0,0]
    if fr[1]-fr[0] < 2: continue
    bones = set()
    objs = set()
    try:
        for ch in act.layers[0].strips[0].channelbag.fcurves if act.layers else []:
            dp = ch.data_path
            if "pose.bones" in dp: bones.add(dp.split('"')[1] if '"' in dp else dp)
            else: objs.add(dp[:60])
    except Exception as e:
        objs.add("ERR:"+str(e))
    print(f"ACTION|{act.name}|{fr[0]}-{fr[1]}|bones={len(bones)}|sample_bones={sorted(bones)[:5]}|other={sorted(objs)[:3]}")
