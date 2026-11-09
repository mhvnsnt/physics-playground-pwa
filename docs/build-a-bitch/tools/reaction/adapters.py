"""Format adapters: wired components' outputs -> pipeline channels.

Each adapter parses the REAL output format of one component pulled
into ``docs/build-a-bitch/vendor/`` and normalises it into the
pipeline's channel vocabulary (ARKit-52 names + ``inv_*`` extensions,
see reaction_pipeline.py). Adapters are pure stdlib and side-effect
free: file in, list of frame dicts out.

Components and their joints:

  * Py-Feat (vendor/py-feat, code MIT; weights NOT pulled -- see its
    VENDOR.md) -- offline analysis of reference video. Consumes its
    per-frame AU CSV; emits AU-driven channel deltas.
  * OpenSeeFace (vendor/openseeface, BSD-2 code AND models) -- live /
    offline tracking. Consumes BOTH of its real wire formats: the
    binary UDP packet and the CSV log (formats read from the vendored
    facetracker.py source).
  * L2CS-Net (vendor/l2cs-net, code MIT; weights NOT pulled) --
    gaze yaw/pitch series -> per-eye gaze channels.
  * pymovements (vendor/pymovements, MIT) -- detected gaze events
    (saccades / fixations / blinks) -> event list for the drivers.
  * NeuroKit2 + HeartPy (vendor/neurokit2, vendor/heartpy, MIT) --
    ECG -> HR series -> arousal-gain input.
  * Rhubarb Lip Sync (vendor/rhubarb, MIT) -- audio -> mouth-shape
    cues (TSV or JSON) -> mouth channels for vocalisation.
  * CREPE (vendor/crepe, MIT) -- f0 (pitch) series -> vocal tension /
    jaw micro-motion coupling.
  * OpenSim (vendor/opensim, Apache-2.0) -- muscle activation CSV
    (OpenSim Storage/CSV export) -> global tension offset.
  * MuJoCo (vendor/mujoco, Apache-2.0) -- not a file format: see
    chest_dynamics.mjcf and reaction_pipeline's dynamics notes.
"""

from __future__ import annotations

import csv
import io
import json
import struct

# ------------------------------------------------------------- Py-Feat
# FACS AU -> ARKit channel subset. Mappings follow the FACS definitions
# (ICT-FaceKit, already vendored) and py-feat's own AU region maps
# (vendor/py-feat/feat/resources/au_region_map.json). Entries marked
# "approx" have no exact ARKit counterpart and use the nearest channel.
AU_TO_ARKIT = {
    "AU1": [("browInnerUp", 1.0)],
    "AU2": [("browOuterUpLeft", 0.9), ("browOuterUpRight", 0.9)],
    "AU4": [("browDownLeft", 1.0), ("browDownRight", 1.0)],
    "AU5": [("eyeWideLeft", 1.0), ("eyeWideRight", 1.0)],
    "AU6": [("cheekSquintLeft", 1.0), ("cheekSquintRight", 1.0)],
    "AU7": [("eyeSquintLeft", 0.9), ("eyeSquintRight", 0.9)],
    "AU9": [("noseSneerLeft", 1.0), ("noseSneerRight", 1.0)],
    "AU10": [("mouthUpperUpLeft", 1.0), ("mouthUpperUpRight", 1.0)],
    "AU12": [("mouthSmileLeft", 1.0), ("mouthSmileRight", 1.0)],
    "AU14": [("mouthDimpleLeft", 1.0), ("mouthDimpleRight", 1.0)],
    "AU15": [("mouthFrownLeft", 1.0), ("mouthFrownRight", 1.0)],
    "AU17": [("mouthShrugLower", 0.8)],            # chin raiser, approx
    "AU20": [("mouthStretchLeft", 1.0), ("mouthStretchRight", 1.0)],
    "AU23": [("mouthPressLeft", 0.7), ("mouthPressRight", 0.7)],  # approx
    "AU25": [("jawOpen", 0.35)],                   # lips part, scaled
    "AU26": [("jawOpen", 1.0)],                    # jaw drop
    "AU42": [("eyeSquintLeft", 0.8), ("eyeSquintRight", 0.8)],    # slit, approx
    "AU43": [("eyeBlinkLeft", 1.0), ("eyeBlinkRight", 1.0)],      # eyes closed
    "AU45": [("eyeBlinkLeft", 1.0), ("eyeBlinkRight", 1.0)],      # blink
}


