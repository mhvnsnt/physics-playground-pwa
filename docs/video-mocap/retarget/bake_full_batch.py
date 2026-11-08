#!/usr/bin/env python3
"""Bake full-body retargets from *_full_pose.csv files, one at a time.

One Blender process per clip, sequential (VM is 7.7 GB RAM, siblings share
it). Uses the established retarget.py standard: 21-job bone map, rotations
on all bones, location on root/hip only, action labelled RETARGETED.
Target here is Kiriko first (phone GLB skin bones; DEF bones apply to
Adri .blend Rigify rigs, not to this GLB skin — see retarget.py header).
Outputs are NEW files in retarget/full/ so the old arms-at-rest GLBs in
retarget/ are untouched for comparison: vXX-kiriko-retarget-full.glb.
Log: retarget/full/retarget_full_log.json (appended, never overwritten
in full — each run reloads it first).
Usage: python3 bake_full_batch.py [vXX ...]  (default: all full CSVs in order)
"""
import json, os, subprocess, sys, glob

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLENDER = os.path.expanduser("~/workspace/blender/blender-5.2.0-linux-x64/blender")
KIRIKO = os.path.expanduser("~/workspace/kiriko-phone-local/kiriko_phone_textured.glb")
OUTDIR = os.path.join(BASE, "retarget", "full")
LOG = os.path.join(OUTDIR, "retarget_full_log.json")

# video -> full csv stem (source MP4 stem minus -h264)
VID_CSV = {
    1: "spine-stretch-tasha", 2: "hip-glute-front-makyia", 3: "mocap-jiggle-calypso",
    4: "group-dance-step", 5: "hip-openers-aida", 9: "v09-calypso-hampton",
    10: "v10-tahilah", 14: "v14-tatiana", 15: "v15", 18: "v18", 19: "v19",
    20: "v20", 21: "v21", 22: "v22", 24: "v24", 25: "v25", 28: "v28",
    36: "v36", 37: "v37", 38: "v38", 39: "v39", 43: "v43", 50: "v50",
    53: "v53", 55: "v55", 56: "v56", 58: "v58",
}

def main():
    only = None
    if len(sys.argv) > 1:
        only = {int(a.lstrip("v")) for a in sys.argv[1:]}
    os.makedirs(OUTDIR, exist_ok=True)
    log = json.load(open(LOG)) if os.path.exists(LOG) else []
    done = {(e.get("video"), e.get("model")) for e in log if e.get("rc") == 0}
    for vid in sorted(VID_CSV):
        if only is not None and vid not in only:
            continue
        csvp = os.path.join(OUTDIR, VID_CSV[vid] + "_full_pose.csv")
        if not os.path.exists(csvp):
            print(f"v{vid:02d}: SKIP full CSV missing {csvp}", flush=True)
            continue
        out = os.path.join(OUTDIR, f"v{vid:02d}-kiriko-retarget-full.glb")
        if (vid, "kiriko") in done and os.path.exists(out):
            print(f"v{vid:02d}: skip existing {out}", flush=True)
            continue
        print(f"v{vid:02d}: baking kiriko from {csvp}", flush=True)
        try:
            r = subprocess.run([BLENDER, "--background", "--python",
                                os.path.join(BASE, "retarget.py"), "--",
                                KIRIKO, csvp, "kiriko", out,
                                f"RETARGETED_v{vid:02d}_kiriko"],
                               capture_output=True, text=True, timeout=1200)
            res = {"error": (r.stdout + r.stderr)[-500:]}
            for line in reversed(r.stdout.splitlines()):
                line = line.strip()
                if line.startswith("{") and "frames_keyed" in line:
                    res = json.loads(line)
                    break
            res.update({"video": vid, "model": "kiriko", "out": out,
                        "size_bytes": os.path.getsize(out) if os.path.exists(out) else None,
                        "rc": r.returncode})
        except subprocess.TimeoutExpired:
            res = {"video": vid, "model": "kiriko", "out": out, "size_bytes": None,
                   "rc": "timeout", "error": "Blender bake exceeded 1200s, killed"}
        log = [e for e in log if not (e.get("video") == vid and e.get("model") == "kiriko")]
        log.append(res)
        json.dump(log, open(LOG, "w"), indent=1)
        print(f"  -> {res}", flush=True)
    print("BAKE DONE")

if __name__ == "__main__":
    main()
