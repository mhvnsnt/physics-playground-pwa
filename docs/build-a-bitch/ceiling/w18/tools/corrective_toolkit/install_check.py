"""Add-on install check (sandboxed HOME — zero side effects on real HOME).

Verifies the README install path: zip the package folder, addon_install
the zip, addon_enable, operators registered. Run with HOME pointed at a
scratch dir:
  HOME=/tmp/fakehome-blender-test blender -b --python install_check.py -- <toolkit_dir>
"""
import bpy
import os
import shutil
import sys

argv = sys.argv[sys.argv.index("--") + 1:]
toolkit_dir = argv[0].rstrip("/")

zip_path = "/tmp/corrective_toolkit_install_check"
shutil.make_archive(zip_path, "zip", os.path.dirname(toolkit_dir),
                    os.path.basename(toolkit_dir))
bpy.ops.preferences.addon_install(filepath=zip_path + ".zip")
bpy.ops.preferences.addon_enable(module="corrective_toolkit")
ok_ops = all(hasattr(bpy.ops.w18, name) for name in
             ("capture_corrective", "create_driver", "build_corrective_set",
              "build_fans", "measure_fans",
              "build_controllers", "measure_controllers"))
print("INSTALL_CHECK ops_registered:", ok_ops)
print("INSTALL_CHECK panel tool1:",
      hasattr(bpy.types, "W18_PT_corrective_toolkit"))
print("INSTALL_CHECK panel tool3:",
      hasattr(bpy.types, "W18_PT_joints_fans"))
print("INSTALL_CHECK panel tool2:",
      hasattr(bpy.types, "W18_PT_secondary_controllers"))
assert ok_ops, "w18 operators did not register after install+enable"
print("INSTALL_CHECK PASS")