def read_pyfeat_csv(text: str):
    """Py-Feat per-frame AU CSV -> channel frames.

    Accepts AU columns named ``AU01``..``AU43`` or ``AU01_r`` style,
    plus an optional ``frame``/``time`` column. Values are intensities
    (py-feat emits 0..1-ish for its regressors); output channels are
    clamped to [0, 1] and represent DELTAS to add over a base pose.
    """
    frames = []
    for row in csv.DictReader(io.StringIO(text)):
        ch = {}
        for col, val in row.items():
            if col is None or val in (None, ""):
                continue
            raw = col.strip().upper().replace("_R", "")
            name = None
            if raw.startswith("AU") and raw[2:].isdigit():
                name = "AU" + str(int(raw[2:]))  # py-feat zero-pads: AU04
            if name is not None and name in AU_TO_ARKIT:
                try:
                    v = float(val)
                except ValueError:
                    continue
                for chan, w in AU_TO_ARKIT[name]:
                    ch[chan] = min(1.0, ch.get(chan, 0.0) + v * w)
        if "frame" in row:
            ch["frame"] = row["frame"]
        frames.append(ch)
    return frames


# ----------------------------------------------------------- OpenSeeFace
# Binary UDP packet layout, read from vendor/openseeface/facetracker.py:
#   d time, i id, f width, f height, f eye_blink[0] (RIGHT openness),
#   f eye_blink[1] (LEFT openness), B success, f pnp_error,
#   4f quaternion, 3f euler, 3f translation,
#   70f landmark confidences, then per landmark 2f (y, x).
# eye_blink semantics in the source: 1.0 = open, < 0.30 = closed.
OSF_HEADER = struct.Struct("<di ffff B f ffff fff fff".replace(" ", ""))


def read_openseeface_packet(data: bytes, n_landmarks: int = 70):
    """Parse one OpenSeeFace UDP packet (single face)."""
    h = OSF_HEADER
    (time_, _id, width, height, blink_r, blink_l, success, pnp_error,
     q0, q1, q2, q3, e0, e1, e2, t0, t1, t2) = h.unpack_from(data, 0)
    off = h.size
    conf = struct.unpack_from(f"<{n_landmarks}f", data, off)
    off += 4 * n_landmarks
    pts = []
    for _ in range(n_landmarks):
        y, x = struct.unpack_from("<ff", data, off)
        off += 8
        pts.append((x, y))
    return {
        "t": time_, "success": bool(success),
        "eyeBlinkRight": round(1.0 - max(0.0, min(1.0, blink_r)), 4),
        "eyeBlinkLeft": round(1.0 - max(0.0, min(1.0, blink_l)), 4),
        "inv_headEuler": [e0, e1, e2],
        "inv_headQuat": [q0, q1, q2, q3],
        "inv_pnpError": pnp_error,
        "landmarks": pts, "landmarkConf": conf,
    }


def read_openseeface_log(text: str):
    """Parse an OpenSeeFace CSV log (--log output of facetracker.py).

    Columns: frame,now,width,height,fps,face_num,id,eye_blink_r,
    eye_blink_l,conf,success,pnp_error,quat(4),euler(3),rotation(3),
    translation(3), then per-landmark y,x,c triples.
    """
    frames = []
    for row in csv.reader(io.StringIO(text)):
        if len(row) < 25:
            continue
        blink_r, blink_l = float(row[7]), float(row[8])
        frames.append({
            "t": float(row[1]),
            "eyeBlinkRight": round(1.0 - max(0.0, min(1.0, blink_r)), 4),
            "eyeBlinkLeft": round(1.0 - max(0.0, min(1.0, blink_l)), 4),
            "inv_headEuler": [float(row[16]), float(row[17]), float(row[18])],
            "success": row[10] == "True",
        })
    return frames


# --------------------------------------------------------------- L2CS-Net
def read_l2cs_csv(text: str):
    """L2CS-style gaze CSV (columns incl. yaw,pitch in degrees).

    L2CS-Net emits one gaze direction per face (not per eye); both
    eyes receive it, and the pipeline's own vergence/drift drivers
    re-introduce the per-eye independence on top.
    """
    frames = []
    for row in csv.DictReader(io.StringIO(text)):
        yaw = float(row.get("yaw", row.get("Yaw", 0.0)))
        pitch = float(row.get("pitch", row.get("Pitch", 0.0)))
        frames.append({
            "inv_gazeYawLeftDeg": yaw, "inv_gazeYawRightDeg": yaw,
            "inv_gazePitchLeftDeg": pitch, "inv_gazePitchRightDeg": pitch,
        })
    return frames


