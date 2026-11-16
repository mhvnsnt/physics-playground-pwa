import bpy, sys
path=sys.argv[sys.argv.index("--")+1]
bpy.ops.wm.open_mainfile(filepath=path)
act=bpy.data.actions.get("BG3 Female Rig.001|Scene")
print("ACT", act, type(act))
for layer in act.layers:
    print("LAYER", layer, type(layer))
    for strip in layer.strips:
        print("STRIP", strip, type(strip), dir(strip))
        cb=strip.channelbag
        print("CB", cb, type(cb))
        try:
            cbs=cb()
            print("CB() type", type(cbs))
            for fc in cbs.fcurves[:5]:
                print("FC", fc.data_path)
        except Exception as e:
            print("CB err", e)
