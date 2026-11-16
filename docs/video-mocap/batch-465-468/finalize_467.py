#!/usr/bin/env python3
"""Finalize video 467: label from contact-sheet review, final REPORT.md,
motion-notes + segments.json labels, overlay video + peak stills.
Label below is from the actual contact sheet (read 2026-11-05), never guessed.
Face maxima use TRUE frame numbers (maxima467_true.json) — the shared
csv_counts helper reports a detected-row index as 'frame', which is wrong
when detection is sparse; corrected here and flagged for the parent.
Run with the venv python (cv2 env) for the overlay step.
Usage: python3 finalize_467.py
"""
import json, os, sys

BASE = "/home/hatch/workspace/video-mocap"
sys.path.insert(0, BASE)
from make_overlays_job1 import run as overlay_run

NUM = 467
L = {
    "label": "FEMALE single-subject, outdoors on a paved walkway with grass and trees, long blonde hair, tattoos on arms/chest, brown t-shirt + blue jeans — walks toward the camera talking to it, points at the camera, holds a black mug, turns to show side/back and pose, ends close to camera.",
    "short": "FEMALE - WALK TO CAMERA TALK",
    "motion_type": "walk_talk_pose",
    "stills": [0, 73, 82, 210, 326],
    "extra": "Walk-to-camera + talking performance, one continuous take, no cuts. Face lock-on FAILED the first-second check (0/30 opening vs 24 expected) and was re-tracked with the backward warm-start (seed f60): opening face recovered 0→30/30, clip face 330→360/412, lock-on now PASS both channels. Opening hands stayed 0/30 — genuinely not visible while she is far away. Face peaks are the strongest of the batch so far: pucker 0.9986 @f82, jawOpen 0.9149 @f73. Body-regions pass found one oscillation burst (breast/chest cy, ~2.4 Hz, peak f84–87) — walking/talking bounce, reported as a 2D proxy only.",
}

