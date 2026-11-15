#!/usr/bin/env python3
"""Live Link Face receiver / mapper -- staged, recorded-data version.

Private Physique Lab piece. Own code only: no Apple, Epic, Rokoko or other
commercial code is copied here. The ARKit 52 names are the public standard
vocabulary (see ark52.json); this file only reads values in that order and
maps them onto generic face controls.

Inputs supported
----------------
1. UDP-style packets (bytes):
   - Raw form: exactly 52 little-endian float32 values (208 bytes), in
     ark52.json order. Extra trailing bytes are ignored only if the first
     208 bytes parse; anything shorter is an error.
   - JSON form: UTF-8 JSON bytes, either
       {"frame": <int>, "blendshapes": [<52 floats>]}
       {"frame": <int>, "values": [<52 floats>]}
       {"frame": <int>, "blendshapes": {"jawOpen": 0.5, ...}} (by name)
2. Recorded files (see read_recorded_file):
   - JSON: {"frames": [{"frame": n, "values": [...]}, ...]} or a list of
     such frame dicts, or {"frames": [{"frame": n, "blendshapes": {...}}]}
   - CSV: a header row with `frame` plus either the 52 ARKit names, or
     52 positional value columns in ark52.json order.

Validation
----------
- Every frame must carry exactly 52 values.
- Every value must be a finite number in [0.0, 1.0]. Out-of-range values
  are reported as errors, never silently rewritten by the validator.
- Frame numbers, when present, must not go backwards (strictly increasing
  for a clean pass; a duplicate frame is reported as an error).
- The mapper itself clamps to [0.0, 1.0] defensively AFTER validation has
  reported, so a downstream rig can never receive an out-of-range weight.

TONGUE NOTE -- READ THIS
------------------------
tongueOut maps ONLY to tongue extension amount: how far the tongue is
stuck out, 0.0 = not out, 1.0 = fully out. It gives out-vs-not only.
It NEVER gives tongue shape, direction, curl, tip-vs-base, sideways
movement, or contact. This mapper therefore exposes exactly one tongue
control, `tongue.extension`, and deliberately has NO tongue shape,
direction or curl controls. Do not synthesize shape data from tongueOut.

Live-phone status: NOT tested against a real phone here. See LIMITS.md.
This receiver is staged and tested with recorded data only.
"""

import csv
import json
import math
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ARK52_PATH = HERE / "ark52.json"

# Canonical order, kept in sync with ark52.json. Loaded from the JSON file
# at import when it exists; the copy below is the fallback so the module
# still works standalone.
_FALLBACK_ORDER = [
    "eyeBlinkLeft", "eyeLookDownLeft", "eyeLookInLeft", "eyeLookOutLeft",
    "eyeLookUpLeft", "eyeSquintLeft", "eyeWideLeft",
    "eyeBlinkRight", "eyeLookDownRight", "eyeLookInRight", "eyeLookOutRight",
    "eyeLookUpRight", "eyeSquintRight", "eyeWideRight",
    "jawForward", "jawLeft", "jawRight", "jawOpen",
    "mouthClose", "mouthFunnel", "mouthPucker", "mouthLeft", "mouthRight",
    "mouthSmileLeft", "mouthSmileRight", "mouthFrownLeft", "mouthFrownRight",
    "mouthDimpleLeft", "mouthDimpleRight", "mouthStretchLeft",
    "mouthStretchRight", "mouthRollLower", "mouthRollUpper",
    "mouthShrugLower", "mouthShrugUpper", "mouthPressLeft", "mouthPressRight",
    "mouthLowerDownLeft", "mouthLowerDownRight",
    "mouthUpperUpLeft", "mouthUpperUpRight",
    "browDownLeft", "browDownRight", "browInnerUp",
    "browOuterUpLeft", "browOuterUpRight",
    "cheekPuff", "cheekSquintLeft", "cheekSquintRight",
    "noseSneerLeft", "noseSneerRight",
    "tongueOut",
]


