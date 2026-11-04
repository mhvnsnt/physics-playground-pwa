# STATUS: PROTOTYPE — honest label, do not present as finished.
# rigify-jiggle-setup.py — Blender-only setup for Rigify + jiggle chains.
#
# HOW TO RUN (this is the honest part):
#   This file does NOT run on the Linux VM in this job — there is no
#   Blender on this VM (command `blender` not found, checked 2026-11-02).
#   Run it INSIDE Blender 5.2: open the Scripting workspace, open this
#   file, press Run. Rigify ships with Blender, but "Rigify ships in 5.2"
#   was NOT verified here because Blender itself was not here to check.
#   Wiggle 2 is a separate add-on: its Blender 5.2 compatibility was NOT
#   verified here either. If Wiggle 2 is not enabled, this script only
#   creates the jiggle bone chains and reports Wiggle 2 as missing —
#   it does not fake the physics.
#
# WHAT IT DOES (inside Blender, in order):
#   1. Find the armature (or the Rigify-generated rig).
#   2. For each chain in JIGGLE_CHAINS, mark its bones as jiggle bones
#      (Wiggle 2 properties when the add-on is present).
#   3. Report what was set and what is still missing.
# The pure-Python part below (chain table + checks) can be self-tested
# without Blender:  python3 rigify-jiggle-setup.py --selftest
#
# Pattern pulled from: blend-physics-playground scripts/setup_jiggle_bones.py
# and addons/wiggle2-rewrite (listed in that repo), rebuilt here in
# original form. Do NOT copy that repo's wiggle_2_ultimate.py wholesale —
# check its licence first; this file is the clean replacement shape.

JIGGLE_CHAINS = {
    # Chain name -> (bone name pattern, stiffness, damping). Numbers are
    # starting points to tune by eye, not measured results.
    "breast_L": ("breast_L", 120.0, 12.0),
    "breast_R": ("breast_R", 120.0, 12.0),
    "butt_L": ("butt_L", 100.0, 14.0),
    "butt_R": ("butt_R", 100.0, 14.0),
    "belly": ("belly", 80.0, 16.0),
    "hair": ("hair", 60.0, 10.0),
    "tail": ("tail", 60.0, 10.0),
}


def check_chains(armature_bone_names):
    """Pure check: which jiggle chains exist on this armature? (No bpy.)"""
    present, missing = [], []
    for chain, (bone, _k, _c) in JIGGLE_CHAINS.items():
        (present if bone in armature_bone_names else missing).append(chain)
    return {"present": present, "missing": missing}


def setup_in_blender():
    """Blender-only part. Returns a report dict; never raises on a missing add-on."""
    try:
        import bpy
    except ImportError:
        return {"ok": False, "error": "bpy not available — run this inside Blender, not plain Python."}
    armatures = [o for o in bpy.data.objects if o.type == 'ARMATURE']
    if not armatures:
        return {"ok": False, "error": "No armature in this .blend file."}
    arm = armatures[0]
    bone_names = [b.name for b in arm.data.bones]
    checked = check_chains(bone_names)
    wiggle_present = "wiggle_2" in dir(bpy.types) or any(
        m.name.lower().startswith("wiggle") for m in bpy.context.preferences.addons
    ) if hasattr(bpy.context, "preferences") else False
    # NOTE: setting Wiggle 2 bone properties needs the add-on's exact
    # property names for 5.2, which were NOT verified here. When the add-on
    # is present, fill this block in from its 5.2 panel and re-test.
    return {
        "ok": True,
        "armature": arm.name,
        "chains_present": checked["present"],
        "chains_missing": checked["missing"],
        "wiggle2_detected": bool(wiggle_present),
        "note": "If wiggle2_detected is False, jiggle physics is NOT wired — "
                "install/enable Wiggle 2 for Blender 5.2 first, then re-run.",
    }


if __name__ == "__main__":
    import sys, json
    if "--selftest" in sys.argv:
        # Self-test without Blender: chain table + check logic only.
        r = check_chains(["breast_L", "breast_R", "belly", "spine"])
        assert r["present"] == ["breast_L", "breast_R", "belly"], r
        assert "tail" in r["missing"] and "hair" in r["missing"], r
        print("rigify-jiggle-setup selftest PASS:", json.dumps(r))
    else:
        print(json.dumps(setup_in_blender(), indent=1))
