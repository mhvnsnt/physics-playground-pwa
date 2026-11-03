#!/usr/bin/env python3
"""Append videos 15-58 to motion-notes.json from batch results JSONs.
Motion text is derived ONLY from measured pose stats + owner/caption.
Failed videos get an entry with status failed + exact error (no motion invented).
Does NOT overwrite existing 1-14 entries; skips numbers already present."""
import json, os
BASE = os.path.dirname(os.path.abspath(__file__))
NOTES = os.path.join(BASE, "motion-notes.json")
notes = json.load(open(NOTES))
have = {v["n"] for v in notes["videos"]}

def fps_of(r):
    rf = r.get("r_frame_rate") or ""
    try:
        a, b = rf.split("/")
        return round(int(a) / int(b)) if int(b) else None
    except Exception:
        return None

def describe(rec):
    """Plain, measured description: ranges/sds only, no invented dance moves."""
    s = rec.get("pose_stats") or {}
    hx, hy, dy, hw = s.get("hip_cx") or {}, s.get("hip_cy") or {}, s.get("sh_hip_dy") or {}, s.get("hip_width") or {}
    parts = []
    if hx:
        parts.append(f"hip centre x {hx['min']}-{hx['max']} (sd {hx['sd']}) — lateral travel")
    if hy:
        parts.append(f"hip centre y {hy['min']}-{hy['max']} (sd {hy['sd']}) — vertical bounce")
    if dy:
        parts.append(f"shoulder-minus-hip vertical {dy['min']} to {dy['max']} (sd {dy['sd']}) — torso length in frame changes as the torso bends/leans")
    if hw:
        parts.append(f"hip width {hw['min']}-{hw['max']} (sd {hw['sd']}) — stance width in frame")
    det = s.get("detected_pct_filtered")
    if det is not None and det < 90:
        parts.append(f"WARNING: only {det}% of sampled frames passed the 0-1 outlier filter — filter before retarget and check for tracker misses / camera moves / other people in frame; single-pose tracker follows one person only")
    parts.append("Jiggle note: hip-centre oscillation only — skeleton joints do NOT measure soft-tissue jiggle in mm; drive butt/thigh jiggle chains from hip-centre oscillation with lag/settle on retarget.")
    parts.append("Retarget: 2D-proxy, rotations for spine/chest/neck/head and leg bones, location only for hips/root, baked, labelled RETARGETED; arm bones are NOT driven in these clips because the pose CSVs have no elbow/wrist columns (see track.py keys) — arms stay near rest pose unless a later full-landmark re-track is done.")
    return " ".join(parts)

added, failed = [], []
for fname in ["batch15_34_results.json", "batch35_58_results.json"]:
    data = json.load(open(os.path.join(BASE, fname)))
    for rec in data:
        n = rec["video"]
        if n in have:
            continue
        have.add(n)
        if rec["status"] == "downloaded_tracked":
            s = rec["pose_stats"]
            entry = {
                "n": n, "share": rec["share"], "canonical": rec.get("canonical"),
                "owner": rec.get("owner"), "caption": rec.get("caption") or "",
                "duration_s": rec.get("duration_s"), "size_bytes": rec.get("size_bytes"),
                "fps": fps_of(rec), "resolution": f"{rec.get('width')}x{rec.get('height')}",
                "codec": rec.get("codec"), "file": rec.get("file"),
                "pose_csv": rec.get("pose_csv"), "pose_sampled": s.get("sampled_total"),
                "pose_detected_pct": s.get("detected_pct_filtered"),
                "motion": describe(rec),
                "label": "Video Physics Motion Study (15-58 batch)",
                "status": "downloaded_tracked",
            }
            added.append(n)
        else:
            entry = {
                "n": n, "share": rec["share"], "canonical": rec.get("canonical"),
                "owner": rec.get("owner"), "caption": rec.get("caption") or "",
                "status": "download_failed", "error": rec.get("error"),
                "label": "Video Physics Motion Study (15-58 batch)",
                "motion": "NOT TRACKED — download failed, no file, no pose track, no motion notes. Do not claim a clip for this video.",
            }
            failed.append(n)
        notes["videos"].append(entry)
notes["videos"].sort(key=lambda v: v["n"])
json.dump(notes, open(NOTES, "w"), indent=1)
print(f"added tracked: {added}")
print(f"added failed: {failed}")
print(f"total videos in notes now: {len(notes['videos'])}")