def load_ark52_order(path=ARK52_PATH):
    """Return the 52 names in order from ark52.json, or the fallback."""
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        names = [e["name"] for e in sorted(data["blendshapes"],
                                           key=lambda e: e["index"])]
        if len(names) == 52 and names[51] == "tongueOut":
            return names
    except Exception:
        pass
    return list(_FALLBACK_ORDER)


ARK52 = load_ark52_order()

# ---------------------------------------------------------------------------
# Mapping table: ARKit name -> generic control name.
# Generic controls are grouped: jaw, mouth, brows, eyes, cheeks, nose, tongue.
# The generic name keeps the ARKit movement word where it already says what
# it does in plain terms, so a Blender shape key or Three.js morph with a
# matching name can be driven 1:1. No value is renamed into something it
# does not mean, and tongueOut is mapped to one control only.
# ---------------------------------------------------------------------------
ARKIT_TO_GENERIC = {
    # eyes
    "eyeBlinkLeft": "eyes.blinkLeft",
    "eyeLookDownLeft": "eyes.lookDownLeft",
    "eyeLookInLeft": "eyes.lookInLeft",
    "eyeLookOutLeft": "eyes.lookOutLeft",
    "eyeLookUpLeft": "eyes.lookUpLeft",
    "eyeSquintLeft": "eyes.squintLeft",
    "eyeWideLeft": "eyes.wideLeft",
    "eyeBlinkRight": "eyes.blinkRight",
    "eyeLookDownRight": "eyes.lookDownRight",
    "eyeLookInRight": "eyes.lookInRight",
    "eyeLookOutRight": "eyes.lookOutRight",
    "eyeLookUpRight": "eyes.lookUpRight",
    "eyeSquintRight": "eyes.squintRight",
    "eyeWideRight": "eyes.wideRight",
    # jaw
    "jawForward": "jaw.forward",
    "jawLeft": "jaw.left",
    "jawRight": "jaw.right",
    "jawOpen": "jaw.open",
    # mouth
    "mouthClose": "mouth.close",
    "mouthFunnel": "mouth.funnel",
    "mouthPucker": "mouth.pucker",
    "mouthLeft": "mouth.left",
    "mouthRight": "mouth.right",
    "mouthSmileLeft": "mouth.smileLeft",
    "mouthSmileRight": "mouth.smileRight",
    "mouthFrownLeft": "mouth.frownLeft",
    "mouthFrownRight": "mouth.frownRight",
    "mouthDimpleLeft": "mouth.dimpleLeft",
    "mouthDimpleRight": "mouth.dimpleRight",
    "mouthStretchLeft": "mouth.stretchLeft",
    "mouthStretchRight": "mouth.stretchRight",
    "mouthRollLower": "mouth.rollLower",
    "mouthRollUpper": "mouth.rollUpper",
    "mouthShrugLower": "mouth.shrugLower",
    "mouthShrugUpper": "mouth.shrugUpper",
    "mouthPressLeft": "mouth.pressLeft",
    "mouthPressRight": "mouth.pressRight",
    "mouthLowerDownLeft": "mouth.lowerDownLeft",
    "mouthLowerDownRight": "mouth.lowerDownRight",
    "mouthUpperUpLeft": "mouth.upperUpLeft",
    "mouthUpperUpRight": "mouth.upperUpRight",
    # brows
    "browDownLeft": "brows.downLeft",
    "browDownRight": "brows.downRight",
    "browInnerUp": "brows.innerUp",
    "browOuterUpLeft": "brows.outerUpLeft",
    "browOuterUpRight": "brows.outerUpRight",
    # cheeks
    "cheekPuff": "cheeks.puff",
    "cheekSquintLeft": "cheeks.squintLeft",
    "cheekSquintRight": "cheeks.squintRight",
    # nose
    "noseSneerLeft": "nose.sneerLeft",
    "noseSneerRight": "nose.sneerRight",
    # tongue -- extension amount ONLY. No shape / direction / curl control
    # exists in this table, on purpose.
    "tongueOut": "tongue.extension",
}

