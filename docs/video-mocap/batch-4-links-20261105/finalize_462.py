#!/usr/bin/env python3
"""Finalize video 462: label from contact-sheet review, final REPORT.md,
motion-notes + segments.json labels, overlay video + peak stills.
Label below is from the actual contact sheet (read 2026-11-05), never guessed.
Run with the venv python (cv2 env) for the overlay step.
Usage: python3 finalize_462.py
"""
import json, os, sys

BASE = "/home/hatch/workspace/video-mocap"
sys.path.insert(0, BASE)
from make_overlays_job1 import run as overlay_run

NUM = 462
L = {
    "label": "FEMALE single-subject, indoors in front of a white door / mirror, long blonde wavy hair, brown long-sleeve bodysuit, posing and turning to camera — hand on hip, arm across body, showing off the outfit and hair.",
    "short": "FEMALE - BROWN BODYSUIT POSE / TURN",
    "motion_type": "pose_turn",
    "stills": [0, 74, 130, 137, 222, 294],
    "extra": "Posing / slow-turn performance to camera. Face tracked 298/298 — full face track. mouthPucker peaks 0.9762 @f137 (held pout mid-clip, verify on overlay still); browInnerUp 0.9905 @f0 is the opening frame only, not a sustained expression. Mask-width IQR is turning/posing movement, proxy only, never tissue.",
}

def main():
    summary = json.load(open(os.path.join(BASE, "batch-4-links-20261105", "fb-batch-461-463-summary.json")))
    by_num = {r["video"]: r for r in summary}
    folder = os.path.join(BASE, f"video{NUM}")
    entry = by_num[NUM]
    notes = json.load(open(os.path.join(folder, f"video{NUM}_motion_notes.json")))
    stats = entry["track_counts"]
    maxima = entry["blendshape_maxima"]
    jiggle = entry["jiggle_proxy"]
    frames = stats["frames"]
    fps = entry["fps"]; dur = entry["duration_s"]
    seg = {"start_frame": 0, "end_frame": frames - 1, "label": L["label"],
           "start_s": 0.0, "end_s": round((frames - 1) / fps, 3)}
    seg_path = os.path.join(folder, "segments.json")
    segdoc = json.load(open(seg_path))
    segdoc["segments"] = [seg]
    segdoc["method"] = "ffmpeg scene detection, select='gt(scene,0.35)', no cuts found; label from contact-sheet review (frames at 0/25/50/75/99%)"
    json.dump(segdoc, open(seg_path, "w"), indent=2)
    notes["segments"] = [seg]
    notes["motion_label"] = L["label"]
    notes["motion_type_derived"] = L["motion_type"]
    json.dump(notes, open(os.path.join(folder, f"video{NUM}_motion_notes.json"), "w"), indent=2)
    lines = []
    lines.append(f"# Video {NUM} — REPORT\n")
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
    lines.append("## Face peaks (blendshape maxima, detected frames only, 0.0–1.0)")
    for k, v in sorted(maxima.items(), key=lambda kv: -kv[1]["max"])[:8]:
        lines.append(f"- {k}: {v['max']} @f{v['frame']} (median {v['median']})")
    lines.append("")
    lines.append("## Jiggle / volume proxies (2D proxies only, never tissue displacement or kg)")
    if jiggle:
        for k, v in jiggle.items():
            lines.append(f"- {k}: n={v['n']}, median {v['median']}, IQR {v['iqr']} ({v['iqr_pct_of_median']}% of median), std {v['std']} — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement.")
    else:
        lines.append("- NOT MEASURED: fewer than 30 mask-width rows.")
    lines.append("")
    lines.append("## Overlay")
    lines.append(f"- `overlays/v{NUM}_overlay.mp4` + peak stills at frames {L['stills']}.")
    lines.append("- No tongue column exists in this tracker output — visible mouth interior is NOT in any CSV, never inferred.")
    lines.append("")
    with open(os.path.join(folder, "REPORT.md"), "w") as f:
        f.write("\n".join(lines))
    src = os.path.join(folder, entry["tracking_source"])
    overlay_run(src, f"video{NUM}", f"v{NUM}", 0, frames - 1,
                f"VIDEO {NUM} - {L['short']}", L["stills"], f"v{NUM}_overlay.mp4")
    print(f"FINALIZED video{NUM}", flush=True)

if __name__ == "__main__":
    main()
