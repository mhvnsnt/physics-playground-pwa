"""Top-100 scan: measured pose/face/hands coverage per TRACKED video, from disk.

Sources, in priority order per video:
 1. motion-notes JSON track_counts in ~/workspace/video-mocap/videoNNN/
 2. face-mocap summary JSON in ~/workspace/video-mocap/face-mocap/ (sampled 10 fps)
 3. index fields (track_counts / tracks / pose_detect_rate / face)
 4. direct CSV detected-column counts in videoNNN/ (pose, face_mesh, hands)
Frames N is taken from the same source as the rates where possible.
Output: scan_coverage-v2.csv with a source tag per video, so nothing is
presented as measured when it was only copied from the index.
"""
import csv, glob, json, os, re
from pathlib import Path

BASE = Path.home() / "workspace"
IDX = json.load(open(BASE / "mocap-library" / "MASTER-INDEX.json"))
VIDS = IDX["videos"]
VM = BASE / "video-mocap"
FM = VM / "face-mocap"


def as_count(v):
    """Parse a count that may be int, float, or a 'detected/total' string."""
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return int(v)
    if isinstance(v, str):
        v = v.strip()
        if "/" in v:
            try:
                return int(v.split("/", 1)[0])
            except ValueError:
                return None
        try:
            return int(float(v))
        except ValueError:
            return None
    return None

def count_detected(path):
    """Return (rows, detected) reading only frame,t,detected columns fast."""
    rows = det = 0
    with open(path, newline="") as f:
        r = csv.reader(f)
        header = next(r, None)
        if not header or "detected" not in header:
            return None
        di = header.index("detected")
        for row in r:
            if len(row) <= di:
                continue
            rows += 1
            try:
                if float(row[di]) >= 1:
                    det += 1
            except ValueError:
                if row[di].strip() in ("1", "True", "true"):
                    det += 1
    return rows, det

def find_csv(folder, kinds):
    out = {}
    for p in folder.glob("*.csv"):
        name = p.name.lower()
        for k, pats in kinds.items():
            if k not in out and any(pat in name for pat in pats):
                out[k] = p
    return out

KINDS = {
    "pose": ["pose"],
    "face": ["face_mesh", "face.csv", "_face_"],
    "hands": ["hands"],
    "body": ["body_params", "bodyparams"],
    "eyes": ["eyes_lips", "eye", "lip"],
    "blend": ["blendshape"],
}

