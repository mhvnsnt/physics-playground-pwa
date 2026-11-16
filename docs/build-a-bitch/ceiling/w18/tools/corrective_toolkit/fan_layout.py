"""Fan-bone layout manifest — schema ``joints-fans/v1`` (Tool 3).

One entry per joint.  Every value in it is measured on the model it
belongs to: the joint centre (the child bone's rest head), the hinge axis
(the child bone's local X in mesh space), the fan-bone angles and rotation
fractions, the mixed-weight transition zone, and the cross-section areas
before/after bend (fans off vs fans on, measured in the same run).

Schema (``joints-fans/v1``)::

    {
      "schema": "joints-fans/v1",
      "model": "adri",
      "armature": "Adri Rig",
      "mesh": "Adri Mesh",
      "licence_note": "...",
      "entries": [
        {
          "joint": "knee",                    // preset name (knee/elbow/...)
          "parent_bone": "DEF-thigh.L.001",   // weight-parent: carries the
                                              // parent-side flesh (measured
                                              // by weights, NOT the bone
                                              // hierarchy — on Adri the
                                              // hierarchy lies)
          "child_bone": "DEF-shin.L",         // the bone whose rotation bends
                                              // the joint; the fan drivers
                                              // read its local ROT_X
          "hierarchy_parent": "DEF-thigh.L.001",
          "bend_axis": "X",
          "bend_sign": -1,                    // +1/-1: flexion direction
          "full_bend_deg": 120,               // acceptance bend angle
          "centre_mm": [140.88, 15.41, 502.36],   // measured joint centre
          "hinge_axis": [0.9754, 0.1574, 0.1547], // child local X, mesh space
          "limb_dir": [0.145, 0.0711, -0.9869],   // child local Y, mesh space
          "slice_offset_mm": 0.0,             // plane offset along limb_dir
          "fan_count": 5,
          "fan_bones": [
            {"name": "adri_fan_DEF-shin.L_000", "angle_deg": 0,
             "rotation_fraction": 0.0, "tail_length_mm": 61.7},
            ...
          ],
          "transition_zone": {
            "axial_min_mm": -112.1, "axial_max_mm": 50.8,
            "mixed_verts": 257
          },
          "cross_section": {
            "plane": "apex",          // slice plane that isolates the
                                      // joint's tube: apex (knee/elbow,
                                      // wrist flexion), parent (wrist
                                      // extension, 15 mm up the forearm),
                                      // child (thigh, +120 mm along it)
            "metric": "slice_polygon",  // primary metric, per joint:
                                      // knee/elbow = slice_polygon,
                                      // wrist flexion =
                                      //   ray_star_winsorised,
                                      // wrist extension = slice_polygon
                                      //   (parent plane),
                                      // thigh = ray_star (child plane)
            "rest_mm2": 15312.3,
            "bent_fans_off_mm2": 12110.5,
            "bent_fans_on_mm2": 14688.4,
            "bent_fans_on_pct_of_rest": 95.9,
            "bent_fans_off_pct_of_rest": 79.1,
            "ray_star_rest_mm2": 15223.7,   // cross-check (raw star)
            "ray_star_bent_fans_on_mm2": 14800.0,
            "ray_star_bent_fans_off_mm2": 11845.7,
            "ray_star_winsorised_rest_mm2": 15223.7,
            "ray_star_winsorised_bent_fans_on_mm2": 14800.0,
            "ray_star_winsorised_bent_fans_off_mm2": 11845.7,
            "polygon_rest_mm2": 15312.3,
            "polygon_bent_fans_on_mm2": 14688.4,
            "polygon_bent_fans_off_mm2": 12110.5,
            "polygon_closed": true,
            "directions": {}   // wrist only: per-angle (+/-60 deg) numbers
          }
        }
      ]
    }

Licence note: this schema and every value in it are our own measurements
on our own models.  The joints-fan *idea* (helper bones that spread a
joint's rotation across the joint volume so the cross-section keeps its
area) is public behaviour of the paid reference (Auto-Rig Pro, $50 Full /
$25 Lite, proprietary — methods reference only); the layout, the angles,
the fractions, and the numbers are ours.  Nothing paid was opened, copied,
or redistributed.
"""

import json
import os

SCHEMA = "joints-fans/v1"

REQUIRED_ENTRY_FIELDS = (
    "joint", "parent_bone", "child_bone", "bend_axis", "bend_sign",
    "full_bend_deg", "centre_mm", "hinge_axis", "limb_dir",
    "fan_bones", "transition_zone",
)


def new_manifest(model, armature, mesh, licence_note=""):
    """Return an empty joints-fans/v1 manifest dict."""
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
        problems.append("bend_sign must be +1/-1, got %r" % entry["bend_sign"])
    if not isinstance(entry["full_bend_deg"], (int, float)) \
            or entry["full_bend_deg"] <= 0:
        problems.append("full_bend_deg must be a positive number, got %r"
                        % entry["full_bend_deg"])
    if len(entry["centre_mm"]) != 3:
        problems.append("centre_mm must be [x, y, z] in mm, got %r"
                        % (entry["centre_mm"],))
    if len(entry["hinge_axis"]) != 3 or len(entry["limb_dir"]) != 3:
        problems.append("hinge_axis and limb_dir must be 3-vectors")
    fans = entry["fan_bones"]
    if not isinstance(fans, list) or not fans:
        problems.append("fan_bones must be a non-empty list")
    else:
        names = []
        for fan in fans:
            for f in ("name", "angle_deg", "rotation_fraction"):
                if f not in fan:
                    problems.append("fan_bone missing field: %s" % f)
            names.append(fan.get("name"))
            frac = fan.get("rotation_fraction")
            if frac is not None and not (0.0 <= frac <= 1.0):
                problems.append("rotation_fraction %r must be 0..1" % frac)
            ang = fan.get("angle_deg")
            frac_expected = (ang / 180.0) if isinstance(ang, (int, float)) \
                else None
            if frac is not None and frac_expected is not None \
                    and abs(frac - frac_expected) > 1e-6:
                problems.append(
                    "rotation_fraction %r must equal angle_deg/180 (%r) — "
                    "the fraction IS the angular position around the axis"
                    % (frac, frac_expected))
        if len(names) != len(set(names)):
            problems.append("duplicate fan bone names: %s"
                            % sorted(set(n for n in names
                                        if names.count(n) > 1)))
        angles = [f.get("angle_deg") for f in fans]
        if angles != sorted(angles):
            problems.append("fan_bones must be ordered by angle_deg: %r"
                            % (angles,))
    zone = entry["transition_zone"]
    for f in ("axial_min_mm", "axial_max_mm", "mixed_verts"):
        if f not in zone:
            problems.append("transition_zone missing field: %s" % f)
    if problems:
        raise ValueError("; ".join(problems))


def validate_manifest(manifest):
    """Raise ValueError if the manifest is not a well-formed joints-fans/v1."""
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
