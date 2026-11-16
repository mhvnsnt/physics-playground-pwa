#!/usr/bin/env python3
"""Merge range-part CSVs into final vNNN_*.csv. Fails loudly on any frame gap."""
import csv, os, sys
VM = "/home/hatch/workspace/video-mocap"
KINDS = ["pose", "face_mesh", "face_blendshapes", "eyes_lips", "hands", "body_params"]
def merge(n, parts):
    d = os.path.join(VM, f"video{n}")
    for kind in KINDS:
        rows, header = [], None
        for p in parts:
            path = os.path.join(d, f"{p}_{kind}.csv")
            with open(path, newline="") as f:
                r = csv.DictReader(f)
                if header is None: header = r.fieldnames
                else:
                    # union: keep first header order, append any new cols
                    for c in r.fieldnames:
                        if c not in header: header.append(c)
                rows.extend(r)
        frames = [int(r["frame"]) for r in rows]
        if frames != list(range(len(frames))):
            print(f"FAIL v{n} {kind}: frames not continuous 0..{len(frames)-1} (got {len(frames)} rows, first={frames[:3]}, last={frames[-3:]})")
            return False
        out = os.path.join(d, f"v{n}_{kind}.csv")
        with open(out, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=header); w.writeheader()
            for r in rows: w.writerow({k: r.get(k, "") for k in header})
        print(f"v{n}_{kind}.csv: {len(rows)} rows OK")
    return True
if __name__ == "__main__":
    n = sys.argv[1]; parts = sys.argv[2:]
    ok = merge(n, parts)
    sys.exit(0 if ok else 1)
