import bpy, sys
path = sys.argv[sys.argv.index("--")+1]
bpy.ops.wm.open_mainfile(filepath=path)
for act in bpy.data.actions:
    try: fr = act.frame_range
    except Exception: fr = [0,0]
    if fr[1]-fr[0] < 2: continue
    bones=set(); others=set()
    for layer in act.layers:
        for strip in layer.strips:
            for cb in strip.channelbags:
                for fc in cb.fcurves:
                    dp=fc.data_path
                    if "pose.bones" in dp: bones.add(dp.split('"')[1] if '"' in dp else dp)
                    else: others.add(dp[:50])
    print(f"ACTION|{act.name}|{fr[0]}-{fr[1]}|bones={len(bones)}|sample={sorted(bones)[:4]}|other={sorted(others)[:3]}")
