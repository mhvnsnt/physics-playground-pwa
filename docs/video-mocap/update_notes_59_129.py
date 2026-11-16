#!/usr/bin/env python3
"""Update motion-notes.json from all 59-129 batch results (second pass).
- Appends videos not yet in notes (e.g. 71 after its fix, 93-100 after retry).
- Updates in place any notes entry whose results status flipped failed->tracked
  (e.g. 86-92 if the network retry succeeds) — same schema as append script.
- Never duplicates an n, never touches 1-58 entries, never downgrades tracked->failed.
Usage: python3 update_notes_59_129.py
"""
import json, os
BASE = os.path.dirname(os.path.abspath(__file__))
NOTES = os.path.join(BASE, "motion-notes.json")
notes = json.load(open(NOTES))
by_n = {v["n"]: v for v in notes["videos"]}

def fps_of(r):
    rf = r.get("r_frame_rate") or ""
    try:
        a, b = rf.split("/")
        return round(int(a) / int(b)) if int(b) else None
    except Exception:
        return None

def describe(rec):
    s = rec.get("pose_stats") or {}
    hx, hy, dy, hw = s.get("hip_cx") or {}, s.get("hip_cy") or {}, s.get("sh_hip_dy") or {}, s.get("hip_width") or {}
    parts = []
    if hx: parts.append(f"hip centre x {hx['min']}-{hx['max']} (sd {hx['sd']}) — lateral travel")
    if hy: parts.append(f"hip centre y {hy['min']}-{hy['max']} (sd {hy['sd']}) — vertical bounce")
    if dy: parts.append(f"shoulder-minus-hip vertical {dy['min']} to {dy['max']} (sd {dy['sd']}) — torso length in frame changes as the torso bends/leans")
    if hw: parts.append(f"hip width {hw['min']}-{hw['max']} (sd {hw['sd']}) — stance width in frame")
    det = s.get("detected_pct_filtered")
    if det is not None and det < 90:
        parts.append(f"WARNING: only {det}% of sampled frames passed the 0-1 outlier filter — filter before retarget and check for tracker misses / camera moves / other people in frame; single-pose tracker follows one person only")
    parts.append("Jiggle note: hip-centre oscillation only — skeleton joints do NOT measure soft-tissue jiggle in mm; drive butt/thigh jiggle chains from hip-centre oscillation with lag/settle on retarget.")
    parts.append("Retarget: 2D-proxy, rotations for spine/chest/neck/head and leg bones, location only for hips/root, baked, labelled RETARGETED; arm bones are NOT driven in these clips because the pose CSVs have no elbow/wrist columns (see track.py keys) — arms stay near rest pose unless a later full-landmark re-track is done.")
    return " ".join(parts)

FILES = [("batch59_100_results.json", "Video Physics Motion Study (09:12/09:14/09:18 batches)"),
         ("batch101_105_results.json", "Video Physics Motion Study (13:04 batch)"),
         ("batch106_115_results.json", "Video Physics Motion Study (13:08 batch)"),
         ("batch116_120_results.json", "Video Physics Motion Study (13:57 batch 3)"),
         ("batch121_124_results.json", "Video Physics Motion Study (14:15 batch 4)"),
         ("batch125_results.json", "Video Physics Motion Study (14:17 single)"),
         ("batch126_129_results.json", "Video Physics Motion Study (14:33 batch 5)")]
added, updated, unchanged = [], [], 0
for fname, label in FILES:
    path = os.path.join(BASE, fname)
    if not os.path.exists(path):
        continue
    for rec in json.load(open(path)):
        n = rec["video"]
        if rec["status"] == "downloaded_tracked":
            s = rec["pose_stats"]
            entry = {"n": n, "share": rec["share"], "canonical": rec.get("canonical"),
                     "owner": rec.get("owner"), "caption": rec.get("caption") or "",
                     "duration_s": rec.get("duration_s"), "size_bytes": rec.get("size_bytes"),
                     "fps": fps_of(rec), "resolution": f"{rec.get('width')}x{rec.get('height')}",
                     "codec": rec.get("codec"), "file": rec.get("file"),
                     "pose_csv": rec.get("pose_csv"), "pose_sampled": s.get("sampled_total"),
                     "pose_detected_pct": s.get("detected_pct_filtered"),
                     "motion": describe(rec), "label": label, "status": "downloaded_tracked"}
            if n not in by_n:
                notes["videos"].append(entry); by_n[n] = entry; added.append(n)
            elif by_n[n].get("status") != "downloaded_tracked":
                by_n[n].update(entry); updated.append(n)
            else:
                unchanged += 1
        else:
            if n not in by_n:
                entry = {"n": n, "share": rec["share"], "canonical": rec.get("canonical"),
                         "owner": rec.get("owner"), "caption": rec.get("caption") or "",
                         "status": "download_failed", "error": rec.get("error"), "label": label,
                         "motion": "NOT TRACKED — download failed, no file, no pose track, no motion notes. Do not claim a clip for this video."}
                notes["videos"].append(entry); by_n[n] = entry; added.append(n)
            else:
                unchanged += 1
notes["videos"].sort(key=lambda v: v["n"])
json.dump(notes, open(NOTES, "w"), indent=1)
print(f"added: {added}")
print(f"updated failed->tracked: {updated}")
print(f"unchanged: {unchanged}")
print(f"total videos in notes now: {len(notes['videos'])}")
