#!/usr/bin/env python3
"""Fix-up for Step 2 sidecars (staged only, edits only files this pass wrote).
1. Absurd scene-cut lists -> detector-unreliable, segment map OWED.
2. Volume proxy fallback without the seg_detected filter.
Patches top100-study-raw.json to match.
"""
import csv, json
from pathlib import Path
import numpy as np

BASE = Path.home() / "workspace"
VM = BASE / "video-mocap"
RAW = BASE / "top100-work" / "top100-study-raw.json"
rows = json.load(open(RAW))
fixed_cuts, fixed_vol = [], []

for r in rows:
    f = VM / r["folder"]
    sg_path = f / r["sidecars"]["segments_file"]
    if sg_path.exists():
        d = json.load(open(sg_path))
        cuts = d.get("cuts") or []
        n = r["frames"]
        if len(cuts) > max(10, n // 30):
            d["status"] = "DETECTOR-UNRELIABLE"
            d["cuts_raw_flagged"] = cuts
            d["cuts"] = []
            d["segments"] = []
            d["note"] = (f"ffmpeg gt(scene,0.35) flagged {len(cuts)} frames in a {n}-frame clip "
                         "(nearly every frame — flashing/light changes, not cuts). Segment map OWED "
                         "pending contact-sheet review; never guessed from the flagged list.")
            json.dump(d, open(sg_path, "w"), indent=1)
            r["cuts_new"] = []
            r["cuts_unreliable"] = True
            r["cuts_raw_flagged_count"] = len(cuts)
            fixed_cuts.append((r["rank"], r["folder"], len(cuts), n))
    jv_path = f / r["sidecars"]["jiggle_volume_file"]
    vol = r.get("volume_proxy") or {}
    if jv_path.exists() and (vol.get("n_frames") in (0, None)):
        body_p = None
        for p in f.glob("*body_params.csv"):
            if "ckpt" not in p.name and "_c1" not in p.name:
                body_p = p; break
        if body_p is not None:
            with open(body_p, newline="") as fh:
                rdr = csv.reader(fh); hdr = next(rdr)
                cols = [c for c in ("hip_width_mask_norm","waist_width_mask_norm","chest_width_mask_norm","shoulder_width_mask_norm") if c in hdr]
                idx = {c: hdr.index(c) for c in cols}
                series = {c: [] for c in cols}
                for row in rdr:
                    for c, i in idx.items():
                        try: series[c].append(float(row[i]) if row[i] != "" else float("nan"))
                        except Exception: series[c].append(float("nan"))
            arrs = [np.array(v, dtype=float) for v in series.values() if v]
            if arrs:
                m = np.nanmean(np.vstack(arrs), axis=0); m = m[~np.isnan(m)]
                if len(m) >= 30:
                    new_vol = {"mean": round(float(m.mean()), 5), "std": round(float(m.std()), 5),
                               "n_frames": int(len(m)),
                               "note": "RELATIVE index from 2D mask widths only; NOT litres/cm/kg. Recomputed without the seg_detected filter (mask columns carry values on seg==0 rows for this clip)."}
                    d = json.load(open(jv_path))
                    d["volume_proxy"] = new_vol
                    json.dump(d, open(jv_path, "w"), indent=1)
                    r["volume_proxy"] = new_vol
                    fixed_vol.append((r["rank"], r["folder"], int(len(m))))
json.dump(rows, open(RAW, "w"), indent=1)
print("fixed cuts:", fixed_cuts)
print("fixed volume:", fixed_vol)
