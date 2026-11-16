#!/usr/bin/env python3
"""Pure-Python planner for models-do-top15 (NO Blender, safe to run now).
Reads each clip's CSV headers/counts and each model's face mapping JSON and
prints the per-clip retarget plan: frame range, detected counts, mapped /
candidate / unmapped face channels present in the CSV, and channels absent
from the CSV (tongueOut is absent from every face CSV in this set).
Usage: python3 plan_top15.py [--json out.json]
"""
import csv, json, os, sys

ASSIGN = {
    "301": "adri", "139": "adri", "027": "adri", "070": "adri", "098": "adri",
    "386": "kiriko-original", "341": "kiriko-original", "151": "kiriko-original",
    "111": "kiriko-original", "136": "kiriko-original",
    "034": "pond", "295": "pond", "333": "pond", "029": "pond", "354": "pond",
}
MAPFILE = {"adri": "adri.json", "kiriko-original": "kiriko-original.json", "pond": "pond.json"}
BASE = os.path.expanduser("~/workspace/video-mocap")
MAPDIR = os.path.expanduser("~/workspace/face-tongue-wiring/mappings")

def count_csv(path):
    with open(path, newline="") as f:
        r = csv.DictReader(f)
        hdr = r.fieldnames or []
        rows = list(r)
    det = sum(1 for x in rows if str(x.get("detected")) in ("1", "1.0"))
    frames = [int(float(x["frame"])) for x in rows if x.get("frame") not in (None, "")]
    return {"rows": len(rows), "detected": det, "header": hdr,
            "frame_min": min(frames) if frames else None,
            "frame_max": max(frames) if frames else None}

def main():
    out = {}
    for clip, model in sorted(ASSIGN.items(), key=lambda kv: int(kv[0])):
        d = os.path.join(BASE, f"video{clip}")
        files = os.listdir(d)
        def pick(suffix):
            m = [f for f in files if f.endswith(suffix)]
            return os.path.join(d, m[0]) if m else None
        pose_p, face_p, hands_p, body_p = pick("_pose.csv"), pick("_face_blendshapes.csv"), pick("_hands.csv"), pick("_body_params.csv")
        pose = count_csv(pose_p) if pose_p else None
        face = count_csv(face_p) if face_p else None
        hands = count_csv(hands_p) if hands_p else None
        mp = json.load(open(os.path.join(MAPDIR, MAPFILE[model])))
        mapping = mp.get("mapping", {})
        face_cols = set(face["header"]) if face else set()
        mapped = [k for k, v in mapping.items() if v.get("kind") == "mapped"]
        cand = [k for k, v in mapping.items() if v.get("kind") == "candidate"]
        unmapped = [k for k, v in mapping.items() if v.get("kind") == "unmapped"]
        in_csv = [k for k in mapped if k in face_cols]
        missing_csv = [k for k in mapped if k not in face_cols]
        rec = {
            "clip": clip, "model": model,
            "pose": {k: pose[k] for k in ("rows", "detected", "frame_min", "frame_max")} if pose else None,
            "face": {k: face[k] for k in ("rows", "detected", "frame_min", "frame_max")} if face else None,
            "hands": {k: hands[k] for k in ("rows", "detected", "frame_min", "frame_max")} if hands else None,
            "body_rows": count_csv(body_p)["rows"] if body_p else None,
            "face_mapped_total": len(mapped), "face_mapped_in_csv": len(in_csv),
            "face_candidate": cand, "face_unmapped": unmapped,
            "face_mapped_missing_from_csv": missing_csv,
            "frame_range_blender": f"{(pose['frame_min']+1) if pose else None}..{(pose['frame_max']+1) if pose else None} (source frame + 1)",
        }
        out[clip] = rec
        print(f"{clip} [{model}] pose {pose['rows']} rows/{pose['detected']} det frames {pose['frame_min']}..{pose['frame_max']} | "
              f"face {face['rows']}/{face['detected']} | hands {hands['rows']}/{hands['detected']} | "
              f"mapped-in-csv {len(in_csv)}/{len(mapped)} cand {len(cand)} unmapped {unmapped} missing-from-csv {missing_csv}")
    if "--json" in sys.argv:
        p = sys.argv[sys.argv.index("--json") + 1]
        json.dump(out, open(p, "w"), indent=1)
        print("wrote", p)

if __name__ == "__main__":
    main()
