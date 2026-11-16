#!/usr/bin/env python3
"""Finalize video 459: labels from contact-sheet + extra-frame review,
final REPORT.md, motion-notes + segments.json labels, overlay video + peak stills.
Label from actual frames (contact sheet + extra frames 575/2301/3452), never guessed.
Run with the venv python (cv2 env) for the overlay step.
Usage: python3 finalize_459.py
"""
import json, os, sys

BASE = "/home/hatch/workspace/video-mocap"
sys.path.insert(0, BASE)
from make_overlays_job1 import run as overlay_run

NUM = 459
LABEL = ("FEMALE-led, outdoors in a suburban front yard, lead subject (floral sports bra, tan shorts) "
         "pushing a lawn mower, pausing to talk/gesture at the camera (hands on hips), walking the mower "
         "across the lawn; a second woman in a white tie-dye shirt stands in the background near the house "
         "watching/filming — she is NOT tracked (tracker is lead-subject-only).")
SHORT = "FEMALE-LED - MOWING LAWN + TALKING TO CAMERA"
MOTION_TYPE = "outdoor_chore"
STILLS = [64, 160, 575, 2301, 3452, 5695]
EXTRA = ("Face 223/5754: face layer is the early talking-to-camera portion only (peaks @f64, f160–164); "
         "most of the clip is back/side views while mowing. Mask-width IQR (~80–92% of median) is dominated "
         "by the subject walking toward/away from the camera and the camera moving around the yard (scale change), "
         "NOT tissue movement — do not quote as jiggle. Scene detector flagged frame 1 only; all check frames "
         "(0/10/25/40/50/60/75/99%) show the same yard, outfit and mower — one continuous take, the f1 flag is a startup artifact.")

def main():
    folder = os.path.join(BASE, f"video{NUM}")
    summary = json.load(open(os.path.join(BASE, "batch-2026-11-05-7fb", "fb-batch-454-460-summary.json")))
    entry = [r for r in summary if r["video"] == NUM][0]
    notes = json.load(open(os.path.join(folder, f"video{NUM}_motion_notes.json")))
    stats = entry["track_counts"]
    maxima = entry["blendshape_maxima"]
    jiggle = entry["jiggle_proxy"]
    frames = stats["frames"]
    fps = entry["fps"]; dur = entry["duration_s"]
    seg = {"start_frame": 0, "end_frame": frames - 1, "label": LABEL,
           "start_s": 0.0, "end_s": round((frames - 1) / fps, 3)}
    seg_path = os.path.join(folder, "segments.json")
    segdoc = json.load(open(seg_path))
    segdoc["segments"] = [seg]
    segdoc["cuts_frames"] = []
    segdoc["method"] = ("ffmpeg scene detection, select='gt(scene,0.35)'; only frame 1 flagged (startup artifact, "
                        "not a cut — all check frames show one continuous yard/mower take); label from contact-sheet + extra-frame review")
    json.dump(segdoc, open(seg_path, "w"), indent=2)
    notes["segments"] = [seg]
    notes["motion_label"] = LABEL
    notes["motion_type_derived"] = MOTION_TYPE
    json.dump(notes, open(os.path.join(folder, f"video{NUM}_motion_notes.json"), "w"), indent=2)
    lines = []
    lines.append(f"# Video {NUM} — REPORT\n")
    lines.append("## Source")
    lines.append(f"- Share (verbatim): {entry['share_url']} (share/v — user video, not a reel)")
    lines.append(f"- Canonical: {entry['canonical_url']}")
    lines.append(f"- Owner (yt-dlp resolve): {entry['owner']}")
    lines.append("")
    lines.append("## Download (pinned route)")
    lines.append(f"- File: `{entry['mp4']}` — {entry['size_bytes']} B, {entry['codec']}, {entry['width']}x{entry['height']}, {fps} fps, {dur} s, SHA-256 `{entry['sha256']}`.")
    lines.append(f"- Tracking source: `{entry['tracking_source']}` (original is H.264, tracked directly)")
    lines.append("")
    lines.append("## Content")
    lines.append(f"- {LABEL}")
    lines.append(f"- Segments: 0–{frames - 1}: one continuous take, no scene cuts (ffmpeg gt(scene,0.35) flagged frame 1 only — startup artifact, see above).")
    lines.append(f"- {EXTRA}")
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
    lines.append("## Face peaks (blendshape maxima, detected frames only, 0.0–1.0 — early talking portion only)")
    for k, v in sorted(maxima.items(), key=lambda kv: -kv[1]["max"])[:8]:
        lines.append(f"- {k}: {v['max']} @f{v['frame']} (median {v['median']})")
    lines.append("")
    lines.append("## Jiggle / volume proxies (2D proxies only, never tissue displacement or kg)")
    for k, v in jiggle.items():
        lines.append(f"- {k}: n={v['n']}, median {v['median']}, IQR {v['iqr']} ({v['iqr_pct_of_median']}% of median), std {v['std']} — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement.")
    lines.append("")
    lines.append("## Overlay")
    lines.append(f"- `overlays/v{NUM}_overlay.mp4` + peak stills at frames {STILLS}.")
    lines.append("- No tongue column exists in this tracker output — visible mouth interior is NOT in any CSV, never inferred.")
    lines.append("")
    with open(os.path.join(folder, "REPORT.md"), "w") as f:
        f.write("\n".join(lines))
    src = os.path.join(folder, entry["tracking_source"])
    overlay_run(src, f"video{NUM}", f"v{NUM}", 0, frames - 1,
                f"VIDEO {NUM} - {SHORT}", STILLS, f"v{NUM}_overlay.mp4")
    print(f"FINALIZED video{NUM}", flush=True)

if __name__ == "__main__":
    main()
