"""W18 corrective toolkit — Tools 1 + 3 + 2 (clean-room).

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
  as a relative shape key -> auto-create its staged driver.  Since v1.3.0
  every stage key is clearance-checked against the outer layers at build
  time (clamped so the base stays >=1 mm inside its cover — Mae knee_120
  pushed 4 verts 1.4-3.7 mm outside the boot before this fix).  Since
  v1.3.2 the check has a proximity gate: it only runs when a moved
  vertex is within 20 mm of a cover surface, so a far-away mesh can
  never zero a key (v25's knee keys were scaled to 0 by a +367 mm
  "distance" to the hair).  Since v1.3.3 the signed distance itself
  is measured only against covers within 20 mm of each vertex — the
  old max-across-all-covers rule let far hair (+400 mm) swamp a real
  near cover (the skirt at -2 mm).
- Tool 3 ``joints_fans`` — since v1.1.0.  Helper fan bones at elbow,
  wrist, thigh, knee: each fan carries a fraction of the joint rotation
  proportional to its angular position around the hinge axis, so the
  joint cross-section keeps its area (volume preservation without
  dual-quaternion skinning).  The tool measures the area before/after bend
  and reports it.  Since v1.3.0 the fan drivers read the joint's MEASURED
  bend axis (v1.2.0 hard-coded ROT_X, so every Z-bend joint's fans were
  dead in a fresh build), and the weight moves skip covered verts on
  layered models (the layer guard — a covered inner layer must collapse
  with its cover, not preserve volume through it).  Since v1.3.1 the
  guard is layered-all: once ANY mixed vertex is covered at rest the
  joint IS layered and ALL mixed vertices keep their leg weights —
  rest-coverage understates the fold (Mae knee: 178/365 rest-covered,
  but 108 base-first rays at 120 deg until all 365 were skipped).
- Tool 2 ``secondary_controllers`` — since v1.2.0.  Bendy-bone twist
  controllers along limbs as an alternative/complement to corrective
  keys: 2 twist segments per limb section, heads at the measured joint
  centre, tails collinear with the limb, each carrying a fraction of the
  joint rotation.  Three modes: Twist (exportable — baked to bone
  rotations), Additive (additive rotation layer, exportable), Bendy-Bones
  (Blender only).  The controller is the fine-pose sculpt layer — it
  never replaces a corrective where a corrective is the measured fix.
- Anatomy direction gate ``anatomy`` — since v1.3.4 (Mae knee fix,
  2026-11-17).  Forward is measured from the feet (toe direction),
  cross-checked against the head/nose search over body + face meshes;
  bend signs are detected and validated against the anatomy gate
  (knee: foot behind the joint; elbow: wrist forward of the joint).
  A sign that fails the gate is rejected even if it has the largest
  displacement — the W17 displacement-only probe picked Mae's knee
  backwards because the forward it measured against was 180 deg wrong
  (the nose lives on the face mesh; the body-only search found the back
  of the skull).

Blender 5.2 target.  Operators only; the add-on never edits the base rig
except through the corrective keys / drivers / fan bones / controller
bones it creates (undoable, named).
"""

bl_info = {
    "name": "W18 Corrective Toolkit (Tools 1 + 3 + 2)",
    "author": "Build-A-Bitch / CEILING Phase 3 (original code)",
    "version": (1, 3, 4),
    "blender": (5, 2, 0),
    "location": "View3D > Sidebar > W18 Correctives",
    "description": "Corrective shape keys (Tool 1), joints fans for "
                   "volume preservation (Tool 3), and secondary "
                   "controllers (Tool 2) — Spec C.",
    "category": "Rigging",
}

from . import anatomy
from . import corrective_keys
from . import joints_fans
from . import secondary_controllers


def register():
    corrective_keys.register()
    joints_fans.register()
    secondary_controllers.register()


def unregister():
    secondary_controllers.unregister()
    joints_fans.unregister()
    corrective_keys.unregister()
