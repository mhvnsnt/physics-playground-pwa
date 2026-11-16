"""Make a yawed copy of the UN-YAWED v471-pond-v5smooth bake.
Usage (inside Blender):
  blender -b <blend> --python make_yaw_test.py -- --yaw-deg <deg> --out <path>
Applies a rigid armature-object rotation about world Z. The smoothing
(gap-fill + OneEuro + v5 re-bake) is untouched; only the yaw changes.
"""
import argparse, math, sys
import bpy

def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    p = argparse.ArgumentParser()
    p.add_argument("--yaw-deg", type=float, required=True)
    p.add_argument("--out", required=True)
    a = p.parse_args(argv)
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    print("Armature obj rotation before:", tuple(round(math.degrees(x), 3) for x in arm.rotation_euler))
    arm.rotation_euler = (0.0, 0.0, math.radians(a.yaw_deg))
    bpy.ops.wm.save_as_mainfile(filepath=a.out)
    print(f"SAVED yaw blend: {a.out} yaw_deg={a.yaw_deg}")
    print("Armature obj rotation after:", tuple(round(math.degrees(x), 3) for x in arm.rotation_euler))

main()
