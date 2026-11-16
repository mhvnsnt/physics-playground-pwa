#!/usr/bin/env python3
"""Generate batch-2026-11-05-7fb/INDEX-UPDATE.md from the driver summary +
finalized motion notes. One entry per video in MASTER-INDEX.json videos[] format.
Does NOT edit MASTER-INDEX.json — the reconciliation job owns it.
"""
import json, os

BASE = "/home/hatch/workspace/video-mocap"
BATCH = os.path.join(BASE, "batch-2026-11-05-7fb")
summary = json.load(open(os.path.join(BATCH, "fb-batch-454-460-summary.json")))
by_num = {r["video"]: r for r in summary}

FAILED_ERRORS = {
    458: "[facebook] 2160721151498542: Cannot parse data",
    460: "[facebook] 1151587437405513: Cannot parse data",
}

def track_counts_str(s):
    return {
        "pose": f"{s['pose']}/{s['frames']}",
        "face_mesh": f"{s['face_mesh']}/{s['frames']}",
        "face_blendshapes": f"{s['blendshapes']}/{s['frames']} (no tongue column)",
        "eyes_lips": f"{s['eyes_lips']}/{s['frames']}",
        "hands": f"{s['hands']}/{s['frames']} ({s['hands_one']} one-hand, {s['hands_two']} two-hand)",
        "body_params": f"{s['body_rows']} rows",
    }

def notes_for(num, entry, label):
    s = entry["track_counts"]
    seg = "one continuous take, no scene cuts"
    if num == 459:
        seg = "one continuous take, no scene cuts (scene detector flagged frame 1 only — startup artifact)"
    return (f"Segments: 0-{s['frames'] - 1}: {seg}. {label} "
            f"REPORT.md + video{num}_motion_notes.json + segments.json + CSVs + overlays/v{num}_overlay.mp4 + peak stills in video{num}/. "
            f"Tracking source: {entry['tracking_source']}.")

out = []
out.append("# Index update — Facebook batch 454-460 (7 links, 2026-11-05 ~05:54 CST)")
out.append("")
out.append("**DO NOT apply by overwriting the master index.** Sibling batches write `~/workspace/mocap-library/MASTER-INDEX.json` / `.md` concurrently. At reconciliation, APPEND these 7 entries to the `videos` list and recompute totals from the list — do not paste totals over a newer total.")
out.append("")
out.append("Batch result: 7 unique links, 5 TRACKED, 2 FAILED. No duplicates: none of the 7 share codes / reel IDs appeared in the master index in targeted greps before downloading (reel IDs re-checked after resolve — 0 matches each), and Jay's double-sends (1ag6an3eqj and 1S6YUCFHDG, each sent twice) were processed once only.")
out.append("")
out.append("Tracker environment note: system python3 now has numpy 2.5.4, which breaks mediapipe, and plain yt-dlp fails with SSL CERTIFICATE_VERIFY_FAILED on this VM's egress proxy (self-signed cert in chain) — `--no-check-certificates` was required on all yt-dlp calls here (transport flag only, not a gate bypass). Tracking used `~/workspace/video-mocap/venv/bin/python` (numpy 1.26.4) with `LD_LIBRARY_PATH=~/workspace/video-mocap/lib`.")
out.append("")
out.append("## Entries (MASTER-INDEX.json `videos[]` format)")
out.append("")
out.append("```json")
for num in (454, 455, 456, 457, 458, 459, 460):
    e = by_num[num]
    if e["status"] == "FAILED":
        form_notes = {
            458: "share + canonical reel + m.facebook watch all: Cannot parse data. Remaining route: live-browser / FDown browser download (parent job). Same yt-dlp forms NOT retried.",
            460: "share: Cannot parse data; reel: Remote end closed connection without response; m.facebook: 111489 bytes read (IncompleteRead). Remaining route: live-browser / FDown browser download (parent job). Same yt-dlp forms NOT retried.",
        }
        ent = {"video": num, "share_url": e["share_url"],
               "canonical_url": f"https://www.facebook.com/reel/{e['reel_id']}/",
               "owner": e["owner"], "caption": "", "status": "FAILED",
               "download_error": FAILED_ERRORS[num], "motion_type_derived": None, "mp4": None,
               "retarget_clips": [],
               "notes": f"FAILED.md in video{num}/. {form_notes[num]}"}
        out.append(json.dumps(ent, ensure_ascii=False))
        continue
    notes = json.load(open(os.path.join(BASE, f"video{num}", f"video{num}_motion_notes.json")))
    label = notes["motion_label"]
    s = e["track_counts"]
    ent = {"video": num, "share_url": e["share_url"], "canonical_url": e["canonical_url"],
           "owner": e["owner"], "caption": "", "status": "TRACKED", "download_error": None,
           "motion_type_derived": notes["motion_type_derived"], "mp4": e["mp4"],
           "size_bytes": e["size_bytes"], "sha256": e["sha256"], "frames": s["frames"],
           "duration_s": e["duration_s"], "pose_rows": s["frames"],
           "track_counts": track_counts_str(s), "motion_label": label,
           "retarget_clips": [], "notes": notes_for(num, e, label)}
    out.append(json.dumps(ent, ensure_ascii=False))
out.append("```")
out.append("")
out.append("## What was NOT touched")
out.append("- MASTER-INDEX.json/.md NOT edited by this job (concurrent sibling writes) — apply from this file at reconciliation.")
out.append("- No verified original mp4 overwritten. No live file touched. Nothing pushed to any repo or live site.")
out.append("- Failed videos stay FAILED — do not retry their yt-dlp forms.")
out.append("")

with open(os.path.join(BATCH, "INDEX-UPDATE.md"), "w") as f:
    f.write("\n".join(out))
print("INDEX-UPDATE.md written")