GENERIC_GROUPS = ["jaw", "mouth", "brows", "eyes", "cheeks", "nose", "tongue"]


def clamp01(value):
    return min(1.0, max(0.0, float(value)))


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------

def validate_values(values):
    """Return a list of error strings for one frame's 52 values (empty = ok)."""
    errors = []
    if values is None:
        return ["missing values"]
    if len(values) != 52:
        errors.append(f"expected 52 values, got {len(values)}")
        return errors
    for i, v in enumerate(values):
        name = ARK52[i] if i < len(ARK52) else f"index {i}"
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            errors.append(f"{name}: not a number ({v!r})")
        elif not math.isfinite(float(v)):
            errors.append(f"{name}: not finite ({v!r})")
        elif float(v) < 0.0 or float(v) > 1.0:
            errors.append(f"{name}: out of range [0.0, 1.0] ({v!r})")
    return errors


def validate_frame_order(frames):
    """frames: list of frame numbers (or None). Return error strings."""
    errors = []
    prev = None
    for pos, num in enumerate(frames):
        if num is None:
            continue
        if prev is not None and num <= prev:
            errors.append(
                f"frame order: frame {num} at position {pos} does not "
                f"follow previous frame {prev} (must strictly increase)")
        prev = num
    return errors


# ---------------------------------------------------------------------------
# Mapping
# ---------------------------------------------------------------------------

def map_frame(values):
    """Map 52 ARKit values (list, in ark52.json order) to generic controls.

    Returns a dict grouped by face area:
      {"jaw": {...}, "mouth": {...}, "brows": {...}, "eyes": {...},
       "cheeks": {...}, "nose": {...}, "tongue": {"extension": ...}}
    Values are clamped to [0.0, 1.0] here, after validation has reported.
    """
    if len(values) != 52:
        raise ValueError(f"map_frame needs 52 values, got {len(values)}")
    grouped = {g: {} for g in GENERIC_GROUPS}
    for name, value in zip(ARK52, values):
        generic = ARKIT_TO_GENERIC[name]
        group, control = generic.split(".", 1)
        grouped[group][control] = clamp01(value)
    return grouped


def map_named_frame(named):
    """Map a dict of {ARKit name: value} to generic controls."""
    values = []
    missing = [n for n in ARK52 if n not in named]
    if missing:
        raise ValueError(f"missing blendshapes: {missing}")
    for name in ARK52:
        values.append(named[name])
    return map_frame(values)


def flatten_controls(grouped):
    """Flatten grouped controls to {generic_name: value}."""
    out = {}
    for group, controls in grouped.items():
        for control, value in controls.items():
            out[f"{group}.{control}"] = value
    return out


# ---------------------------------------------------------------------------
# Packet parsing (UDP-style)
# ---------------------------------------------------------------------------

def parse_packet_bytes(data):
    """Parse one UDP-style packet (bytes) -> (frame_number_or_None, values).

    Supports the raw 52 x float32 little-endian form and the JSON form
    described in the module docstring. Raises ValueError on bad input.
    This is the staged form: it has NOT been verified against a real
    iPhone Live Link Face packet header/timecode yet (see LIMITS.md).
    """
    if not isinstance(data, (bytes, bytearray)):
        raise ValueError("packet must be bytes")
    data = bytes(data)
    # JSON form: starts with '{'
    stripped = data.lstrip()
    if stripped.startswith(b"{"):
        try:
            obj = json.loads(data.decode("utf-8"))
        except Exception as exc:
            raise ValueError(f"packet JSON did not parse: {exc}") from exc
        return parse_frame_dict(obj)
    # Raw form: 52 float32 little-endian = 208 bytes.
    if len(data) < 208:
        raise ValueError(
            f"raw packet too short: {len(data)} bytes, need at least 208 "
            "(52 x float32)")
    values = list(struct.unpack_from("<52f", data, 0))
    return None, values


