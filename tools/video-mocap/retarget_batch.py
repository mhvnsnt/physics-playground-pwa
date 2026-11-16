#!/usr/bin/env python3
"""Retarget every tracked pose CSV to Kiriko GLB clip; Lae'zel/Adri for reference videos only.
Usage: python3 retarget_batch.py <results_json> <outdir>
Reads results json (list of dicts with video, pose_csv, status). For 1-14, pose CSVs are
the *_h264_pose.csv files in video-mocap/ (slug map below). Skips failed / missing CSVs.
"""
import json, os, subprocess, sys, glob

BASE = os.path.dirname(os.path.abspath(__file__))
BLENDER = os.path.expanduser("~/workspace/blender/blender-5.2.0-linux-x64/blender")
BASES = {
    "kiriko": os.path.expanduser("~/workspace/kiriko-phone-local/kiriko_phone_textured.glb"),
    "laezel": os.path.expanduser("~/workspace/real-model-demo-v2/laezel_real.glb"),
    "adri": os.path.expanduser("~/workspace/hold-none-work/phone-glbs/adri_phone.glb"),
}
SLUG_1_14 = {1: "spine-stretch-tasha", 2: "hip-glute-front-makyia", 3: "mocap-jiggle-calypso",
             4: "group-dance-step", 5: "hip-openers-aida", 9: "v09-calypso-hampton",
             10: "v10-tahilah", 14: "v14-tatiana"}
REF_VIDEOS = [1, 2, 5]  # Lae'zel + Adri validation subset, not claimed for all

def run_clip(csv_path, model, out, action):
    r = subprocess.run([BLENDER, "--background", "--python", os.path.join(BASE, "retarget.py"),
                        "--", BASES[model], csv_path, model, out, action],
                       capture_output=True, text=True, timeout=900)
    # last json line in stdout
    for line in reversed(r.stdout.splitlines()):
        line = line.strip()
        if line.startswith("{") and "frames_keyed" in line:
            return json.loads(line), r.returncode
    return {"error": (r.stdout + r.stderr)[-400:]}, r.returncode

def main():
    results_path, outdir = sys.argv[1], sys.argv[2]
    os.makedirs(outdir, exist_ok=True)
    data = json.load(open(results_path)) if results_path.endswith(".json") else []
    # data may be list (batch) or dict (motion-notes) — handle list only; 1-14 handled via SLUG map below
    jobs = []
    if isinstance(data, list):
        for rec in data:
            if rec.get("status") != "downloaded_tracked":
                continue
            csvp = os.path.join(BASE, rec["pose_csv"]) if rec.get("pose_csv") else None
            if csvp and os.path.exists(csvp):
                jobs.append((rec["video"], csvp))
    log_path = os.path.join(outdir, "retarget_log.json")
    log = []
    for vid, csvp in jobs:
        for model in ["kiriko"]:
            out = os.path.join(outdir, f"v{vid:02d}-{model}-retarget.glb")
            if os.path.exists(out):
                print(f"skip existing v{vid} {model}", flush=True); continue
            print(f"retarget v{vid} {model} from {csvp}", flush=True)
            res, rc = run_clip(csvp, model, out, f"RETARGETED_v{vid:02d}_{model}")
            res.update({"video": vid, "model": model, "out": out,
                        "size_bytes": os.path.getsize(out) if os.path.exists(out) else None, "rc": rc})
            log.append(res)
            json.dump(log, open(log_path, "w"), indent=1)
            print(f"  -> {res}", flush=True)
    # reference subset for laezel/adri from 1-14 slugs
    for vid in REF_VIDEOS:
        slug = SLUG_1_14[vid]
        csvp = os.path.join(BASE, f"{slug}-h264_pose.csv")
        if not os.path.exists(csvp):
            continue
        for model in ["laezel", "adri"]:
            out = os.path.join(outdir, f"v{vid:02d}-{model}-retarget.glb")
            if os.path.exists(out):
                continue
            print(f"retarget REF v{vid} {model}", flush=True)
            res, rc = run_clip(csvp, model, out, f"RETARGETED_v{vid:02d}_{model}")
            res.update({"video": vid, "model": model, "out": out,
                        "size_bytes": os.path.getsize(out) if os.path.exists(out) else None, "rc": rc})
            log.append(res)
            json.dump(log, open(log_path, "w"), indent=1)
            print(f"  -> {res}", flush=True)
    print("RETARGET DONE", len(log))

if __name__ == "__main__":
    main()
