#!/usr/bin/env python3
"""Batch C viewer merge: merge /tmp/vNNN_viewer/viewer_gate.json (+ report
derivations) into videoNNN/vNNN_gate_v2.json under the "viewer" key,
following the T0 pattern (video498 round4_v3)."""
import json, hashlib, os, sys

BASE = os.path.expanduser("~/workspace/video-mocap")

def merge(nnn):
    d = f"video{nnn}"
    gate_p = os.path.join(BASE, d, f"v{nnn}_gate_v2.json")
    vg_p = os.path.join(BASE, "batch-c-viewer", f"v{nnn}_viewer", "viewer_gate.json")
    vr_p = os.path.join(BASE, "batch-c-viewer", f"v{nnn}_viewer", "viewer_report.json")
    gate = json.load(open(gate_p))
    vg = json.load(open(vg_p))
    vr = json.load(open(vr_p))
    overlay_p = os.path.join(BASE, d, f"v{nnn}_overlay_v2.mp4")
    sha = hashlib.sha256(open(overlay_p, "rb").read()).hexdigest()
    jumps = vr["jumps"]["per_joint"]
    worst_joint, worst = max(jumps.items(), key=lambda kv: kv[1]["median"])
    tele = sum(j["n_over_teleport"] for j in jumps.values())
    bones = vr["bones"]["per_bone"]
    cv_max = max((b["cv"] for b in bones.values()), default=None)
    cv_joint = max(bones.items(), key=lambda kv: kv[1]["cv"])[0] if bones else None
    # small-n note: which joints drive the viewer worst median, and their n
    note_parts = []
    note_parts.append(
        f"viewer ran the FULL overlay continuously "
        f"({vg['viewer_frames_decoded']}/{gate['frames']} frames, "
        f"--bone-list current)."
    )
    if worst and jumps[worst_joint]["n"] < 10:
        note_parts.append(
            f"Viewer worst median {worst['median']:.1f} is {worst_joint} over "
            f"n={jumps[worst_joint]['n']} jumps - a tiny-sample median the "
            f"gate does NOT decide on (gate jitter_sample_floor: >= 10 jumps)."
        )
    merged = dict(vg)
    merged["viewer_worst_median"] = worst["median"] if worst else None
    merged["viewer_worst_median_joint"] = worst_joint
    merged["viewer_worst_median_n"] = jumps[worst_joint]["n"] if worst else None
    merged["viewer_teleports"] = tele
    merged["viewer_bone_cv_max"] = cv_max
    merged["viewer_bone_cv_max_bone"] = cv_joint
    merged["note"] = " ".join(note_parts)
    merged["overlay_sha256"] = sha
    gate["viewer"] = merged
    json.dump(gate, open(gate_p, "w"), indent=1)
    print(f"{nnn}: viewer {vg['viewer_verdict']} fail={vg['viewer_fail_reasons']} "
          f"worst_median={worst['median']:.1f} {worst_joint} n={jumps[worst_joint]['n']} "
          f"tele={tele} cv_max={cv_max} chest_csv={vg['viewer_chest_line_csv_frames']} "
          f"zigzag_csv={vg['viewer_face_zigzag_csv_frames']} flicker_tot={vg['viewer_flicker_total_toggles']} "
          f"frames={vg['viewer_frames_decoded']}")

for nnn in sys.argv[1:]:
    merge(nnn)
