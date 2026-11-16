#!/usr/bin/env python3
"""Finalize video 466: label from contact-sheet review, final REPORT.md,
motion-notes + segments.json labels, overlay video + peak stills.
Label below is from the actual contact sheet (read 2026-11-05), never guessed.
Run with the venv python (cv2 env) for the overlay step.
Usage: python3 finalize_466.py
"""
import json, os, sys

BASE = "/home/hatch/workspace/video-mocap"
sys.path.insert(0, BASE)
from make_overlays_job1 import run as overlay_run

NUM = 466
L = {
    "label": "FEMALE single-subject, indoors on a pink yoga mat, side profile to camera, black sleeveless top + grey shorts, braided hair — floor stretch routine: prone frog stretch, extended reach, then up to a kneeling cobra / upward stretch.",
    "short": "FEMALE - FLOOR STRETCH",
    "motion_type": "stretch_floor",
    "stills": [0, 139, 279, 419, 553],
    "extra": "Floor stretch performance, one continuous take, no cuts. Face NEVER tracked (0/560) — she is in side profile with her head down / turned away and hair over the face; the face is visible in profile to a human viewer in the check frames but MediaPipe never locked on, so no face numbers exist for this clip and none were filled in. Pose is a full track (560/560). Mask-width IQRs are large (47–99% of median) because she moves through very different stretch shapes — that is pose-change movement, NOT jiggle; the body-regions pass found zero oscillation bursts.",
}

