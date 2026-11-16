"""W18 corrective toolkit — Tool 1: corrective shape keys (clean-room).

Original Blender code for the Build-A-Bitch line (CEILING Phase 3, Spec C
of the W18 clean-room spec).  The paid reference (Auto-Rig Pro, $50 Full /
$25 Lite, proprietary — methods reference only) publicly offers corrective
shape keys with IK-FK chains and a shape-key driver tool.  This add-on is
our own implementation of that capability on Rigify + Blender's own
systems.  No paid code, UI layout, solver, preset rig, Remap, or X-Muscle
integration was copied — the public feature list is the whole reference.

Tools in this package (Spec C.6 build order: Tool 1 first, then 3, then 2):
- Tool 1 ``corrective_keys`` — THIS add-on.  Pose a joint -> capture the
  deformed mesh as a relative shape key -> auto-create its staged driver.
- Tool 3 ``joints_fans`` — later lane (volume preservation, measured).
- Tool 2 ``secondary_controllers`` — later lane (fine-pose sculpt layer).

Blender 5.2 target.  Operators only; the add-on never edits the base rig
except through the corrective keys / drivers it creates (undoable, named).
"""

bl_info = {
    "name": "W18 Corrective Shape Keys (Tool 1)",
    "author": "Build-A-Bitch / CEILING Phase 3 (original code)",
    "version": (1, 0, 0),
    "blender": (5, 2, 0),
    "location": "View3D > Sidebar > W18 Correctives",
    "description": "Capture corrective shape keys from a posed joint and "
                   "auto-create their staged drivers (Spec C Tool 1).",
    "category": "Rigging",
}

from . import corrective_keys


def register():
    corrective_keys.register()


def unregister():
    corrective_keys.unregister()
