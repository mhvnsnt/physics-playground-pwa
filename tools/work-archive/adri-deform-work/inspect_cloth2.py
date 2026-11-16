"""Dump every attribute of the ClothSettings for both sim objects, to find
the structural/tensile stiffness value and name. Writes to
inspect_cloth2.txt with explicit flush.
Usage: blender -b -t 1 -noaudio --python inspect_cloth2.py"""
import bpy, os

W = "/home/hatch/workspace/adri-deform-work"
PROG = open(os.path.join(W, "inspect_cloth2.txt"), "w")

def log(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    PROG.write(s + "\n"); PROG.flush()

log("START inspect_cloth2")
bpy.ops.wm.open_mainfile(filepath=os.path.join(W, "adri_deform_work3.blend"),
                         load_ui=False)
log("OPENED")
for o in bpy.data.objects:
    if o.name.endswith("_sim"):
        for m in o.modifiers:
            if m.type == "CLOTH":
                s = m.settings
                log("SETTINGS", o.name)
                for name in sorted(dir(s)):
                    if name.startswith("_"):
                        continue
                    try:
                        v = getattr(s, name)
                    except Exception:
                        continue
                    if isinstance(v, (int, float, str, bool)):
                        log("  ", name, "=", v)
log("INSPECT_CLOTH2_DONE")
PROG.close()