def main():
    folder = os.path.join(BASE, f"video{NUM}")
    stats_doc = json.load(open(os.path.join(folder, "stats466.json")))
    stats = stats_doc["stats"]; maxima = stats_doc["maxima"]; jiggle = stats_doc["jiggle"]
    frames = stats["frames"]; fps = 30.0; dur = round(frames / fps, 3)
    seg = {"start_frame": 0, "end_frame": frames - 1, "label": L["label"],
           "start_s": 0.0, "end_s": round((frames - 1) / fps, 3)}
    segdoc = {"file": os.path.join(folder, "v466_h264.mp4"), "fps": fps,
              "frames": frames, "threshold": 0.35, "cuts_frames": stats_doc["cuts"],
              "segments": [seg],
              "method": "ffmpeg scene detection, select='gt(scene,0.35)', no cuts found; label from contact-sheet review (frames at 0/25/50/75/99%)"}
    json.dump(segdoc, open(os.path.join(folder, "segments.json"), "w"), indent=2)
    notes = {"video": NUM,
             "share_url": "https://www.facebook.com/share/r/17va5joMvj/",
             "canonical_url": "https://www.facebook.com/reel/1805475647901792/",
             "owner": "IamSugar",
             "download": {"file": "v466.mp4", "sha256": "dafbf1bc94bcc5efa4d66a148af053da8f2a658bb1c3f3d4902a43650d62c7f5",
                          "codec": "av1", "width": 1080, "height": 1920, "fps": 30.0,
                          "duration_s": 18.667, "nominal_frames": 560},
             "tracking_source": "v466_h264.mp4",
             "track_counts": stats, "blendshape_maxima": maxima, "jiggle_proxy": jiggle,
             "scene_cuts_frames": stats_doc["cuts"],
             "segments": [seg],
             "motion_label": L["label"],
             "motion_type_derived": L["motion_type"],
             "body_regions": "v466_body_regions.csv + v466_body_regions_summary.json (BODY-CHANNELS-SPEC v1.0)",
             "lockon": "v466_lockon_check.json — pose PASS 30/30, face PASS 0/30 (clip-wide 0, no drop, no re-track)",
             "tongue": "No tongue column in tracker output. Any visible tongue is reference only, never tracked.",
             "status": "TRACKED"}
    json.dump(notes, open(os.path.join(folder, "video466_motion_notes.json"), "w"), indent=2)
    lines = []
    lines.append(f"# Video {NUM} — REPORT\n")
    lines.append("## Source")
    lines.append("- Share (verbatim): https://www.facebook.com/share/r/17va5joMvj/")
    lines.append("- Canonical: https://www.facebook.com/reel/1805475647901792/")
    lines.append("- Owner (yt-dlp resolve): IamSugar")
    lines.append("")
    lines.append("## Download (pinned route)")
    lines.append("- File: `v466.mp4` — 4696365 B, av1, 1080x1920, 30 fps, 18.667 s, SHA-256 `dafbf1bc94bcc5efa4d66a148af053da8f2a658bb1c3f3d4902a43650d62c7f5`.")
    lines.append("- Tracking source: `v466_h264.mp4` (H.264 working copy, 560 frames verified equal to source; original AV1 retained untouched — OpenCV reads 0 frames from AV1 on this VM).")
    lines.append("")
    lines.append("## Content")
    lines.append(f"- {L['label']}")
    lines.append(f"- Segments: 0–{frames - 1}: one continuous take, no scene cuts (ffmpeg gt(scene,0.35) found none).")
    lines.append(f"- {L['extra']}")
    lines.append("")
    lines.append("## Tracking")
    lines.append("- Tracker: MediaPipe Tasks (pose 33, face 478 + 52 blendshapes, hands 2x21, selfie segmentation), venv python + LD_LIBRARY_PATH lib fix, every frame.")
    lines.append("- Lock-on: pose PASS 30/30 opening, face PASS 0/30 (clip-wide face detection is 0, so no drop; no re-track). Face genuinely not detected anywhere in this clip.")
    lines.append("")
    lines.append("## Tracks")
    lines.append(f"- Pose, 33 landmarks: **{stats['pose']}/{frames}**")
    lines.append(f"- Face mesh, 478 landmarks: **{stats['face_mesh']}/{frames}**; face blendshapes, 52 categories: **{stats['blendshapes']}/{frames}**")
    lines.append(f"- Eyes/lips derived table: **{stats['eyes_lips']}/{frames}**")
    lines.append(f"- Hands, 2x21: **{stats['hands']}/{frames}** ({stats['hands_one']} one-hand, {stats['hands_two']} two-hand)")
    lines.append(f"- Silhouette + body parameters: {stats['body_rows']} rows; silhouette-detected frames: {stats['seg_detected']}/{frames}")
    lines.append("")
    lines.append("## Face peaks (blendshape maxima, detected frames only, 0.0–1.0)")
    lines.append("- NONE — face never detected (0/560). No face peaks exist for this clip.")
    lines.append("")
    lines.append("## Body regions (BODY-CHANNELS-SPEC v1.0, pixels/normalised only, never cm)")
    lines.append("- View: side, all 560 frames. Torso lean ~-100 deg (prone/horizontal floor work).")
    lines.append("- Chest/breast L/R: 419/560 (74.8%) — visible when the torso is raised; not visible in the deep prone frames.")
    lines.append("- Hips L/R: 419/413 of 560.")
    lines.append("- Buttocks: 0/560 — NOT VISIBLE (side profile, no lobe separation; recorded, never inferred).")
    lines.append("- Cleavage: 0/560 — NOT VISIBLE.")
    lines.append("- Mons: NOT VISIBLE (module flag 0 on all rows; coordinates present on 73 rows are not treated as measurements).")
    lines.append("- Oscillation: ZERO bursts. Amplitudes tiny (breast cy amp 0.0005–0.001, cx amp 0.004–0.006) — slow stretch movement, not jiggle.")
    lines.append("")
    lines.append("## Jiggle / volume proxies (2D proxies only, never tissue displacement or kg)")
    if jiggle:
        for k, v in jiggle.items():
            lines.append(f"- {k}: n={v['n']}, median {v['median']}, IQR {v['iqr']} ({v['iqr_pct_of_median']}% of median), std {v['std']} — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement. Large IQR here = changing stretch shapes, not jiggle.")
    else:
        lines.append("- NOT MEASURED: fewer than 30 mask-width rows.")
    lines.append("")
    lines.append("## Overlay")
    lines.append(f"- `overlays/v{NUM}_overlay.mp4` + stills at frames {L['stills']} (pose skeleton + hands; no face mesh — face never detected).")
    lines.append("- No tongue column exists in this tracker output — visible mouth interior is NOT in any CSV, never inferred.")
    lines.append("")
    with open(os.path.join(folder, "REPORT.md"), "w") as f:
        f.write("\n".join(lines))
    src = os.path.join(folder, "v466_h264.mp4")
    overlay_run(src, f"video{NUM}", f"v{NUM}", 0, frames - 1,
                f"VIDEO {NUM} - {L['short']}", L["stills"], f"v{NUM}_overlay.mp4")
    print(f"FINALIZED video{NUM}", flush=True)

if __name__ == "__main__":
    main()
