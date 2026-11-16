"""Spec B five-category presets for Tool 1 (`corrective_keys`).

A preset fills in ONLY the *driver shape* — the driving joint, its bend
axis, the bend sign, the staged table, and the keyed-start angle.  The
sculpted delta is always the artist's own; a preset never carries a shape.

Driver-shape values below are OUR OWN measurements on Adri's Rigify rig
(Blender 5.2.3 headless probes, 2026-11-16 — see the lane's
``inspect_adri.json`` / ``probe2`` notes):
- shin / forearm bend axis is the bone's local X; knee flexion is -X
  (foot swings backward), thigh forward bend is +X (knee swings forward).
- keyed_start for the knee follows the BioGearZ3D pattern (public method):
  the shin JCM cycle starts when the shin nears the back of the thigh, not
  from 0 deg — 15 deg here, measured per model by the build lane.
- ``DEF-neck`` does NOT exist on Adri's workhorse rig, so the neck preset
  drives the ``neck`` control bone; the tool validates the bone exists on
  the rig at use time and refuses to build against a missing bone.

Preset fields: ``category`` (Spec B B-1..B-5), ``name``, ``joint`` (with
``{side}`` = ``L``/``R``), ``axis``, ``sign``, ``stages_deg``,
``keyed_start_deg``.
"""

PRESETS = {
    "thigh_buttock": {
        "category": "B-1",
        "name": "thigh_buttock",
        "joint": "DEF-thigh.{side}",
        "axis": "X",
        "sign": +1,
        "stages_deg": [30, 60, 90],
        "keyed_start_deg": 0,
        "notes": "Thigh/buttock on forward bend; multi-rotational (bend + hip "
                 "twist) in the Spec B set — this preset is the bend driver; "
                 "the twist-driven companion key is a second entry.",
    },
    "knee": {
        "category": "B-2",
        "name": "knee",
        "joint": "DEF-shin.{side}",
        "axis": "X",
        "sign": -1,
        "stages_deg": [30, 60, 90, 120],
        "keyed_start_deg": 15,
        "notes": "Bent knee, 4 stages per shin. Keyed start: the cycle ramps "
                 "from 15 deg, when the shin nears the back of the thigh "
                 "(BioGearZ3D keyed-shin pattern).",
    },
    "elbow": {
        "category": "B-3",
        "name": "elbow",
        "joint": "DEF-forearm.{side}",
        "axis": "X",
        "sign": -1,
        "stages_deg": [45, 90],
        "keyed_start_deg": 0,
        "notes": "Elbow bend, staged like the knee (2 stages).",
    },
    "carpal": {
        "category": "B-3",
        "name": "carpal",
        "joint": "DEF-forearm.{side}",
        "axis": "Y",
        "sign": +1,
        "stages_deg": [30, 60],
        "keyed_start_deg": 0,
        "notes": "Carpal / forearm-twist definition. Axis Y is the bone's "
                 "long axis (twist), not a bend.",
    },
    "neck": {
        "category": "B-4",
        "name": "neck",
        "joint": "neck",
        "axis": "X",
        "sign": +1,
        "stages_deg": [15, 30],
        "keyed_start_deg": 0,
        "notes": "Neck muscularity, up-down. Side-side (Z) and twist (Y) "
                 "are companion entries with the same stages. Drives the "
                 "'neck' control bone — DEF-neck does not exist on Adri's "
                 "workhorse rig.",
    },
    "scapula": {
        "category": "B-5",
        "name": "scapula",
        "joint": "DEF-shoulder.{side}",
        "axis": "X",
        "sign": +1,
        "stages_deg": [15, 30],
        "keyed_start_deg": 0,
        "notes": "Scapula / armpit, collar front-back. Bend up-down (Z) and "
                 "twist (Y) are companion entries with the same stages.",
    },
}


def resolve_preset(name, side="L"):
    """Return a copy of a preset with the joint name resolved for a side.

    Raises KeyError for an unknown preset, ValueError for a bad side.
    """
    if name not in PRESETS:
        raise KeyError("unknown preset %r (want one of %s)"
                       % (name, sorted(PRESETS)))
    if side not in ("L", "R"):
        raise ValueError("side must be 'L' or 'R', got %r" % side)
    preset = dict(PRESETS[name])
    preset["joint"] = preset["joint"].format(side=side)
    preset["stages_deg"] = list(preset["stages_deg"])
    return preset