def scan_one(e):
    n = e["video"]
    folder = None
    for cand in (VM / f"video{n}", VM / f"video{n:03d}"):
        if cand.is_dir():
            folder = cand; break
    if folder is None:
        folder = VM / f"video{n}"
    rec = {"video": n, "owner": e.get("owner") or "", "page": e.get("page") or "",
           "status": e.get("status"), "motion_type": e.get("motion_type_derived") or "",
           "motion_label": e.get("motion_label") or "", "source": "", "frames": None,
           "pose": None, "face": None, "hands": None,
           "pose_rate": None, "face_rate": None, "hands_rate": None,
           "body_rows": None, "eyes_rows": None, "blend_rows": None,
           "blend_maxima": "", "segments": "", "notes": ""}
    # 1. motion-notes track_counts
    mn = None
    if folder.is_dir():
        for p in folder.glob("*motion_notes.json"):
            try:
                mn = json.load(open(p)); break
            except Exception:
                pass
    if mn:
        tc = mn.get("track_counts") or {}
        tr = mn.get("tracks") or {}
        frames = as_count(tc.get("frames")) or as_count(tr.get("frames")) or as_count(mn.get("frames"))
        if frames:
            rec["frames"] = int(frames)
            rec["source"] = "motion-notes track_counts"
            if tc.get("pose") is not None:
                rec["pose"] = as_count(tc["pose"]); rec["pose_rate"] = rec["pose"] / frames
            if tc.get("face_mesh") is not None:
                rec["face"] = as_count(tc["face_mesh"]); rec["face_rate"] = rec["face"] / frames
            elif tc.get("face") is not None:
                rec["face"] = as_count(tc["face"]); rec["face_rate"] = rec["face"] / frames
            if tc.get("hands") is not None:
                rec["hands"] = as_count(tc["hands"]); rec["hands_rate"] = rec["hands"] / frames
            rec["body_rows"] = tc.get("body_rows")
            bm = mn.get("blendshape_maxima") or {}
            rec["blend_maxima"] = "; ".join(f"{k}:{v.get('max'):.2f}" for k, v in bm.items()
                                            if isinstance(v, dict) and v.get("max", 0) >= 0.7)
            seg = mn.get("segments") or mn.get("shot_split")
            rec["segments"] = str(seg)[:200] if seg else ""
            if rec["pose_rate"] is not None and rec["face_rate"] is not None and rec["hands_rate"] is not None:
                return rec
    # 2. face-mocap summary (sampled 10 fps, back catalog 1-130)
    fm = None
    for p in FM.glob(f"v{n:03d}_*_summary.json"):
        try:
            fm = json.load(open(p)); break
        except Exception:
            pass
    if fm:
        sf = fm.get("sampled_frames")
        if sf:
            rec["frames"] = int(round(sf * 3))  # sampled every 3rd frame
            rec["source"] = (rec["source"] + "+face-mocap summary (sampled 10fps)" if rec["source"] else "face-mocap summary (sampled 10fps)")
            if rec["pose_rate"] is None and fm.get("pose_detect_rate") is not None:
                rec["pose_rate"] = float(fm["pose_detect_rate"]); rec["pose"] = int(round(rec["pose_rate"] * sf))
            if rec["face_rate"] is None and fm.get("face_detect_rate") is not None:
                rec["face_rate"] = float(fm["face_detect_rate"]); rec["face"] = int(round(rec["face_rate"] * sf))
            if rec["hands_rate"] is None and fm.get("hands_any_rate") is not None:
                rec["hands_rate"] = float(fm["hands_any_rate"]); rec["hands"] = int(round(rec["hands_rate"] * sf))
            rec["notes"] = "sampled rates; frames approx (sampled*3)"
    # 3/4. direct CSV counts in video folder
    if folder.is_dir():
        csvs = find_csv(folder, KINDS)
        counted = {}
        for k, p in csvs.items():
            try:
                counted[k] = count_detected(p)
            except Exception:
                pass
        if counted:
            # frames from pose csv rows if unknown
            if rec["frames"] is None and "pose" in counted and counted["pose"]:
                rec["frames"] = counted["pose"][0]
            if rec["frames"]:
                for k, key in (("pose", "pose"), ("face", "face"), ("hands", "hands")):
                    if rec[f"{key}_rate"] is None and k in counted and counted[k]:
                        rows, det = counted[k]
                        # use that file's own row count as denominator when frames differ (sampled)
                        rec[key] = det
                        rec[f"{key}_rate"] = det / rows if rows else None
                rec["body_rows"] = (counted.get("body") or (None, None))[0]
                rec["eyes_rows"] = (counted.get("eyes") or (None, None))[0]
                rec["blend_rows"] = (counted.get("blend") or (None, None))[0]
                rec["source"] = (rec["source"] + "+CSV detected counts" if rec["source"] else "CSV detected counts")
    # 3. index fallback (labelled as such)
    if rec["pose_rate"] is None or rec["face_rate"] is None or rec["hands_rate"] is None:
        tc = e.get("track_counts") or {}
        tr = e.get("tracks") or {}
        if rec["frames"] is None and (e.get("frames") or tc.get("frames")):
            rec["frames"] = int(e.get("frames") or tc.get("frames"))
        if rec["frames"]:
            src = tc or tr
            for key, names in (("pose", ["pose", "pose_rows"]), ("face", ["face_mesh", "face"]), ("hands", ["hands", "hands_frames"])):
                if rec[f"{key}_rate"] is None:
                    for nm in names:
                        if src.get(nm) is not None and as_count(src[nm]) is not None:
                            rec[key] = as_count(src[nm]); rec[f"{key}_rate"] = rec[key] / rec["frames"]; break
            if rec["pose_rate"] is None and e.get("pose_detect_rate") is not None:
                rec["pose_rate"] = float(e["pose_detect_rate"])
                rec["pose"] = int(round(rec["pose_rate"] * rec["frames"]))
            if rec["face_rate"] is None and isinstance(e.get("face"), dict):
                fr = e["face"].get("detect_rate") or e["face"].get("rate")
                if fr is not None:
                    rec["face_rate"] = float(fr); rec["face"] = int(round(fr * rec["frames"]))
            if rec["pose_rate"] is not None or rec["face_rate"] is not None or rec["hands_rate"] is not None:
                rec["source"] = (rec["source"] + "+index fallback" if rec["source"] else "index fallback")
    if not rec["source"]:
        rec["source"] = "UNVERIFIED — no motion-notes, no face-mocap summary, no CSVs, no index counts"
    return rec

rows = [scan_one(e) for e in VIDS if e.get("status") == "TRACKED"]
out = BASE / "top100-work" / "scan_coverage-v2.csv"
with open(out, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    for r in rows:
        w.writerow(r)
complete = sum(1 for r in rows if r["pose_rate"] is not None and r["face_rate"] is not None and r["hands_rate"] is not None)
print(f"tracked scanned: {len(rows)}, all-three-rates: {complete}, unverified: {sum(1 for r in rows if r['source'].startswith('UNVERIFIED'))}")
import collections
print(collections.Counter(r["source"] for r in rows))
print("wrote", out)
