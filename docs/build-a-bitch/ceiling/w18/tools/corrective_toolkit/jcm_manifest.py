"""JCM manifest — schema ``jcm/v1`` (shared with Spec B, one schema, two specs).

A manifest records, per corrective shape key: which morph, which Spec B
category (B-1..B-5), which joint drives it, on which axis, the staged table
(stage angles in DRIVER-rotation degrees — the driving pose bone's local
rotation, not the measured inter-bone angle), the keyed-start angle, and the
default strength.  The Blender driver and the three.js runtime
(``morphTargetInfluences`` driven by joint angles per frame) both read this
one table, so the two runtimes agree by construction.

Schema (``jcm/v1``)::

    {
      "schema": "jcm/v1",
      "model": "adri",
      "armature": "Adri Rig",
      "mesh": "Adri Mesh",
      "licence_note": "...",
      "entries": [
        {
          "morph": "adri_DEF-shin.L_knee_90",   // shape-key / morph-target name
          "category": "B-2",                     // Spec B category
          "category_name": "knee",
          "driver_joint": "DEF-shin.L",          // must exist on the rig
          "driver_axis": "X",                    // local rotation axis
          "driver_sign": -1,                     // +1/-1: bend direction
          "stage_deg": 90,                       // this key's stage angle
          "stage_angles_deg": [30, 60, 90, 120], // full staged table
          "keyed_start_deg": 15,                 // JCM stays 0 below this
          "strength_default": 1.0,               // dialable 0..1
          "measured_bend_deg": 82.7,             // measured inter-bone bend
          "sculpt_notes": "...",
          "inverse_residual_max_mm": 0.001       // capture verification
        }
      ]
    }

Licence note: this schema and every value in it are our own measurements on
our own models.  The five categories and the staged/keyed driver *ideas* are
public behaviour of the paid reference (Ultimate Natural Bend Morphs, $29.95,
proprietary DAZ store licence — methods reference only); the numbers are
ours.  Nothing paid was opened, copied, or redistributed.
"""

import json
import os

SCHEMA = "jcm/v1"

CATEGORIES = {
    "B-1": "thigh_buttock",
    "B-2": "knee",
    "B-3": "elbow_carpal",
    "B-4": "neck",
    "B-5": "scapula",
}

REQUIRED_ENTRY_FIELDS = (
    "morph", "category", "driver_joint", "driver_axis", "driver_sign",
    "stage_deg", "stage_angles_deg", "keyed_start_deg",
    "strength_default", "sculpt_notes",
)


def new_manifest(model, armature, mesh, licence_note=""):
    """Return an empty jcm/v1 manifest dict."""
    return {
        "schema": SCHEMA,
        "model": model,
        "armature": armature,
        "mesh": mesh,
        "licence_note": licence_note,
        "entries": [],
    }


def validate_entry(entry):
    """Raise ValueError listing every problem with one manifest entry."""
    problems = []
    for field in REQUIRED_ENTRY_FIELDS:
        if field not in entry:
            problems.append("missing field: %s" % field)
    if problems:
        raise ValueError("; ".join(problems))
    if entry["category"] not in CATEGORIES:
        problems.append("unknown category: %r (want one of %s)"
                        % (entry["category"], sorted(CATEGORIES)))
    if entry["driver_axis"] not in ("X", "Y", "Z"):
        problems.append("driver_axis must be X/Y/Z, got %r" % entry["driver_axis"])
    if entry["driver_sign"] not in (1, -1, 1.0, -1.0):
        problems.append("driver_sign must be +1/-1, got %r" % entry["driver_sign"])
    stages = entry["stage_angles_deg"]
    if not isinstance(stages, list) or not stages \
            or any(not isinstance(s, (int, float)) for s in stages):
        problems.append("stage_angles_deg must be a non-empty list of numbers")
    elif list(stages) != sorted(stages) or len(set(stages)) != len(stages):
        problems.append("stage_angles_deg must be strictly increasing: %r" % (stages,))
    elif entry["stage_deg"] not in stages:
        problems.append("stage_deg %r is not in stage_angles_deg %r"
                        % (entry["stage_deg"], stages))
    if not (0.0 <= entry["strength_default"] <= 1.0):
        problems.append("strength_default must be 0..1, got %r"
                        % entry["strength_default"])
    if entry["keyed_start_deg"] < 0 or entry["keyed_start_deg"] >= min(stages or [1]):
        problems.append("keyed_start_deg %r must be >= 0 and below the first stage"
                        % entry["keyed_start_deg"])
    if problems:
        raise ValueError("; ".join(problems))


def validate_manifest(manifest):
    """Raise ValueError if the manifest is not a well-formed jcm/v1 document."""
    if manifest.get("schema") != SCHEMA:
        raise ValueError("schema must be %r, got %r"
                         % (SCHEMA, manifest.get("schema")))
    for field in ("model", "armature", "mesh", "entries"):
        if field not in manifest:
            raise ValueError("missing manifest field: %s" % field)
    names = [e.get("morph") for e in manifest["entries"]]
    if len(names) != len(set(names)):
        raise ValueError("duplicate morph names in manifest: %s"
                         % sorted(set(n for n in names if names.count(n) > 1)))
    for entry in manifest["entries"]:
        validate_entry(entry)


def load_manifest(path):
    """Read + validate a manifest file. Returns the dict."""
    with open(path, "r") as f:
        manifest = json.load(f)
    validate_manifest(manifest)
    return manifest


def save_manifest(manifest, path):
    """Validate + write a manifest file (creates parent dirs)."""
    validate_manifest(manifest)
    parent = os.path.dirname(os.path.abspath(path))
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(path, "w") as f:
        json.dump(manifest, f, indent=2)
        f.write("\n")
    return path


def add_entry(manifest, entry):
    """Validate one entry and append it (morph names must be unique)."""
    validate_entry(entry)
    if any(e["morph"] == entry["morph"] for e in manifest["entries"]):
        raise ValueError("morph %r already in manifest" % entry["morph"])
    manifest["entries"].append(entry)
    return entry