def parse_frame_dict(obj):
    """Parse a frame dict -> (frame_number_or_None, values list).

    Accepted shapes:
      {"frame": n, "blendshapes": [52 floats]}
      {"frame": n, "values": [52 floats]}
      {"frame": n, "blendshapes": {"jawOpen": 0.5, ...}}
      {"blendshapes": [...]} (no frame number)
    """
    if not isinstance(obj, dict):
        raise ValueError("frame must be a JSON object")
    frame = obj.get("frame")
    if frame is not None and not isinstance(frame, int):
        raise ValueError(f"frame number must be an int, got {frame!r}")
    payload = obj.get("blendshapes", obj.get("values"))
    if payload is None:
        raise ValueError("frame has neither 'blendshapes' nor 'values'")
    if isinstance(payload, dict):
        named = payload
        values = []
        missing = [n for n in ARK52 if n not in named]
        if missing:
            raise ValueError(f"missing blendshapes: {missing}")
        values = [named[n] for n in ARK52]
        return frame, values
    if isinstance(payload, list):
        return frame, list(payload)
    raise ValueError("'blendshapes'/'values' must be a list or a name dict")


# ---------------------------------------------------------------------------
# Recorded-file reading
# ---------------------------------------------------------------------------

def read_recorded_file(path):
    """Read a recorded JSON or CSV file -> list of (frame, values).

    JSON shapes accepted: {"frames": [...]}, a bare list of frame dicts,
    or {"data": {"frames": [...]}}. CSV: header with `frame` plus either
    the 52 ARKit names or 52 positional columns in ark52.json order.
    """
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix == ".json":
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            frames = data.get("frames")
            if frames is None and isinstance(data.get("data"), dict):
                frames = data["data"].get("frames")
            if frames is None:
                raise ValueError("JSON file has no 'frames' list")
        elif isinstance(data, list):
            frames = data
        else:
            raise ValueError("JSON file must be an object or a list")
        out = []
        for entry in frames:
            frame, values = parse_frame_dict(entry)
            out.append((frame, values))
        return out
    if suffix == ".csv":
        out = []
        with path.open(newline="", encoding="utf-8") as fh:
            reader = csv.DictReader(fh)
            if reader.fieldnames is None:
                raise ValueError("CSV file has no header row")
            has_names = all(n in reader.fieldnames for n in ARK52)
            value_cols = [c for c in reader.fieldnames if c != "frame"]
            for row in reader:
                frame = None
                if "frame" in reader.fieldnames and row.get("frame") not in (None, ""):
                    frame = int(row["frame"])
                if has_names:
                    values = [float(row[n]) for n in ARK52]
                else:
                    if len(value_cols) != 52:
                        raise ValueError(
                            "CSV must have the 52 ARKit names as headers, "
                            f"or 52 positional value columns; got {len(value_cols)}")
                    values = [float(row[c]) for c in value_cols]
                out.append((frame, values))
        return out
    raise ValueError(f"unsupported recorded-file type: {suffix} (use .json/.csv)")


def validate_recording(frames):
    """Validate a whole recording: list of (frame, values).

    Returns (errors, warnings). Errors cover wrong counts, out-of-range
    values and bad frame order. Warnings cover missing frame numbers.
    """
    errors = []
    warnings = []
    frame_numbers = []
    for pos, (frame, values) in enumerate(frames):
        if frame is None:
            warnings.append(f"position {pos}: no frame number, order unchecked")
        frame_numbers.append(frame)
        for err in validate_values(values):
            errors.append(f"position {pos} (frame {frame}): {err}")
    errors.extend(validate_frame_order(frame_numbers))
    return errors, warnings


if __name__ == "__main__":
    # Tiny self-check: neutral frame maps to all zeros, tongue included.
    grouped = map_frame([0.0] * 52)
    assert grouped["tongue"] == {"extension": 0.0}
    assert len(flatten_controls(grouped)) == 52
    print("livelink_receiver self-check OK: 52 controls, tongue.extension only")
    print("Usage: import this module, or run test_receiver.py on recorded data.")
    sys.exit(0)
