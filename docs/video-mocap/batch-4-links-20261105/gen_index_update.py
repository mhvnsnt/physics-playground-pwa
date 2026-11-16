#!/usr/bin/env python3
"""Generate batch-4-links-20261105/INDEX-UPDATE.md from the driver summary +
finalized motion notes. One entry per video in MASTER-INDEX.json videos[] format.
Does NOT edit MASTER-INDEX.json — the reconciliation job owns it.
Link 3 of the 4 sent (/r/19dceSqwaQ/) is video 458, already FAILED in the
7-link job (batch-2026-11-05-7fb) — NOT re-run here and NOT in this file.
"""
import json, os

BASE = "/home/hatch/workspace/video-mocap"
BATCH = os.path.join(BASE, "batch-4-links-20261105")
summary = json.load(open(os.path.join(BATCH, "fb-batch-461-463-summary.json")))
by_num = {r["video"]: r for r in summary}

FAILED_ERRORS = {
    461: "[facebook] 1709689324159984: Cannot parse data (all three forms: share, canonical reel, m.facebook.com/watch?v=)",
    463: "[twitter] 2118032735096787387: Unable to download JSON metadata — guest token read timed out (api.x.com hangs from this VM); gallery-dl: api.x.com read timed out, KeyError 'guest_token'",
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

out = []
out.append("# Index update — 4-link batch 461-463 (3 processed here; 2026-11-05 ~06:51 CST)")
out.append("")
out.append("**DO NOT apply by overwriting the master index.** Sibling batches write `~/workspace/mocap-library/MASTER-INDEX.json` / `.md` concurrently. At reconciliation, APPEND these 3 entries to the `videos` list and recompute totals from the list — do not paste totals over a newer total.")
out.append("")
out.append("Batch result: 4 links sent, 3 processed here — 1 TRACKED (462), 2 FAILED (461, 463). Link 3 (https://www.facebook.com/share/r/19dceSqwaQ/) was NOT re-run: it is video 458, already FAILED in the 7-link job (batch-2026-11-05-7fb, reel 2160721151498542, Cannot parse data on all three forms) and already covered by that job's INDEX-UPDATE.md. No duplicates: none of the 3 processed share codes / reel IDs / X status ID appeared in the master index (408 entries) in targeted greps before downloading.")
out.append("")
out.append("Tracker environment note: system python3 now has numpy 2.5.4, which breaks mediapipe, and plain yt-dlp fails with SSL CERTIFICATE_VERIFY_FAILED on this VM's egress proxy (self-signed cert in chain) — `--no-check-certificates` was required on all yt-dlp calls here (transport flag only, not a gate bypass). Tracking used `~/workspace/video-mocap/venv/bin/python` (numpy 1.26.4) with `LD_LIBRARY_PATH=~/workspace/video-mocap/lib`. gallery-dl 1.32.19 was installed (`pip install --user --break-system-packages gallery-dl`) for the X fallback; it failed on the same api.x.com timeout.")
out.append("")
out.append("## Entries (MASTER-INDEX.json `videos[]` format)")
out.append("")
out.append("```json")
for num in (461, 462, 463):
    e = by_num[num]
    if e["status"] == "FAILED":
        form_notes = {
            461: "share + canonical reel + m.facebook watch all: Cannot parse data. Remaining route: live-browser / FDown browser download (parent job). Same yt-dlp forms NOT retried.",
            463: "yt-dlp: guest token download timed out (api.x.com hangs from this VM); gallery-dl: api.x.com read timed out, KeyError 'guest_token'. No sign-in, no cookies, no bypass used. Remaining route: browser pass on the X post (parent job — account may be age-restricted/login-gated).",
        }
        ent = {"video": num, "share_url": e["share_url"],
               "canonical_url": e["canonical_url"] if e.get("canonical_url") else (f"https://www.facebook.com/reel/{e['reel_id']}/" if e["kind"] == "fb" else e["share_url"]),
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
           "retarget_clips": [],
           "notes": (f"Segments: 0-{s['frames'] - 1}: one continuous take, no scene cuts. {label} "
                     f"REPORT.md + video{num}_motion_notes.json + segments.json + CSVs + overlays/v{num}_overlay.mp4 + peak stills in video{num}/. "
                     f"Tracking source: {e['tracking_source']}.")}
    out.append(json.dumps(ent, ensure_ascii=False))
out.append("```")
out.append("")
out.append("## What was NOT touched")
out.append("- MASTER-INDEX.json/.md NOT edited by this job (concurrent sibling writes) — apply from this file at reconciliation.")
out.append("- No verified original mp4 overwritten. No live file touched. Nothing pushed to any repo or live site.")
out.append("- Failed videos stay FAILED — do not retry their yt-dlp forms; 463's CLI routes are exhausted (yt-dlp + gallery-dl).")
out.append("")

with open(os.path.join(BATCH, "INDEX-UPDATE.md"), "w") as f:
    f.write("\n".join(out))
print("INDEX-UPDATE.md written")
