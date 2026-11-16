#!/usr/bin/env python3
"""Retarget new-batch tracked videos to Kiriko + Lae'zel + Adri (all three models).
Usage: python3 retarget_new.py <results_json> <outdir>
- Reads a batch results list (downloaded_tracked only, pose_csv present).
- Skips existing outputs. Appends to <outdir>/retarget_log_new.json AND merges into
  retarget/retarget_log.json (load existing first, dedupe by (video, model)) — never
  overwrites the existing log with only this run's entries (that bug bit once before).
- Models in order: kiriko, laezel, adri. Action names RETARGETED_vNN_<model>.
"""
import json, os, subprocess, sys
BASE = os.path.dirname(os.path.abspath(__file__))
BLENDER = os.path.expanduser("~/workspace/blender/blender-5.2.0-linux-x64/blender")
BASES = {
    "kiriko": os.path.expanduser("~/workspace/kiriko-phone-local/kiriko_phone_textured.glb"),
    "laezel": os.path.expanduser("~/workspace/real-model-demo-v2/laezel_real.glb"),
    "adri": os.path.expanduser("~/workspace/hold-none-work/phone-glbs/adri_phone.glb"),
}

def run_clip(csv_path, model, out, action):
    r = subprocess.run([BLENDER, "--background", "--python", os.path.join(BASE, "retarget.py"),
                        "--", BASES[model], csv_path, model, out, action],
                       capture_output=True, text=True, timeout=1200)
    for line in reversed(r.stdout.splitlines()):
        line = line.strip()
        if line.startswith("{") and "frames_keyed" in line:
            return json.loads(line), r.returncode
    return {"error": (r.stdout + r.stderr)[-400:]}, r.returncode

def main():
    results_path, outdir = sys.argv[1], sys.argv[2]
    os.makedirs(outdir, exist_ok=True)
    data = json.load(open(results_path))
    jobs = []
    for rec in data:
        if rec.get("status") != "downloaded_tracked":
            continue
        csvp = os.path.join(BASE, rec["pose_csv"]) if rec.get("pose_csv") else None
        if csvp and os.path.exists(csvp):
            jobs.append((rec["video"], csvp))
    new_log_path = os.path.join(outdir, "retarget_log_new.json")
    new_log = []
    main_log_path = os.path.join(BASE, "retarget", "retarget_log.json")
    main_log = json.load(open(main_log_path)) if os.path.exists(main_log_path) else []
    seen = {(e["video"], e["model"]) for e in main_log}
    for vid, csvp in jobs:
        for model in ["kiriko", "laezel", "adri"]:
            out = os.path.join(outdir, f"v{vid:02d}-{model}-retarget.glb")
            if os.path.exists(out):
                print(f"skip existing v{vid} {model}", flush=True); continue
            print(f"retarget v{vid} {model} from {csvp}", flush=True)
            res, rc = run_clip(csvp, model, out, f"RETARGETED_v{vid:02d}_{model}")
            res.update({"video": vid, "model": model, "out": out,
                        "size_bytes": os.path.getsize(out) if os.path.exists(out) else None, "rc": rc})
            new_log.append(res)
            json.dump(new_log, open(new_log_path, "w"), indent=1)
            if (vid, model) not in seen and res.get("frames_keyed"):
                main_log.append(res); seen.add((vid, model))
                json.dump(main_log, open(main_log_path, "w"), indent=1)
            print(f"  -> video={vid} model={model} frames={res.get('frames_keyed')} size={res.get('size_bytes')} rc={rc}", flush=True)
    print("RETARGET_NEW DONE", len(new_log))

if __name__ == "__main__":
    main()
