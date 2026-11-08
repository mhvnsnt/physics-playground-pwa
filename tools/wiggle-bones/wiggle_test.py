import bpy, os, sys
# Install wiggle_2.py as an addon from the cloned repo
src="/home/hatch/workspace/rigify-finish-work/wiggle2/wiggle_2.py"
print("wiggle file exists:", os.path.exists(src), os.path.getsize(src) if os.path.exists(src) else 0)
try:
    bpy.ops.preferences.addon_install(filepath=src)
    print("install ok")
except Exception as e:
    print("install error:", type(e).__name__, e)
try:
    bpy.ops.preferences.addon_enable(module='wiggle_2')
    print("enabled:", 'wiggle_2' in bpy.context.preferences.addons)
except Exception as e:
    print("enable error:", type(e).__name__, e)
print("addons with wiggle:", [a.module for a in bpy.context.preferences.addons if 'wiggle' in a.module.lower()])
