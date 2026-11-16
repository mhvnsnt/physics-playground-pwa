#!/usr/bin/env python3
"""Generate facs_tables.json from the AU definitions below plus the measured
143 model mappings (adri_mapping.json, qhala_mapping.json). Run from anywhere:
  python3 build_tables.py
Output: facs_tables.json next to this script.
AU definitions follow Ekman & Friesen FACS (2002). Intensity letters are the
standard FACS scale: A trace, B slight, C marked/pronounced, D severe,
E maximum. The 0-1 to letter bands in facs_map.py are a working convention
documented there, not Ekman-certified thresholds.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ANIM = os.path.expanduser("~/workspace/video-mocap/video143/animation")

# (number, name, region, description, blendshape sources, confidence)
# sources: list of (channel, weight) combined by max unless noted.
# confidence: direct | partial | unobserved | sequence (needs multi-frame)
AUS = [
    (1, "Inner Brow Raiser", "upper", "Inner brow corners lift; forehead wrinkles centre.",
     [("browInnerUp", 1.0)], "direct"),
    (2, "Outer Brow Raiser", "upper", "Outer brow corners lift.",
     [("browOuterUpLeft", 1.0), ("browOuterUpRight", 1.0)], "direct"),
    (4, "Brow Lowerer", "upper", "Brows lower and draw together (corrugator).",
     [("browDownLeft", 1.0), ("browDownRight", 1.0)], "direct"),
    (5, "Upper Lid Raiser", "upper", "Upper eyelid raises, more sclera shows.",
     [("eyeWideLeft", 1.0), ("eyeWideRight", 1.0)], "partial"),
    (6, "Cheek Raiser", "upper", "Cheek lifts, eye corners crinkle (Duchenne marker).",
     [("cheekSquintLeft", 1.0), ("cheekSquintRight", 1.0)], "partial"),
    (7, "Lid Tightener", "upper", "Eyelids tighten, eye aperture narrows.",
     [("eyeSquintLeft", 1.0), ("eyeSquintRight", 1.0)], "direct"),
    (8, "Lips Toward Each Other", "lower", "Lips move toward each other without pressing.",
     [("mouthClose", 1.0)], "partial"),
    (9, "Nose Wrinkler", "lower", "Nose bridge wrinkles, nostrils flare.",
     [("noseSneerLeft", 1.0), ("noseSneerRight", 1.0)], "direct"),
    (10, "Upper Lip Raiser", "lower", "Upper lip lifts, upper teeth/gum show.",
     [("mouthUpperUpLeft", 1.0), ("mouthUpperUpRight", 1.0)], "direct"),
    (11, "Nasolabial Deepener", "lower", "Nasolabial furrow deepens.",
     [("noseSneerLeft", 1.0), ("noseSneerRight", 1.0)], "partial"),
    (12, "Lip Corner Puller", "lower", "Lip corners pull up and out (smile).",
     [("mouthSmileLeft", 1.0), ("mouthSmileRight", 1.0)], "direct"),
    (13, "Sharp Lip Puller", "lower", "Lip corners pull sharply up/back.",
     [], "unobserved"),
    (14, "Dimpler", "lower", "Dimples form at lip corners.",
     [("mouthDimpleLeft", 1.0), ("mouthDimpleRight", 1.0)], "direct"),
    (15, "Lip Corner Depressor", "lower", "Lip corners pull down (frown).",
     [("mouthFrownLeft", 1.0), ("mouthFrownRight", 1.0)], "direct"),
    (16, "Lower Lip Depressor", "lower", "Lower lip pulls down.",
     [("mouthLowerDownLeft", 1.0), ("mouthLowerDownRight", 1.0)], "direct"),
    (17, "Chin Raiser", "lower", "Chin boss pushes up, lower lip pushes up.",
     [("mouthShrugLower", 1.0)], "partial"),
    (18, "Lip Puckerer", "lower", "Lips pucker forward.",
     [("mouthPucker", 1.0)], "direct"),
    (19, "Tongue Show", "lower", "Tongue protrudes past the lips. NOT a blendshape AU: "
     "ARKit tongueOut is an out-vs-not proxy (1 channel, no shape/direction/curl); "
     "tongue shape comes from tongue bones only.",
     [("tongueOut", 1.0)], "partial"),
    (20, "Lip Stretcher", "lower", "Lips stretch horizontally.",
     [("mouthStretchLeft", 1.0), ("mouthStretchRight", 1.0)], "direct"),
    (21, "Neck Tightener", "lower", "Neck (platysma) tightens. No face channel.",
     [], "unobserved"),
    (22, "Lip Funneler", "lower", "Lips funnel forward into a tube.",
     [("mouthFunnel", 1.0)], "direct"),
    (23, "Lip Tightener", "lower", "Lips tighten. Shares the mouthPress channel with AU24; "
     "the 52-set cannot separate tighten from press.",
     [("mouthPressLeft", 1.0), ("mouthPressRight", 1.0)], "partial"),
    (24, "Lip Pressor", "lower", "Lips press together. Shares mouthPress with AU23.",
     [("mouthPressLeft", 1.0), ("mouthPressRight", 1.0)], "direct"),
    (25, "Lips Part", "lower", "Lips separate without jaw drop. Magnitude-split "
     "from jawOpen with AU26/AU27 (see notes in facs_map.py).",
     [("jawOpen", 1.0)], "partial"),
    (26, "Jaw Drop", "lower", "Jaw drops open (relaxed masseter).",
     [("jawOpen", 1.0)], "partial"),
    (27, "Mouth Stretch", "lower", "Mouth stretches wide open.",
     [("jawOpen", 1.0)], "partial"),
    (28, "Lip Suck", "lower", "Lips suck inward over teeth.",
     [("mouthRollLower", 1.0), ("mouthRollUpper", 1.0)], "partial"),
    (29, "Jaw Thrust", "lower", "Jaw thrusts forward.",
     [("jawForward", 1.0)], "direct"),
    (30, "Jaw Sideways", "lower", "Jaw moves sideways.",
     [("jawLeft", 1.0), ("jawRight", 1.0)], "direct"),
    (31, "Jaw Clencher", "lower", "Jaw clenches. No channel in the 52-set.",
     [], "unobserved"),
    (32, "Lip Bite", "lower", "Lip bitten. No channel in the 52-set.",
     [], "unobserved"),
    (33, "Cheek Blow", "lower", "Cheek blows out. Shares cheekPuff with AU34.",
     [("cheekPuff", 1.0)], "partial"),
    (34, "Cheek Puff", "lower", "Cheek puffs out.",
     [("cheekPuff", 1.0)], "direct"),
    (35, "Cheek Suck", "lower", "Cheek sucks in. No channel in the 52-set.",
     [], "unobserved"),
    (36, "Tongue Bulge", "lower", "Tongue bulges in the cheek. No channel; tongueOut "
     "does NOT encode bulge.",
     [], "unobserved"),
    (37, "Lip Wipe", "lower", "Tongue wipes the lips. No channel.",
     [], "unobserved"),
    (38, "Nostril Dilator", "lower", "Nostrils dilate. No channel.",
     [], "unobserved"),
    (39, "Nostril Compressor", "lower", "Nostrils compress. No channel.",
     [], "unobserved"),
    (41, "Lid Droop", "upper", "Upper lid droops. No channel (blink/wide are not droop).",
     [], "unobserved"),
    (42, "Slit", "upper", "Eyes narrow to a slit. No channel.",
     [], "unobserved"),
    (43, "Eyes Closed", "upper", "Eyes held closed. Single-frame blink values cannot "
     "separate AU43 from AU45; AU43 needs sustained closure over frames.",
     [("eyeBlinkLeft", 1.0), ("eyeBlinkRight", 1.0)], "sequence"),
    (44, "Squint", "upper", "Eyes squint. Covered by eyeSquint in practice but "
     "FACS AU44 is a distinct squint action; recorded as eyeSquint-derived.",
     [("eyeSquintLeft", 1.0), ("eyeSquintRight", 1.0)], "partial"),
    (45, "Blink", "upper", "Eyelids close and reopen briefly.",
     [("eyeBlinkLeft", 1.0), ("eyeBlinkRight", 1.0)], "direct"),
    (46, "Wink", "upper", "One eye closes while the other stays open.",
     [("eyeBlinkLeft", 1.0), ("eyeBlinkRight", 1.0)], "direct"),
]

GAZE = [
    ("G61", "Eyes Left", "Gaze code, NOT an AU: eyes turn left.",
     [("eyeLookOutLeft", 1.0), ("eyeLookInRight", 1.0)]),
    ("G62", "Eyes Right", "Gaze code, NOT an AU: eyes turn right.",
     [("eyeLookInLeft", 1.0), ("eyeLookOutRight", 1.0)]),
    ("G63", "Eyes Up", "Gaze code, NOT an AU: eyes turn up.",
     [("eyeLookUpLeft", 1.0), ("eyeLookUpRight", 1.0)]),
    ("G64", "Eyes Down", "Gaze code, NOT an AU: eyes turn down.",
     [("eyeLookDownLeft", 1.0), ("eyeLookDownRight", 1.0)]),
]

HEAD = [
    ("H51", "Head Turn Left"), ("H52", "Head Turn Right"),
    ("H53", "Head Up"), ("H54", "Head Down"),
    ("H55", "Head Tilt Left"), ("H56", "Head Tilt Right"),
    ("H57", "Head Forward"), ("H58", "Head Back"),
    ("H59", "Head Shake"), ("H60", "Head Nod"),
]

ARKIT_52 = ["eyeBlinkLeft", "eyeBlinkRight", "eyeLookDownLeft", "eyeLookDownRight",
    "eyeLookInLeft", "eyeLookInRight", "eyeLookOutLeft", "eyeLookOutRight",
    "eyeLookUpLeft", "eyeLookUpRight", "eyeSquintLeft", "eyeSquintRight",
    "eyeWideLeft", "eyeWideRight", "jawForward", "jawLeft", "jawOpen", "jawRight",
    "mouthClose", "mouthDimpleLeft", "mouthDimpleRight", "mouthFrownLeft",
    "mouthFrownRight", "mouthFunnel", "mouthLeft", "mouthLowerDownLeft",
    "mouthLowerDownRight", "mouthPressLeft", "mouthPressRight", "mouthPucker",
    "mouthRight", "mouthRollLower", "mouthRollUpper", "mouthShrugLower",
    "mouthShrugUpper", "mouthSmileLeft", "mouthSmileRight", "mouthStretchLeft",
    "mouthStretchRight", "mouthUpperUpLeft", "mouthUpperUpRight",
    "noseSneerLeft", "noseSneerRight", "cheekPuff", "cheekSquintLeft",
    "cheekSquintRight", "browDownLeft", "browDownRight", "browInnerUp",
    "browOuterUpLeft", "browOuterUpRight", "tongueOut"]

MEDIAPIPE_52 = [c for c in [
    "_neutral", "browDownLeft", "browDownRight", "browInnerUp", "browOuterUpLeft",
    "browOuterUpRight", "cheekPuff", "cheekSquintLeft", "cheekSquintRight",
    "eyeBlinkLeft", "eyeBlinkRight", "eyeLookDownLeft", "eyeLookDownRight",
    "eyeLookInLeft", "eyeLookInRight", "eyeLookOutLeft", "eyeLookOutRight",
    "eyeLookUpLeft", "eyeLookUpRight", "eyeSquintLeft", "eyeSquintRight",
    "eyeWideLeft", "eyeWideRight", "jawForward", "jawLeft", "jawOpen", "jawRight",
    "mouthClose", "mouthDimpleLeft", "mouthDimpleRight", "mouthFrownLeft",
    "mouthFrownRight", "mouthFunnel", "mouthLeft", "mouthLowerDownLeft",
    "mouthLowerDownRight", "mouthPressLeft", "mouthPressRight", "mouthPucker",
    "mouthRight", "mouthRollLower", "mouthRollUpper", "mouthShrugLower",
    "mouthShrugUpper", "mouthSmileLeft", "mouthSmileRight", "mouthStretchLeft",
    "mouthStretchRight", "mouthUpperUpLeft", "mouthUpperUpRight",
    "noseSneerLeft", "noseSneerRight"]]


def load_json(name):
    p = os.path.join(ANIM, name)
    if os.path.exists(p):
        with open(p) as f:
            return json.load(f)
    return None


def main():
    aus = {}
    for num, name, region, desc, sources, conf in AUS:
        aus["AU%d" % num] = {
            "number": num, "name": name, "region": region,
            "description": desc,
            "blendshape_sources": [{"channel": c, "weight": w} for c, w in sources],
            "confidence_from_blendshapes": conf,
        }
    gaze = {code: {"name": name, "description": desc,
                   "blendshape_sources": [{"channel": c, "weight": w} for c, w in src]}
            for code, name, desc, src in GAZE}
    tables = {
        "version": "1.0",
        "source_note": "AU definitions: Ekman & Friesen FACS (2002). Blendshape names: "
        "ARKit 52 / MediaPipe Face Landmarker. AU3 and AU40 have no AU assigned in FACS.",
        "unassigned_numbers": [3, 40],
        "intensity_scale": {"A": "trace (0, 0.2]", "B": "slight (0.2, 0.4]",
                           "C": "marked/pronounced (0.4, 0.6]", "D": "severe (0.6, 0.8]",
                           "E": "maximum (0.8, 1.0]",
                           "note": "Bands are a working convention for 0-1 blendshape values, "
                           "not Ekman-certified thresholds. 0 = absent."},
        "aus": aus,
        "gaze_codes": gaze,
        "head_codes": [{"code": c, "name": n,
                        "source": "head pose only; NOT observable from blendshapes"}
                       for c, n in HEAD],
        "arkit_52": ARKIT_52,
        "mediapipe_52_installed_tracker": MEDIAPIPE_52,
        "arkit_vs_mediapipe": {
            "shared": "51 channels share identical names in ARKit and in our installed "
            "MediaPipe tracker output.",
            "arkit_only": ["tongueOut"],
            "mediapipe_tracker_only": ["_neutral (always 0.0 in video 143; a neutral "
            "placeholder, not a movement)"],
            "version_note": "Current MediaPipe Face Landmarker docs list tongueOut among "
            "its 52 categories. OUR installed tracker version outputs _neutral "
            "instead and has NO tongue column — verified on video 143 and every "
            "tracked video since. Never claim tongueOut from our tracker CSVs. "
            "ARKit's full specification is 61 values (52 blendshapes + 9 head/eye "
            "rotation values); the 9 rotations are transforms, not blendshapes.",
        },
        "tracker_csv_observability": {
            "observable_direct": ["AU1", "AU2", "AU4", "AU7", "AU9", "AU10", "AU12",
                "AU14", "AU15", "AU16", "AU18", "AU20", "AU22", "AU24", "AU29",
                "AU30", "AU34", "AU45", "AU46", "G61", "G62", "G63", "G64"],
            "observable_partial": ["AU5", "AU6", "AU8", "AU11", "AU17", "AU23",
                "AU25", "AU26", "AU27", "AU28", "AU33", "AU44"],
            "observable_sequence_only": ["AU43"],
            "not_observable": ["AU13", "AU19", "AU21", "AU31", "AU32", "AU35",
                "AU36", "AU37", "AU38", "AU39", "AU41", "AU42"],
            "notes": [
                "AU19 tongue show is NOT observable from our tracker (no tongue "
                "column). ARKit tongueOut is an out-vs-not proxy only.",
                "AU25/26/27 share jawOpen and are separated by magnitude only "
                "(see facs_map.py); they are not three independent measurements.",
                "AU23 and AU24 share mouthPress and cannot be separated in the 52-set.",
                "AU33 and AU34 share cheekPuff and cannot be separated in the 52-set.",
                "Eye rolls in video 143 are G61-G64 gaze codes, NOT AUs.",
                "Head codes H51-H60 need head pose; the 143 clip is face-only "
                "and carries no head pose.",
            ],
        },
        "adri_channel_to_keys": load_json("adri_mapping.json"),
        "qhala_channel_to_keys": load_json("qhala_mapping.json"),
        "kiriko_bone_formulas": {
            "note": "Calibrated approximations from apply_face_bones.py (143 job); "
            "signs must be judged from test stills, which were lost in a VM "
            "restart and are owed. Tongue bones receive no keys.",
            "jawOpen": "lowerJaw rotation X = -jawOpen * 0.7",
            "eyeLook": "eye.L/R yaw = (lookOut - lookIn) * 0.4 (sign flipped per side); "
            "pitch = (lookUp - lookDown) * 0.3",
            "eyeBlink": "eyelidUpper rotation X = blink * 0.6; eyelidLower = -blink * 0.3",
            "brow": "browInner/Mid/Outer rotation X = -browUp * 0.3/0.2/0.3 + browDown * 0.3/0.2/0.3",
            "mouthPucker": "lipCorner.L/R location X = +/-pucker * 0.012; lipUpperMiddle/lipLowerMiddle Y = -pucker * 0.010",
            "mouthSmile": "lipCorner.L/R location X = -/+smile * 0.010, Z = smile * 0.008",
            "jawOpen_lip": "lipLowerMiddle Z = -jawOpen * 0.010",
            "unmapped": ["jawForward", "jawLeft", "jawRight", "mouthStretch",
                "mouthFunnel", "mouthPress", "mouthRoll", "mouthShrug",
                "mouthDimple", "cheekSquint", "noseSneer", "mouthLeft",
                "mouthRight", "cheekPuff"],
        },
    }
    out = os.path.join(HERE, "facs_tables.json")
    with open(out, "w") as f:
        json.dump(tables, f, indent=1, sort_keys=False)
    print("wrote", out, "AUs:", len(aus), "adri mapped:",
          len(tables["adri_channel_to_keys"] or {}),
          "qhala mapped:", len(tables["qhala_channel_to_keys"] or {}))


if __name__ == "__main__":
    main()
