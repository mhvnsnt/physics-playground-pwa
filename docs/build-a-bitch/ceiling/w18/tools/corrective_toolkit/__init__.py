"""W18 corrective toolkit — Tools 1 + 3 (clean-room).

Original Blender code for the Build-A-Bitch line (CEILING Phase 3, Spec C
of the W18 clean-room spec).  The paid reference (Auto-Rig Pro, $50 Full /
$25 Lite, proprietary — methods reference only) publicly offers corrective
shape keys with IK-FK chains, joints fans for volume preservation, and
secondary controllers.  This add-on is our own implementation of those
capabilities on Rigify + Blender's own systems.  No paid code, UI layout,
solver, preset rig, Remap, or X-Muscle integration was copied — the public
feature list is the whole reference.

Tools in this package (Spec C.6 build order: Tool 1 first, then 3, then 2):
- Tool 1 ``corrective_keys`` — pose a joint -> capture the deformed mesh
  as a relative shape key -> auto-create its staged driver.
- Tool 3 ``joints_fans`` — THIS add-on, since v1.1.0.  Helper fan bones at
  elbow, wrist, thigh, knee: each fan carries a fraction of the joint
  rotation proportional to its angular position around the hinge axis, so
  the joint cross-section keeps its area (volume preservation without
  dual-quaternion skinning).  The tool measures the area before/after bend
  and reports it.
- Tool 2 ``secondary_controllers`` — later lane (fine-pose sculpt layer).

Blender 5.2 target.  Operators only; the add-on never edits the base rig
except through the corrective keys / drivers / fan bones it creates
(undoable, named).
"""

bl_info = {
    "name": "W18 Corrective Toolkit (Tools 1 + 3)",
    "author": "Build-A-Bitch / CEILING Phase 3 (original code)",
    "version": (1, 1, 0),
    "blender": (5, 2, 0),
    "location": "View3D > Sidebar > W18 Correctives",
    "description": "Corrective shape keys (Tool 1) and joints fans for "
                   "volume preservation (Tool 3) — Spec C.",
    "category": "Rigging",
}

from . import corrective_keys
from . import joints_fans


def register():
    corrective_keys.register()
    joints_fans.register()


def unregister():
    joints_fans.unregister()
    corrective_keys.unregister()
