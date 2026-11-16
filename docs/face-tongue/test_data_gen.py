#!/usr/bin/env python3
"""Generate recorded_52_test.json -- SYNTHETIC TEST DATA, not a real capture.

Own script, no real face data. 90 frames, in ark52.json order:
  frames  0-14: neutral (everything 0.0)
  frames 15-29: wide jaw open (jawOpen ramps 0.0 -> 0.95, then holds)
  frames 30-44: pucker (mouthPucker ramps 0.0 -> 0.90, jawOpen back to 0.0)
  frames 45-59: brow raise (browInnerUp + browOuterUpLeft/Right -> 0.85)
  frames 60-74: tongueOut ramp (tongueOut 0.0 -> 1.0)
  frames 75-89: neutral again (everything back to 0.0)

Every other blendshape stays at 0.0 throughout, so the test can prove each
group moves only when its segment runs, and that the tongue segment moves
tongueOut and nothing else. Values are plain linear ramps, rounded to
4 decimal places. Nothing here is a real person's face, and no tongue
shape, direction or curl is generated -- tongueOut is one number only.
"""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "recorded_52_test.json"

ARK52 = [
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
assert len(ARK52) == 52 and ARK52[51] == "tongueOut"


def ramp(start_frame, end_frame, frame, peak):
    """Linear 0->peak ramp across [start_frame, end_frame], then hold."""
    if frame < start_frame:
        return 0.0
    if frame >= end_frame:
        return peak
    span = end_frame - start_frame
    return round(peak * (frame - start_frame) / span, 4)


def frame_values(frame):
    values = {name: 0.0 for name in ARK52}
    if 15 <= frame <= 29:
        # Wide jaw open: ramp over 15-22, hold 23-29.
        values["jawOpen"] = ramp(15, 22, frame, 0.95)
    if 30 <= frame <= 44:
        # Pucker: ramp over 30-37, hold 38-44. Jaw is back to neutral.
        values["mouthPucker"] = ramp(30, 37, frame, 0.90)
    if 45 <= frame <= 59:
        # Brow raise: inner + both outer ups, ramp over 45-52, hold 53-59.
        values["browInnerUp"] = ramp(45, 52, frame, 0.85)
        values["browOuterUpLeft"] = ramp(45, 52, frame, 0.85)
        values["browOuterUpRight"] = ramp(45, 52, frame, 0.85)
    if 60 <= frame <= 74:
        # Tongue out: ramp over 60-69, hold at 1.0 for 70-74.
        values["tongueOut"] = ramp(60, 69, frame, 1.0)
    # Frames 0-14 and 75-89 stay all-zero by construction.
    return [values[name] for name in ARK52]


def main():
    frames = [{"frame": f, "values": frame_values(f)} for f in range(90)]
    doc = {
        "data_kind": "SYNTHETIC TEST DATA",
        "warning": (
            "SYNTHETIC TEST DATA ONLY. This file was made by test_data_gen.py. "
            "It is not a recording of a real person, not a phone capture, and "
            "not Live Link Face output. Its only job is to prove the receiver "
            "and mapper behave correctly on known inputs."),
        "source": "test_data_gen.py (own script, linear ramps)",
        "standard": "Apple ARKit 52 blendshapes, Live Link Face order (ark52.json)",
        "frame_count": 90,
        "segments": {
            "0-14": "neutral",
            "15-29": "wide jaw open (jawOpen to 0.95)",
            "30-44": "pucker (mouthPucker to 0.90)",
            "45-59": "brow raise (browInnerUp + browOuterUpLeft/Right to 0.85)",
            "60-74": "tongueOut ramp (tongueOut to 1.0)",
            "75-89": "neutral",
        },
        "blendshape_order": ARK52,
        "frames": frames,
    }
    OUT.write_text(json.dumps(doc, indent=2), encoding="utf-8")
    print(f"Wrote {OUT} ({len(frames)} frames, SYNTHETIC TEST DATA)")


if __name__ == "__main__":
    main()
