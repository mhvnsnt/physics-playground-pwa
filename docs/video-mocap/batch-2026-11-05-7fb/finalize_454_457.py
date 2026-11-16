#!/usr/bin/env python3
"""Finalize reviewed videos 454-457: labels from contact-sheet review,
final REPORT.md, motion-notes + segments.json labels, overlay video + peak stills.
Labels below are from the actual contact sheets (read 2026-11-05), never guessed.
Run with the venv python (cv2 + mediapipe env) for the overlay step.
Usage: python3 finalize_454_457.py
"""
import json, os, sys

BASE = "/home/hatch/workspace/video-mocap"
sys.path.insert(0, BASE)
from make_overlays_job1 import run as overlay_run

LABELS = {
    454: {
        "label": "FEMALE single-subject, outdoors at a pool/waterpark, pink bikini top + lavender shorts, walking toward camera holding a drink, talking/posing; camera follows, ends close-up.",
        "short": "FEMALE - POOL WALK TOWARD CAMERA",
        "motion_type": "walk_pose",
        "stills": [0, 63, 74, 273, 400, 546],
        "extra": "Face 106/547: face layer is the approach/close-up portion only; early frames are full-body at distance. Mask-width IQR is dominated by the subject walking toward the camera (scale change as distance closes), NOT tissue movement — do not quote as jiggle.",
    },
    455: {
        "label": "FEMALE single-subject, indoors kitchen, red curly hair, black spider-web bodysuit, talking / lip-sync to camera with on-screen text ('okay?', 'To be told, I probably like you more than she', 'So pick me, choose me, love me').",
        "short": "FEMALE - SPIDER BODYSUIT TALKING / LIP-SYNC",
        "motion_type": "face_expression",
        "stills": [0, 12, 105, 118, 173, 308],
        "extra": "Talking / lip-sync performance; jawOpen peaks are speech, not eating. Mask-width IQR is pose/sway movement, proxy only, never tissue.",
    },
    456: {
        "label": "FEMALE-led GROUP, gym, lead subject (grey top, blue patterned leggings) back-to-camera standing/talking; two other women nearby (one in black, one in dark blue leggings); tracker is lead-subject-only, face NOT VISIBLE.",
        "short": "FEMALE-LED GROUP - GYM BACK-TO-CAMERA",
        "motion_type": "group_gym",
        "stills": [0, 239, 478, 717, 955],
        "extra": "Face detected 1/956 (single frame f0 only) — NO face peaks are quoted; face is NOT VISIBLE (back-to-camera) for the whole clip. Body pose only; hands 174/956. Mask-width IQR is stance/weight-shift movement, proxy only, never tissue.",
    },
    457: {
        "label": "FEMALE single-subject, seated indoors, white Under Armour t-shirt, talking to camera, hands on lap/thighs, smiling/laughing through much of the clip; on-screen text about marrying an American man ASAP in order to stay.",
        "short": "FEMALE - SEATED TALKING",
        "motion_type": "face_expression",
        "stills": [0, 69, 190, 258, 324, 407],
        "extra": "Seated talking performance; smile blendshapes are high throughout (median mouthSmileLeft 0.75, mouthSmileRight 0.81) — she smiles/laughs most of the clip. Mask-width IQR is seated sway/gesture movement, proxy only, never tissue.",
    },
}

