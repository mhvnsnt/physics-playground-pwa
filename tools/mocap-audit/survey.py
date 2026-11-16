#!/usr/bin/env python3
"""Survey the mocap library: index vs disk inventory.
Writes survey.json in the audit dir. Read-only; never touches MASTER-INDEX.json.
"""
import json, os, re, glob, csv, sys
from collections import Counter, defaultdict

VM = "/home/hatch/workspace/video-mocap"
IDX = "/home/hatch/workspace/mocap-library/MASTER-INDEX.json"
OUT = "/home/hatch/workspace/video-mocap-audit/survey.json"

def csv_rows(path):
    """Return (n_rows, n_detected) for a CSV with a 'detected' column; n_detected None if no such column."""
    try:
        with open(path, newline="") as f:
            r = csv.DictReader(f)
            n = 0; det = 0; has = "detected" in (r.fieldnames or [])
            for row in r:
                n += 1
                if has and str(row.get("detected", "0")) == "1":
                    det += 1
            return n, (det if has else None)
    except Exception as e:
        return None, None

def classify_folder(num, folder):
    rec = {"num": num, "folder": os.path.basename(folder), "files": {}}
    n3 = f"{num:03d}"  # folder files are zero-padded: v006_pose.csv, v006.mp4
    try:
        names = os.listdir(folder)
    except Exception:
        return rec
    # mp4s
    mp4s = [n for n in names if n.endswith(".mp4")]
    rec["mp4s"] = mp4s
    rec["has_mp4"] = any(re.match(rf"v{n3}(_h264)?\.mp4$", n) for n in mp4s)
    rec["has_h264"] = any(n == f"v{n3}_h264.mp4" for n in mp4s)
    # overlays
    ov = []
    for n in mp4s:
        if "overlay" in n:
            ov.append(n)
    ovdir = os.path.join(folder, "overlays")
    if os.path.isdir(ovdir):
        ov += ["overlays/" + n for n in os.listdir(ovdir) if n.endswith(".mp4")]
    rec["overlays"] = ov
    # csvs
    for kind, pat in [
        ("pose", rf"v{n3}_pose(_05)?\.csv$"),
        ("face_mesh", rf"v{n3}_face_mesh(_05)?\.csv$"),
        ("face_blendshapes", rf"v{n3}_face_blendshapes(_05)?\.csv$"),
        ("eyes_lips", rf"v{n3}_eyes_lips(_05)?\.csv$"),
        ("hands", rf"v{n3}_hands(_05)?\.csv$"),
        ("body_params", rf"v{n3}_body_params(_05)?\.csv$"),
        ("body_regions", rf"v{n3}_body_regions(_05)?\.csv$"),
    ]:
        hits = [n for n in names if re.match(pat, n)]
        info = None
        for h in hits:
            # prefer the non-_05 (latest) file
            if "_05" not in h:
                info = h
        if info is None and hits:
            info = hits[0]
        if info:
            rows, det = csv_rows(os.path.join(folder, info))
            rec["files"][kind] = {"file": info, "rows": rows, "detected": det}
    # docs / jsons
    for doc in ["REPORT.md", "FAILED.md", "STATUS.md", "INDEX-UPDATE.md", "CORRECTION.md"]:
        rec["files"][doc] = doc in names
    for j in ["video%s_motion_notes.json", "stats%s.json", "segments.json",
              "v%s_lockon_check.json", "v%s_face_peaks.json", "v%s_jiggle_summary.json"]:
        try:
            name = j % n3
        except TypeError:
            name = j
        if name in names:
            rec["files"][name] = True
    rec["has_track_script"] = any(re.match(rf"track{n3}(_\w+)?\.py$", n) for n in names)
    rec["has_overlay_script"] = any(n.startswith("overlay") and n.endswith(".py") for n in names)
    return rec

def main():
    idx = json.load(open(IDX))
    entries = {}
    null_entries = []
    for e in idx["videos"]:
        if e.get("video") is None:
            null_entries.append(e)
        else:
            entries[e["video"]] = e
    # batch results -> number -> record (for flat files)
    batchmap = {}
    for f in glob.glob(os.path.join(VM, "batch*_results.json")):
        try:
            data = json.load(open(f))
        except Exception:
            continue
        if isinstance(data, list):
            for r in data:
                if isinstance(r, dict) and r.get("video") is not None:
                    batchmap.setdefault(r["video"], r)
    # folders
    folders = {}
    for d in sorted(glob.glob(os.path.join(VM, "video[0-9]*"))):
        base = os.path.basename(d)
        m = re.match(r"video(\d+)$", base)
        if m and os.path.isdir(d):
            folders[int(m.group(1))] = d
    survey = {"index": {}, "folders": {}, "flat": {}, "unmapped_flat": [], "null_index_entries": null_entries}
    for num, e in sorted(entries.items()):
        survey["index"][num] = {
            "status": e.get("status"),
            "owner": e.get("owner"),
            "canonical": e.get("canonical_url"),
            "share": e.get("share_url"),
            "download_error": e.get("download_error"),
            "motion": e.get("motion_type_derived"),
            "has_retarget": bool(e.get("retarget_clips")),
            "retarget_models": sorted({c.get("model") for c in e.get("retarget_clips", []) if c.get("model")}),
            "mp4_field": e.get("mp4"),
            "in_batchmap": num in batchmap,
            "batch_status": batchmap.get(num, {}).get("status"),
            "batch_pose_csv": batchmap.get(num, {}).get("pose_csv"),
            "batch_w": batchmap.get(num, {}).get("width"),
            "batch_h": batchmap.get(num, {}).get("height"),
        }
    for num, d in sorted(folders.items()):
        survey["folders"][num] = classify_folder(num, d)
    # flat root files
    flat_pose = {}
    flat_other = defaultdict(list)
    for n in sorted(os.listdir(VM)):
        p = os.path.join(VM, n)
        if not os.path.isfile(p):
            continue
        if n.endswith("_pose.csv"):
            m = re.match(r"v(\d+)[-_]", n)
            if m:
                flat_pose[int(m.group(1))] = n
            else:
                # try batchmap by basename
                hit = None
                for num, r in batchmap.items():
                    if r.get("pose_csv") == n:
                        hit = num; break
                if hit is not None:
                    flat_pose[hit] = n
                else:
                    survey["unmapped_flat"].append(n)
        elif n.endswith((".mp4",)):
            m = re.match(r"v(\d+)[-_]", n)
            if m:
                flat_other[int(m.group(1))].append(n)
            else:
                survey["unmapped_flat"].append(n)
    survey["flat_pose_csv"] = {str(k): v for k, v in flat_pose.items()}
    survey["flat_mp4"] = {str(k): v for k, v in flat_other.items()}
    # flat pose csv row counts
    survey["flat_pose_rows"] = {}
    for num, name in flat_pose.items():
        rows, det = csv_rows(os.path.join(VM, name))
        survey["flat_pose_rows"][num] = {"file": name, "rows": rows, "detected": det}
    json.dump(survey, open(OUT, "w"), indent=1, default=str)
    print("wrote", OUT)
    print("index entries:", len(entries), "null:", len(null_entries))
    print("folders:", len(folders))
    print("flat pose csvs mapped:", len(flat_pose), "unmapped flat files:", len(survey["unmapped_flat"]))
    st = Counter(e["status"] for e in entries.values())
    print("index status:", dict(st))

if __name__ == "__main__":
    main()
