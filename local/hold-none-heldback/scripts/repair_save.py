import bpy, sys, os
argv = sys.argv[sys.argv.index("--")+1:]
src, out = argv[0], argv[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
try:
    bpy.ops.wm.open_mainfile(filepath=src)
except Exception as e:
    print("OPEN_RAISED_BUT_CONTINUING", e, flush=True)
bpy.ops.wm.save_as_mainfile(filepath=out)
print("REPAIRED_SAVED", out, os.path.getsize(out), flush=True)
