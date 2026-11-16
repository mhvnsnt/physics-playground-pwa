#!/usr/bin/env python3
"""Retarget batch 361-375 to Adri first, then Kiriko original.
Established pipeline only: video-mocap/retarget.py (2D-plane proxy, RETARGETED_2D_PROXY)
run inside Blender 5.2.0, base GLBs kiriko_phone_textured.glb (Genesis 246) and
adri_phone.glb (Adri Rig 727, DEF bones). No hand-tooled retarget, no new bone map.
- Whole CSV per clip, except 370 (per-shot CSVs from SHOTS.md, 10 shots) and
  363 (segment A only, frames 0-182; segment B is a non-person mannequin cutaway).
- retarget.py keys only detected rows, sequentially, at scene fps 15: frames_keyed
  = detected rows in the segment, NOT source frames. Gaps are dropped, motion is
  time-compressed where detection gaps exist. That is the pipeline's behaviour;
  it is recorded per clip, never presented as frame-matched to source.
- Skips existing outputs. Appends incrementally to retarget-361-375-log.json.
Usage: python3 driver.py  (run from ~/workspace/video-mocap/)
"""
import csv, json, os, subprocess, sys

BASE = os.path.dirname(os.path.abspath(__file__))  # retarget-361-375/
MOCAP = os.path.dirname(BASE)
BLENDER = os.path.expanduser("~/workspace/blender/blender-5.2.0-linux-x64/blender")
RETARGET_PY = os.path.join(MOCAP, "retarget.py")
BASES = {
    "adri": os.path.expanduser("~/workspace/hold-none-work/phone-glbs/adri_phone.glb"),
    "kiriko": os.path.expanduser("~/workspace/kiriko-phone-local/kiriko_phone_textured.glb"),
}
OUTDIR = BASE
LOG_PATH = os.path.join(OUTDIR, "retarget-361-375-log.json")

SHOTS_370 = [(0, 35), (36, 63), (64, 81), (82, 107), (108, 133),
             (134, 156), (157, 179), (180, 229), (230, 259), (260, 298)]

def split_csv(src, dst, lo, hi):
    rows = list(csv.DictReader(open(src)))
    hdr = rows[0].keys() if rows else []
    sel = [r for r in rows if lo <= int(r["frame"]) <= hi]
    with open(dst, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(hdr))
        w.writeheader()
        w.writerows(sel)
    return len(sel), sum(1 for r in sel if r.get("detected") == "1")

def run_clip(csv_path, model, out, action):
    r = subprocess.run([BLENDER, "--background", "--python", RETARGET_PY,
                        "--", BASES[model], csv_path, model, out, action],
                       capture_output=True, text=True, timeout=1800)
    for line in reversed(r.stdout.splitlines()):
        line = line.strip()
        if line.startswith("{") and "frames_keyed" in line:
            return json.loads(line), r.returncode
    return {"error": (r.stdout + r.stderr)[-500:]}, r.returncode

