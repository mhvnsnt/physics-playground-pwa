"""Secondary-controller layout manifest — schema ``secondary-controllers/v1``
(Tool 2).

One entry per joint.  Every value in it is measured on the model it
belongs to: the joint centre (the child bone's rest head), the hinge axis
(the child bone's local X in mesh space), the controller stations and
rotation fractions, the measured DEF-section lengths the tails span, the
mixed-weight transition zone, and the cross-section comparison
(baseline vs corrective-keys vs controllers, measured in the same run).

Schema (``secondary-controllers/v1``)::

    {
      "schema": "secondary-controllers/v1",
      "model": "adri",
      "armature": "Adri Rig",
      "mesh": "Adri Mesh",
      "licence_note": "...",
      "entries": [
        {
          "joint": "knee",
          "parent_bone": "DEF-thigh.L.001",  // weight-parent (measured
                                              // by weights, NOT the bone
                                              // hierarchy — on Adri the
                                              // hierarchy lies)
          "child_bone": "DEF-shin.L",        // the bone whose rotation
                                              // bends the joint; the
                                              // controller drivers read
                                              // its local ROT_X
          "bend_axis": "X",
          "bend_sign": -1,
          "full_bend_deg": 120,
          "centre_mm": [140.88, 15.41, 502.36],
          "hinge_axis": [0.9754, 0.1574, 0.1547],
          "limb_dir": [0.145, 0.0711, -0.9869],
          "mode": "twist",          // twist | additive | bendy
          "controller_count": 4,
          "controllers": [
            {"name": "adri_twist_DEF-shin.L_020",
             "station_fraction": 0.2, "rotation_fraction": 0.2,
             "section": "parent", "tail_length_mm": 117.2,
             "tail_direction": "parent"},
            ...
          ],
          "transition_zone": {"axial_min_mm": ..., "axial_max_mm": ...,
                              "mixed_verts": 349},
          "weights_applied": true,   // false when the mixed zone is
          "weight_owner": "controllers",  // already owned (joints_fans)
          "cross_section": { ... }   // equivalence comparison, per joint
        }
      ]
    }

Licence note: this schema and every value in it are our own measurements
on our own models.  The secondary-controller *idea* (extra controller
bones for fine pose sculpting, with Twist / Additive / Bendy-Bones
deformation modes) is public behaviour of the paid reference (Auto-Rig
Pro, $50 Full / $25 Lite, proprietary — methods reference only); the
layout, the stations, the fractions, and the numbers are ours.  Nothing
paid was opened, copied, or redistributed.
"""

import json
import os

SCHEMA = "secondary-controllers/v1"

MODES = ("twist", "additive", "bendy")

REQUIRED_ENTRY_FIELDS = (
    "joint", "parent_bone", "child_bone", "bend_axis", "bend_sign",
    "full_bend_deg", "centre_mm", "hinge_axis", "limb_dir",
    "mode", "controllers", "transition_zone",
)


def new_manifest(model, armature, mesh, licence_note=""):
    """Return an empty secondary-controllers/v1 manifest dict."""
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
    if entry["bend_axis"] not in ("X", "Y", "Z"):
        problems.append("bend_axis must be X/Y/Z, got %r"
                        % entry["bend_axis"])
    if entry["bend_sign"] not in (1, -1, 1.0, -1.0):
        problems.append("bend_sign must be +1/-1, got %r"
                        % entry["bend_sign"])
    if not isinstance(entry["full_bend_deg"], (int, float)) \
            or entry["full_bend_deg"] <= 0:
        problems.append("full_bend_deg must be a positive number, got %r"
                        % entry["full_bend_deg"])
    if entry["mode"] not in MODES:
        problems.append("mode must be one of %s, got %r"
                        % (MODES, entry["mode"]))
    if len(entry["centre_mm"]) != 3:
        problems.append("centre_mm must be [x, y, z] in mm, got %r"
                        % (entry["centre_mm"],))
    if len(entry["hinge_axis"]) != 3 or len(entry["limb_dir"]) != 3:
        problems.append("hinge_axis and limb_dir must be 3-vectors")
    ctrls = entry["controllers"]
    if not isinstance(ctrls, list) or not ctrls:
        problems.append("controllers must be a non-empty list")
    else:
        names = []
        for ctrl in ctrls:
            for f in ("name", "station_fraction", "rotation_fraction",
                      "section", "tail_length_mm"):
                if f not in ctrl:
                    problems.append("controller missing field: %s" % f)
            names.append(ctrl.get("name"))
            frac = ctrl.get("rotation_fraction")
            station = ctrl.get("station_fraction")
            if frac is not None and not (0.0 < frac < 1.0):
                problems.append("rotation_fraction %r must be strictly "
                                "between 0 and 1 (endpoints are the DEF "
                                "bones themselves)" % frac)
            if frac is not None and station is not None \
                    and abs(frac - station) > 1e-6:
                problems.append(
                    "rotation_fraction %r must equal station_fraction "
                    "(%r) — the fraction IS the station's position in "
                    "the transition" % (frac, station))
            if ctrl.get("section") not in ("parent", "child"):
                problems.append("section must be 'parent'/'child', got %r"
                                % ctrl.get("section"))
        if len(names) != len(set(names)):
            problems.append("duplicate controller bone names: %s"
                            % sorted(set(n for n in names
                                        if names.count(n) > 1)))
        stations = [c.get("station_fraction") for c in ctrls]
        if stations != sorted(stations):
            problems.append("controllers must be ordered by "
                            "station_fraction: %r" % (stations,))
    zone = entry["transition_zone"]
    for f in ("axial_min_mm", "axial_max_mm", "mixed_verts"):
        if f not in zone:
            problems.append("transition_zone missing field: %s" % f)
    if problems:
        raise ValueError("; ".join(problems))


def validate_manifest(manifest):
    """Raise ValueError if the manifest is not a well-formed
    secondary-controllers/v1."""
    if manifest.get("schema") != SCHEMA:
        raise ValueError("schema must be %r, got %r"
                         % (SCHEMA, manifest.get("schema")))
    for field in ("model", "armature", "mesh", "entries"):
        if field not in manifest:
            raise ValueError("missing manifest field: %s" % field)
    joints = [e.get("joint") for e in manifest["entries"]]
    if len(joints) != len(set(joints)):
        raise ValueError("duplicate joints in manifest: %s"
                         % sorted(set(j for j in joints
                                     if joints.count(j) > 1)))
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
    """Validate one entry and append it (joints must be unique)."""
    validate_entry(entry)
    if any(e["joint"] == entry["joint"] for e in manifest["entries"]):
        raise ValueError("joint %r already in manifest" % entry["joint"])
    manifest["entries"].append(entry)
    return entry
