import bpy, os
exec(open('/home/hatch/workspace/qhala-complete-100/pass2_motion.py').read().split("# Eevee render sequence")[0])
bpy.ops.wm.save_mainfile(filepath="/home/hatch/workspace/qhala-complete-100/qhala_pass2_work.blend")
print("PASS2 WORK SAVED")