# ------------------------------------------------------------ pymovements
def read_pymovements_events(text: str):
    """pymovements event export CSV -> normalised event list.

    Expects columns ``name,onset,offset`` with times in SECONDS
    (pymovements stores onsets in samples/ms natively; export with
    its time-unit conversion before feeding this adapter). Event
    names follow pymovements: fixation / saccade / blink (microsaccade
    is a saccade subtype there).
    """
    events = []
    for row in csv.DictReader(io.StringIO(text)):
        events.append({
            "type": row["name"],
            "onset_s": float(row["onset"]),
            "offset_s": float(row["offset"]),
            "duration_s": float(row["offset"]) - float(row["onset"]),
        })
    return events


# -------------------------------------------------- NeuroKit2 / HeartPy
def read_hr_series_csv(text: str):
    """HR series CSV (time_s, hr_bpm) -> arousal-gain keyframes.

    HR is mapped through heart-rate reserve against a resting and a
    180 bpm ceiling (the researched orgasm range tops out at 180),
    giving a 0..1 gain the pipeline can use to scale driver output
    when replaying a recorded or NK2-simulated session. Source ECG
    analysis is HeartPy's job (hp.process -> bpm); this adapter
    consumes its per-window output.
    """
    out = []
    for row in csv.DictReader(io.StringIO(text)):
        t = float(row.get("time_s", row.get("time", 0.0)))
        hr = float(row.get("hr_bpm", row.get("bpm", 0.0)))
        out.append({"t": t, "hr_bpm": hr})
    return out


def hr_to_arousal(hr_bpm: float, hr_rest: float = 64.0, hr_ceiling: float = 180.0):
    return max(0.0, min(1.0, (hr_bpm - hr_rest) / (hr_ceiling - hr_rest)))


# --------------------------------------------------------------- Rhubarb
# Rhubarb mouth shapes (its documented basic set): A closed (M/B/P),
# B slightly open, C wide open, D round-wide, E round, F pucker (W),
# G upper-teeth-on-lower-lip (F/V), H tongue/lip (L), X silence/rest.
RHUBARB_SHAPES = {
    "A": {"jawOpen": 0.0},
    "B": {"jawOpen": 0.18},
    "C": {"jawOpen": 0.55},
    "D": {"jawOpen": 0.45, "mouthFunnel": 0.45},
    "E": {"jawOpen": 0.30, "mouthFunnel": 0.70},
    "F": {"jawOpen": 0.10, "mouthPucker": 0.85},
    "G": {"jawOpen": 0.22, "mouthLowerDownLeft": 0.3, "mouthLowerDownRight": 0.3},
    "H": {"jawOpen": 0.30, "tongueOut": 0.25},
    "X": {"jawOpen": 0.02},
}


def read_rhubarb_tsv(text: str):
    """Rhubarb TSV output (start<TAB>shape per line) -> cue list."""
    cues = []
    for line in text.splitlines():
        if not line.strip():
            continue
        start, shape = line.split("\t")[:2]
        cues.append({"start_s": float(start), "shape": shape.strip(),
                     "channels": RHUBARB_SHAPES.get(shape.strip(), {})})
    return cues


def read_rhubarb_json(text: str):
    """Rhubarb JSON output ({"mouthCues":[{start,end,value}]}) -> cues."""
    data = json.loads(text)
    return [{"start_s": c["start"], "end_s": c["end"], "shape": c["value"],
             "channels": RHUBARB_SHAPES.get(c["value"], {})}
            for c in data.get("mouthCues", [])]


# ----------------------------------------------------------------- CREPE
def read_crepe_f0_csv(text: str):
    """CREPE f0 CSV (time,frequency,confidence) -> vocal series.

    The pipeline couples voiced frames to jaw micro-motion and reads
    the pitch contour as the vocal-tension trace for the audio side;
    unvoiced/low-confidence frames pass through with voicing 0.
    """
    out = []
    for row in csv.DictReader(io.StringIO(text)):
        conf = float(row.get("confidence", row.get("voicing", 0.0)))
        out.append({
            "t": float(row["time"]),
            "inv_vocalPitchHz": float(row["frequency"]) if conf > 0.5 else 0.0,
            "inv_voicing": round(conf, 3),
        })
    return out


# --------------------------------------------------------------- OpenSim
def read_opensim_activations(text: str):
    """OpenSim activation export (time + one column per muscle).

    Returns the mean-activation series -> inv_tensionGlobal offsets
    that the pipeline adds under its own myotonia curve, so a solved
    muscle solution can bias (never replace) the researched drivers.
    """
    rows = list(csv.DictReader(io.StringIO(text)))
    out = []
    for row in rows:
        t = float(row.get("time", row.get("Time", 0.0)))
        vals = []
        for k, v in row.items():
            if k and k.lower() != "time":
                try:
                    vals.append(float(v))
                except (TypeError, ValueError):
                    pass
        out.append({"t": t,
                    "inv_tensionGlobal": round(sum(vals) / len(vals), 4) if vals else 0.0})
    return out