def main():
    folder = os.path.join(BASE, f"video{NUM}")
    stats_doc = json.load(open(os.path.join(folder, "stats467.json")))
    stats = stats_doc["stats"]; maxima = stats_doc["maxima"]; jiggle = stats_doc["jiggle"]
    frames = stats["frames"]; fps = 30.0
    seg = {"start_frame": 0, "end_frame": frames - 1, "label": L["label"],
           "start_s": 0.0, "end_s": round((frames - 1) / fps, 3)}
    segdoc = {"file": os.path.join(folder, "v467_h264.mp4"), "fps": fps,
              "frames": frames, "threshold": 0.35, "cuts_frames": stats_doc["cuts"],
              "segments": [seg],
              "method": "ffmpeg scene detection, select='gt(scene,0.35)', no cuts found; label from contact-sheet review (frames at 0/25/50/75/99%)"}
    json.dump(segdoc, open(os.path.join(folder, "segments.json"), "w"), indent=2)
    notes = {"video": NUM,
             "share_url": "https://www.facebook.com/share/r/1BJBrTZW4H/",
             "canonical_url": "https://www.facebook.com/reel/1865689641073547/",
             "owner": "Christine Thornton",
             "download": {"file": "v467.mp4", "sha256": "f5f9caf25f01d9fd91b8bff48189a0f6049e0a7b61339d152c331c8a97318d87",
                          "codec": "av1", "width": 1440, "height": 2560, "fps": 30.0,
                          "duration_s": 13.733, "nominal_frames": 412},
             "tracking_source": "v467_h264.mp4",
             "track_counts": stats, "blendshape_maxima": maxima, "jiggle_proxy": jiggle,
             "scene_cuts_frames": stats_doc["cuts"],
             "segments": [seg],
             "motion_label": L["label"],
             "motion_type_derived": L["motion_type"],
             "body_regions": "v467_body_regions.csv + v467_body_regions_summary.json (BODY-CHANNELS-SPEC v1.0)",
             "lockon": "v467_lockon_check.json — face FLAGGED 0/30 opening, re-tracked backward warm-start (seed f60, v467_lockon_report.json): face 0→30/30 opening, 330→360/412 clip; pose PASS 30/30 throughout; opening hands 0/30 genuinely not visible. Lock-on now PASS both channels.",
             "tongue": "No tongue column in tracker output. Any visible tongue is reference only, never tracked.",
             "status": "TRACKED"}
    json.dump(notes, open(os.path.join(folder, "video467_motion_notes.json"), "w"), indent=2)
    lines = []
    lines.append(f"# Video {NUM} — REPORT\n")
    lines.append("## Source")
    lines.append("- Share (verbatim): https://www.facebook.com/share/r/1BJBrTZW4H/")
    lines.append("- Canonical: https://www.facebook.com/reel/1865689641073547/")
    lines.append("- Owner (yt-dlp resolve): Christine Thornton")
    lines.append("")
    lines.append("## Download (pinned route)")
    lines.append("- File: `v467.mp4` — 8723687 B, av1, 1440x2560, 30 fps, 13.733 s, SHA-256 `f5f9caf25f01d9fd91b8bff48189a0f6049e0a7b61339d152c331c8a97318d87`.")
    lines.append("- Tracking source: `v467_h264.mp4` (H.264 working copy, 412 frames verified equal to source; original AV1 retained untouched — OpenCV reads 0 frames from AV1 on this VM).")
    lines.append("")
    lines.append("## Content")
    lines.append(f"- {L['label']}")
    lines.append(f"- Segments: 0–{frames - 1}: one continuous take, no scene cuts (ffmpeg gt(scene,0.35) found none).")
    lines.append(f"- {L['extra']}")
    lines.append("")
    lines.append("## Tracking")
    lines.append("- Tracker: MediaPipe Tasks (pose 33, face 478 + 52 blendshapes, hands 2x21, selfie segmentation), venv python + LD_LIBRARY_PATH lib fix, every frame.")
    lines.append("- Lock-on: face FLAGGED 0/30 opening → re-tracked backward warm-start (seed f60), face 0→30/30 opening, 330→360/412 clip; pose PASS 30/30; opening hands 0/30 genuinely not visible. Lock-on now PASS both channels. Originals kept as *.pre-lockon.")
    lines.append("")
    lines.append("## Tracks")
    lines.append(f"- Pose, 33 landmarks: **{stats['pose']}/{frames}**")
    lines.append(f"- Face mesh, 478 landmarks: **{stats['face_mesh']}/{frames}**; face blendshapes, 52 categories: **{stats['blendshapes']}/{frames}**")
    lines.append(f"- Eyes/lips derived table: **{stats['eyes_lips']}/{frames}**")
    lines.append(f"- Hands, 2x21: **{stats['hands']}/{frames}** ({stats['hands_one']} one-hand, {stats['hands_two']} two-hand)")
    lines.append(f"- Silhouette + body parameters: {stats['body_rows']} rows; silhouette-detected frames: {stats['seg_detected']}/{frames}")
    lines.append("")
    lines.append("## Face peaks (blendshape maxima, TRUE frame numbers, detected frames only, 0.0–1.0)")
    for k, v in sorted(maxima.items(), key=lambda kv: -kv[1]["max"])[:8]:
        lines.append(f"- {k}: {v['max']} @f{v['frame']} (median {v['median']})")
    lines.append("")
    lines.append("## Body regions (BODY-CHANNELS-SPEC v1.0, pixels/normalised only, never cm)")
    lines.append("- View: front 368, side 13, unknown 31 of 412 frames.")
    lines.append("- Chest/breast L/R: 381/412. Hips L/R: 362/412. Mons: 334/412 flagged visible (clothed silhouette proxy).")
    lines.append("- Buttocks: 0/412 — NOT VISIBLE (recorded, never inferred). Cleavage: 0/412 — NOT VISIBLE.")
    lines.append("- Oscillation: 1 burst (breast_L_cy, breast_R_cy, chest_cy; dominant ~2.41 Hz; peak f84–87, peak disp ~0.038) — walking/talking bounce proxy, never tissue displacement.")
    lines.append("")
    lines.append("## Jiggle / volume proxies (2D proxies only, never tissue displacement or kg)")
    if jiggle:
        for k, v in jiggle.items():
            lines.append(f"- {k}: n={v['n']}, median {v['median']}, IQR {v['iqr']} ({v['iqr_pct_of_median']}% of median), std {v['std']} — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement. Large IQR here = walking toward camera (scale change), not jiggle.")
    else:
        lines.append("- NOT MEASURED: fewer than 30 mask-width rows.")
    lines.append("")
    lines.append("## Overlay")
    lines.append(f"- `overlays/v{NUM}_overlay.mp4` + peak stills at frames {L['stills']}.")
    lines.append("- No tongue column exists in this tracker output — visible mouth interior is NOT in any CSV, never inferred.")
    lines.append("")
    with open(os.path.join(folder, "REPORT.md"), "w") as f:
        f.write("\n".join(lines))
    src = os.path.join(folder, "v467_h264.mp4")
    overlay_run(src, f"video{NUM}", f"v{NUM}", 0, frames - 1,
                f"VIDEO {NUM} - {L['short']}", L["stills"], f"v{NUM}_overlay.mp4")
    print(f"FINALIZED video{NUM}", flush=True)

if __name__ == "__main__":
    main()
