#!/usr/bin/env python3
"""FACS mapping module — blendshape frame <-> Action Units <-> model values.

Usage:
  python3 facs_map.py --timeline <face_timeline.json> --frame 368
  python3 facs_map.py --aus AU1=1,AU2=1 --model adri
  python3 facs_map.py --aus AU6=1,AU12=1 --model qhala
  python3 facs_map.py --test143   (prints AU peaks for the 143 timeline)

Rules, stated once so they are never silently changed:
- Forward (blendshape -> AU) combines a channel list by MAX, except AU28
  (mean of the two roll channels) and AU46 (single-side blink rule).
- AU25/26/27 magnitude-split from jawOpen (working convention, not three
  independent measurements):
    AU25 = jawOpen (lips part accompanies any jaw opening)
    AU26 = max(0, (jawOpen - 0.4) / 0.6)  (drop proper starts past 0.4)
    AU27 = max(0, (jawOpen - 0.85) / 0.15) (extreme stretch only)
- AU23/AU24 share mouthPress; AU33/AU34 share cheekPuff. Both members of
  each pair get the same value and are flagged "shared" — never claim the
  pair was measured separately.
- AU43 (eyes closed) is NOT emitted from a single frame. Use
  au43_from_blink_series() over consecutive frames: blink > 0.5 sustained
  for >= 6 frames at 30 fps (0.2 s) counts as AU43, shorter bursts are AU45.
- Tongue: AU19 is emitted ONLY when a tongueOut value is supplied (ARKit /
  newer MediaPipe). Our tracker CSVs carry no tongue column, so AU19 is
  absent (None) for them — never 0-by-default disguised as measured, and
  never faked from jawOpen/pucker.
- Eye rolls/glances are gaze codes G61-G64, NOT AUs.
- Intensity letters: 0 = absent; (0, .2] A; (.2, .4] B; (.4, .6] C;
  (.6, .8] D; (.8, 1] E. Working convention, not Ekman-certified thresholds.
- Adri _div2 keys are half-strength morphs: key value = min(1, 2 * channel).
  That amplitude compensation is documented in the 143 mapping notes.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TABLES = os.path.join(HERE, "facs_tables.json")

with open(TABLES) as f:
    TABLES_DATA = json.load(f)

AUS = TABLES_DATA["aus"]
GAZE = TABLES_DATA["gaze_codes"]

SHARED_PAIRS = [("AU23", "AU24", "mouthPress"), ("AU33", "AU34", "cheekPuff")]


def intensity_letter(v):
    if v is None:
        return "-"
    if v <= 0:
        return "0"
    if v <= 0.2:
        return "A"
    if v <= 0.4:
        return "B"
    if v <= 0.6:
        return "C"
    if v <= 0.8:
        return "D"
    return "E"


def _max_channel(frame, channels):
    vals = [frame.get(c, 0.0) for c in channels]
    return max(vals) if vals else 0.0


def blendshapes_to_aus(frame):
    """One blendshape frame (channel -> 0..1) -> {AU: (value, confidence)}.

    AUs with no source channel are returned with value None and confidence
    'unobserved' — never silently 0. AU19 is None unless 'tongueOut' is
    present in the frame.
    """
    out = {}
    for code, info in AUS.items():
        chans = [s["channel"] for s in info["blendshape_sources"]]
        conf = info["confidence_from_blendshapes"]
        if not chans:
            out[code] = (None, "unobserved")
            continue
        if code == "AU19" and "tongueOut" not in frame:
            out[code] = (None, "unobserved")
            continue
        if code == "AU46":
            bl = frame.get("eyeBlinkLeft", 0.0)
            br = frame.get("eyeBlinkRight", 0.0)
            if bl > 0.5 and br < 0.2:
                out[code] = (bl, "direct")
            elif br > 0.5 and bl < 0.2:
                out[code] = (br, "direct")
            else:
                out[code] = (0.0, "direct")
            continue
        if code == "AU43":
            out[code] = (None, "sequence")
            continue
        if code == "AU28":
            vals = [frame.get(c, 0.0) for c in chans]
            out[code] = (sum(vals) / len(vals), conf)
            continue
        if code == "AU25":
            out[code] = (min(1.0, frame.get("jawOpen", 0.0)), conf)
            continue
        if code == "AU26":
            j = frame.get("jawOpen", 0.0)
            out[code] = (min(1.0, max(0.0, (j - 0.4) / 0.6)), conf)
            continue
        if code == "AU27":
            j = frame.get("jawOpen", 0.0)
            out[code] = (min(1.0, max(0.0, (j - 0.85) / 0.15)), conf)
            continue
        out[code] = (_max_channel(frame, chans), conf)
    for code, info in GAZE.items():
        chans = [s["channel"] for s in info["blendshape_sources"]]
        out[code] = (_max_channel(frame, chans), "gaze-code")
    return out


def au43_from_blink_series(blink_values, fps=30.0, min_frames=None):
    """Sustained closure -> AU43. blink_values: per-frame max(eyeBlinkL, eyeBlinkR).
    Returns list of (start, end) frame indices where closure held > 0.5.
    Short bursts (< min_frames) are AU45 blinks, not AU43."""
    if min_frames is None:
        min_frames = max(3, int(round(0.2 * fps)))
    runs = []
    start = None
    for i, v in enumerate(blink_values):
        if v > 0.5 and start is None:
            start = i
        elif v <= 0.5 and start is not None:
            if i - start >= min_frames:
                runs.append((start, i - 1))
            start = None
    if start is not None and len(blink_values) - start >= min_frames:
        runs.append((start, len(blink_values) - 1))
    return runs


def aus_to_blendshapes(au_values):
    """AU dict (code -> 0..1) -> blendshape dict. Shared channels take the max
    of their AUs. Returns (blendshapes, ignored) where ignored lists AUs that
    have no blendshape channel (they cannot drive the 52-set)."""
    bs = {}
    ignored = []
    # invert: channel -> max AU value that drives it
    for code, val in au_values.items():
        if code in GAZE:
            chans = [s["channel"] for s in GAZE[code]["blendshape_sources"]]
        elif code in AUS:
            chans = [s["channel"] for s in AUS[code]["blendshape_sources"]]
        else:
            ignored.append((code, "unknown code"))
            continue
        if not chans:
            ignored.append((code, "no blendshape channel"))
            continue
        if code == "AU25":
            bs["jawOpen"] = max(bs.get("jawOpen", 0.0), val * 0.7)
            continue
        if code == "AU26":
            bs["jawOpen"] = max(bs.get("jawOpen", 0.0), 0.4 + 0.6 * val)
            continue
        if code == "AU27":
            bs["jawOpen"] = max(bs.get("jawOpen", 0.0), 0.85 + 0.15 * val)
            continue
        if code == "AU19":
            bs["tongueOut"] = max(bs.get("tongueOut", 0.0), val)
            continue
        for c in chans:
            bs[c] = max(bs.get(c, 0.0), val)
    return bs, ignored


def blendshapes_to_model(bs, model):
    """Blendshape dict -> per-model driver values.
    adri: shape-key values (div2 keys doubled, capped at 1).
    qhala: head shape-key values (only the 16 mapped channels).
    kiriko: bone formula strings are NOT numeric — returns the list of
    formulas to apply (see facs_tables.json kiriko_bone_formulas).
    Returns (values, unmapped_channels)."""
    mapping = TABLES_DATA.get("adri_channel_to_keys") if model == "adri" \
        else TABLES_DATA.get("qhala_channel_to_keys") if model == "qhala" \
        else None
    if mapping is None:
        if model == "kiriko":
            return ({"bone_formulas": TABLES_DATA["kiriko_bone_formulas"]}, [])
        raise ValueError("unknown model: %s" % model)
    values = {}
    unmapped = []
    for ch, val in bs.items():
        keys = mapping.get(ch)
        if not keys:
            unmapped.append(ch)
            continue
        if model == "adri":
            if isinstance(keys, list):
                for k in keys:
                    v = min(1.0, 2.0 * val) if k.endswith("_div2") else val
                    values[k] = max(values.get(k, 0.0), v)
            else:
                values[keys] = max(values.get(keys, 0.0), val)
        else:
            values[keys] = max(values.get(keys, 0.0), val)
    return values, unmapped


def aus_to_model(au_values, model):
    bs, ignored = aus_to_blendshapes(au_values)
    vals, unmapped = blendshapes_to_model(bs, model)
    return vals, {"ignored_aus": ignored, "unmapped_channels": unmapped}


def _parse_aus(spec):
    out = {}
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        code, val = part.split("=")
        out[code.strip()] = float(val)
    return out


def main(argv):
    if "--test143" in argv:
        tl_path = os.path.expanduser(
            "~/workspace/video-mocap/video143/animation/face_timeline.json")
        with open(tl_path) as f:
            tl = json.load(f)
        chans = tl["channels"]
        peaks = {}
        for fr in tl["frames"]:
            au = blendshapes_to_aus(fr["blendshapes"])
            for code, (v, conf) in au.items():
                if v is None:
                    continue
                if code not in peaks or v > peaks[code][0]:
                    peaks[code] = (v, fr["frame"])
        for code in sorted(peaks):
            v, fr = peaks[code]
            print("%s %.4f (%s) @ frame %d" % (code, v, intensity_letter(v), fr))
        blinks = [max(fr["blendshapes"].get("eyeBlinkLeft", 0.0),
                        fr["blendshapes"].get("eyeBlinkRight", 0.0))
                  for fr in tl["frames"]]
        print("AU43 sustained-closure runs:", au43_from_blink_series(blinks))
        return 0
    aus = None
    model = None
    timeline = None
    frame_no = None
    i = 0
    while i < len(argv):
        if argv[i] == "--aus":
            aus = _parse_aus(argv[i + 1])
            i += 2
        elif argv[i] == "--model":
            model = argv[i + 1]
            i += 2
        elif argv[i] == "--timeline":
            timeline = argv[i + 1]
            i += 2
        elif argv[i] == "--frame":
            frame_no = int(argv[i + 1])
            i += 2
        else:
            i += 1
    if timeline is not None:
        with open(timeline) as f:
            tl = json.load(f)
        fr = next(x for x in tl["frames"] if x["frame"] == frame_no)
        au = blendshapes_to_aus(fr["blendshapes"])
        for code in sorted(au):
            v, conf = au[code]
            print("%s %s %s" % (code,
                                ("%.4f" % v) if v is not None else "None",
                                conf))
        return 0
    if aus is not None and model:
        vals, notes = aus_to_model(aus, model)
        print(json.dumps({"model_values": vals, "notes": notes}, indent=1))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