def main():
    os.makedirs(OUTDIR, exist_ok=True)
    log = json.load(open(LOG_PATH)) if os.path.exists(LOG_PATH) else []
    done = {(e["video"], e.get("segment", "whole"), e["model"]) for e in log if e.get("frames_keyed")}
    # Deterministic non-applicable segments: recorded once, never re-run through Blender.
    # 361/364/373 whole: hips outside frame in ALL detected rows (face/upper-body crops)
    #   -> pipeline hip filter drops every row ("no filtered pose rows"); body retarget
    #   not applicable, face retarget is a separate pipeline.
    # 370 s05: non-person food cutaway, 0 pose rows. s06/s07: 4-5 pose rows that are
    #   tracker false positives on food containers (no person in shot) -> baking them
    #   would be garbage motion. s09: hand-only close-up, 1 spurious pose row.
    NOT_APPLICABLE = {
        (361, "whole"): "hips outside frame in all 188 detected rows (hip_cy 0.65-1.41): head-and-shoulders selfie, body retarget not applicable; face retarget is a separate pipeline",
        (364, "whole"): "hips outside frame in all 468 detected rows (hip_cy 1.17-1.62): upper-body eating close-up, body retarget not applicable; face/jaw retarget is a separate pipeline",
        (373, "whole"): "hips outside frame in all 536 detected rows (hip_cy 1.47-2.33): face close-up, body retarget not applicable; face retarget is a separate pipeline",
        (370, "s05"): "non-person food cutaway, 0 pose rows",
        (370, "s06"): "tracker false-positive pose rows (4) on food containers, no person in shot",
        (370, "s07"): "tracker false-positive pose rows (5) on food containers, no person in shot",
        (370, "s09"): "hand-only close-up, 1 spurious pose row",
    }
    max_jobs = int(os.environ.get("MAX_JOBS", "0") or 0)
    ran = 0
    jobs = []
    for vid in range(361, 376):
        csvp = os.path.join(MOCAP, f"video{vid}", "vpose.csv")
        if vid == 370:
            for i, (lo, hi) in enumerate(SHOTS_370, 1):
                seg_csv = os.path.join(OUTDIR, f"v370_s{i:02d}_pose.csv")
                total, det = split_csv(csvp, seg_csv, lo, hi)
                jobs.append((vid, f"s{i:02d}", seg_csv, total, det))
        elif vid == 363:
            seg_csv = os.path.join(OUTDIR, "v363_segA_pose.csv")
            total, det = split_csv(csvp, seg_csv, 0, 182)
            jobs.append((vid, "segA", seg_csv, total, det))
        else:
            rows = list(csv.DictReader(open(csvp)))
            det = sum(1 for r in rows if r.get("detected") == "1")
            jobs.append((vid, "whole", csvp, len(rows), det))
    for vid, seg, csvp, total, det in jobs:
        for model in ["adri", "kiriko"]:
            key = (vid, seg, model)
            out = os.path.join(OUTDIR, f"v{vid}_{seg}-{model}-retarget.glb")
            if key in done or os.path.exists(out):
                print(f"skip existing v{vid} {seg} {model}", flush=True)
                continue
            if (vid, seg) in NOT_APPLICABLE and not any(
                    e["video"] == vid and e.get("segment") == seg and e["model"] == model
                    and e.get("status") == "not_applicable" for e in log):
                log.append({"video": vid, "segment": seg, "model": model,
                            "status": "not_applicable", "reason": NOT_APPLICABLE[(vid, seg)],
                            "src_frames": total, "src_detected": det})
                json.dump(log, open(LOG_PATH, "w"), indent=1)
                print(f"not_applicable v{vid} {seg} {model}: {NOT_APPLICABLE[(vid, seg)]}", flush=True)
                continue
            if max_jobs and ran >= max_jobs:
                print(f"MAX_JOBS={max_jobs} reached, stopping cleanly", flush=True)
                print("DRIVER DONE", len(log))
                return
            ran += 1
            action = f"RETARGETED_v{vid}_{seg}_{model}"
            print(f"retarget v{vid} {seg} {model} src_frames={total} detected={det} from {csvp}", flush=True)
            res, rc = run_clip(csvp, model, out, action)
            res.update({"video": vid, "segment": seg, "model": model, "out": out,
                        "src_frames": total, "src_detected": det,
                        "size_bytes": os.path.getsize(out) if os.path.exists(out) else None,
                        "rc": rc,
                        "pipeline": "retarget.py 2D-plane proxy RETARGETED_2D_PROXY, Blender 5.2.0",
                        "base_glb": BASES[model]})
            log.append(res)
            json.dump(log, open(LOG_PATH, "w"), indent=1)
            print(f"  -> {res}", flush=True)
    print("DRIVER DONE", len(log))

if __name__ == "__main__":
    main()