def main():
    summary = json.load(open(os.path.join(BASE, "batch-2026-11-05-7fb", "fb-batch-454-460-summary.json")))
    by_num = {r["video"]: r for r in summary}
    for num, L in LABELS.items():
        folder = os.path.join(BASE, f"video{num}")
        entry = by_num[num]
        notes = json.load(open(os.path.join(folder, f"video{num}_motion_notes.json")))
        stats = entry["track_counts"]
        maxima = entry["blendshape_maxima"]
        jiggle = entry["jiggle_proxy"]
        frames = stats["frames"]
        fps = entry["fps"]; dur = entry["duration_s"]
        # --- segments.json ---
        seg = {"start_frame": 0, "end_frame": frames - 1, "label": L["label"],
               "start_s": 0.0, "end_s": round((frames - 1) / fps, 3)}
        seg_path = os.path.join(folder, "segments.json")
        segdoc = json.load(open(seg_path))
        segdoc["segments"] = [seg]
        segdoc["method"] = "ffmpeg scene detection, select='gt(scene,0.35)', no cuts found; label from contact-sheet review (frames at 0/25/50/75/99%)"
        json.dump(segdoc, open(seg_path, "w"), indent=2)
        # --- motion notes ---
        notes["segments"] = [seg]
        notes["motion_label"] = L["label"]
        notes["motion_type_derived"] = L["motion_type"]
        json.dump(notes, open(os.path.join(folder, f"video{num}_motion_notes.json"), "w"), indent=2)
        # --- REPORT.md (final) ---
        lines = []
        lines.append(f"# Video {num} — REPORT\n")
        lines.append("## Source")
        lines.append(f"- Share (verbatim): {entry['share_url']}")
        lines.append(f"- Canonical: {entry['canonical_url']}")
        lines.append(f"- Owner (yt-dlp resolve): {entry['owner']}")
        lines.append("")
        lines.append("## Download (pinned route)")
        lines.append(f"- File: `{entry['mp4']}` — {entry['size_bytes']} B, {entry['codec']}, {entry['width']}x{entry['height']}, {fps} fps, {dur} s, SHA-256 `{entry['sha256']}`.")
        lines.append(f"- Tracking source: `{entry['tracking_source']}` (original is H.264, tracked directly)")
        lines.append("")
        lines.append("## Content")
        lines.append(f"- {L['label']}")
        lines.append(f"- Segments: 0–{frames - 1}: one continuous take, no scene cuts (ffmpeg gt(scene,0.35) found none).")
        lines.append(f"- {L['extra']}")
        lines.append("")
        lines.append("## Tracking")
        lines.append("- Tracker: MediaPipe Tasks (pose 33, face 478 + 52 blendshapes, hands 2x21, selfie segmentation), venv python + LD_LIBRARY_PATH lib fix, every frame.")
        lines.append("")
        lines.append("## Tracks")
        lines.append(f"- Pose, 33 landmarks: **{stats['pose']}/{frames}**")
        lines.append(f"- Face mesh, 478 landmarks: **{stats['face_mesh']}/{frames}**; face blendshapes, 52 categories: **{stats['blendshapes']}/{frames}**")
        lines.append(f"- Eyes/lips derived table: **{stats['eyes_lips']}/{frames}**")
        lines.append(f"- Hands, 2x21: **{stats['hands']}/{frames}** ({stats['hands_one']} one-hand, {stats['hands_two']} two-hand)")
        lines.append(f"- Silhouette + body parameters: {stats['body_rows']} rows; silhouette-detected frames: {stats['seg_detected']}/{frames}")
        lines.append("")
        if stats["face_mesh"] >= 30:
            lines.append("## Face peaks (blendshape maxima, detected frames only, 0.0–1.0)")
            for k, v in sorted(maxima.items(), key=lambda kv: -kv[1]["max"])[:8]:
                lines.append(f"- {k}: {v['max']} @f{v['frame']} (median {v['median']})")
            lines.append("")
        else:
            lines.append("## Face peaks")
            lines.append(f"- NOT QUOTED: face detected only {stats['face_mesh']}/{frames} frames — no clip-wide face peaks exist.")
            lines.append("")
        lines.append("## Jiggle / volume proxies (2D proxies only, never tissue displacement or kg)")
        if jiggle:
            for k, v in jiggle.items():
                lines.append(f"- {k}: n={v['n']}, median {v['median']}, IQR {v['iqr']} ({v['iqr_pct_of_median']}% of median), std {v['std']} — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement.")
        else:
            lines.append("- NOT MEASURED: fewer than 30 mask-width rows.")
        lines.append("")
        lines.append("## Overlay")
        lines.append(f"- `overlays/v{num}_overlay.mp4` + peak stills at frames {L['stills']}.")
        lines.append("- No tongue column exists in this tracker output — visible mouth interior is NOT in any CSV, never inferred.")
        lines.append("")
        with open(os.path.join(folder, "REPORT.md"), "w") as f:
            f.write("\n".join(lines))
        # --- overlay ---
        src = os.path.join(folder, entry["tracking_source"])
        overlay_run(src, f"video{num}", f"v{num}", 0, frames - 1,
                    f"VIDEO {num} - {L['short']}", L["stills"], f"v{num}_overlay.mp4")
        print(f"FINALIZED video{num}", flush=True)
    print("FINALIZE 454-457 DONE", flush=True)

if __name__ == "__main__":
    main()
