# STATUS: PROTOTYPE — honest label, do not present as finished.
# mhx-rig-check.py — Diffeomorphic / MHX rig name check.
#
# WHAT THIS IS:
#   Diffeomorphic is the Blender add-on that imports DAZ characters and
#   can convert their rig to MHX or Rigify. The MHX rig uses its own bone
#   names (spine, chest, thigh.L, shin.L, ...). This file holds that name
#   table and checks a bone list against it, so a DAZ/MHX character can be
#   matched to Physique Lab's core bones before anything is retargeted.
#
# WHAT WAS NOT VERIFIED HERE (say it plainly):
#   - No Diffeomorphic build was installed or run on this VM.
#   - No "stable Blender 5.2 build" of Diffeomorphic was confirmed.
#   - No DAZ character was imported here.
#   The table below is the standard MHX naming pattern; confirm it against
#   the Diffeomorphic version you actually install, inside Blender 5.2,
#   before trusting a retarget built on it.
#   Self-test without Blender:  python3 mhx-rig-check.py --selftest
#
# Core-bone match: Physique Lab core bone -> MHX bone name pattern.
MHX_MAP = {
    "hips": "hips", "spine": "spine", "chest": "chest", "neck": "neck", "head": "head",
    "shoulder_L": "clavicle.L", "shoulder_R": "clavicle.R",
    "upperArm_L": "upper_arm.L", "upperArm_R": "upper_arm.R",
    "lowerArm_L": "forearm.L", "lowerArm_R": "forearm.R",
    "hand_L": "hand.L", "hand_R": "hand.R",
    "upperLeg_L": "thigh.L", "upperLeg_R": "thigh.R",
    "lowerLeg_L": "shin.L", "lowerLeg_R": "shin.R",
    "foot_L": "foot.L", "foot_R": "foot.R",
    "toes_L": "toe.L", "toes_R": "toe.R",
}


def check_mhx(bone_names):
    """Pure check: which core bones does this bone list cover via MHX names?"""
    names = set(bone_names)
    present = [core for core, mhx in MHX_MAP.items() if mhx in names]
    missing = [core for core in MHX_MAP if core not in present]
    return {"present": present, "missing": missing,
            "coverage_pct": round(100.0 * len(present) / len(MHX_MAP), 1)}


if __name__ == "__main__":
    import sys, json
    if "--selftest" in sys.argv:
        full = list(MHX_MAP.values())
        r = check_mhx(full)
        assert r["coverage_pct"] == 100.0 and r["missing"] == [], r
        r2 = check_mhx(["hips", "spine"])
        assert r2["coverage_pct"] < 20.0 and len(r2["missing"]) == 19, r2
        print("mhx-rig-check selftest PASS:", json.dumps(r))
    else:
        print("Run with --selftest, or import check_mhx() inside Blender.")
