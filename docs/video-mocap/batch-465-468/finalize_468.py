#!/usr/bin/env python3
"""Finalize video 468: two-part (female stairs/pool walk + male chest workout),
10 segments, final REPORT.md, motion-notes, overlay video + peak stills.
Labels below are from the actual viewed boundary/check frames (2026-11-05),
never guessed. Face maxima use TRUE frame numbers (maxima468_true.json) —
the shared csv_counts helper reports a detected-row index as 'frame', which
is wrong when detection is sparse (e.g. pucker was 'f96', true f218); corrected
here and in stats468.json, flagged for the parent. The shared scene_cuts helper
records the showinfo counter n:, not the source frame — its [1..7] output is
meaningless; true cut frames come from pts_time x 30 fps and are in
segments.json. body_regions seg_of() needs an 'id' field per segment to split
per-segment summaries — ids 0-9 were added to segments.json before the run.
Run with the venv python (cv2 env) for the overlay step.
Usage: python3 finalize_468.py
"""
import json, os, sys

BASE = "/home/hatch/workspace/video-mocap"
sys.path.insert(0, BASE)
from make_overlays_job1 import run as overlay_run

NUM = 468
L = {
    "label": "TWO-PART: (1) FEMALE single-subject, outdoors on stone stairs then pool-side, tiger-print dress — walks toward the camera, smiling and posing (f0–208); (2) MALE (Ryoya) indoors, white tank top then shirtless — talks/pouts to camera, draws a chest-target diagram with a marker, then resistance-band chest work in three sets, 15x3 upper / 20x3 middle / 30x3 bottom (f209–706).",
    "short": "FEMALE WALK + MALE CHEST WORKOUT",
    "motion_type": "walk_chest_workout",
    "stills": [0, 156, 218, 263, 450, 626],
    "extra": "Two-part video, 10 segments (9 scene cuts at f112, 156, 209, 262, 450, 517, 535, 608, 625). Female part is a walk/pose reel; male part is a chest-workout tutorial with on-screen set/rep text and a muscle-diagram inset. Face lock-on FLAGGED the first-second check (face 0/30 opening vs 24.65 expected) and the backward warm-start re-track (seed f60) did NOT recover it — she is far away on the stairs in f0–29, genuinely not visible; lock-on face stays terminal FLAG-RETRACKED (same pattern as batch-1 videos 029/153/161/128/013/012/362/057/172/171/119). Hands recovered 27→30/30; pose PASS 30/30 throughout. Face peaks (true frames): pucker 0.8268 @f218 (the male pout in segment 4), smile 0.9453/0.9469 @f156/f162 (female pool walk), jawOpen 0.4651 @f626, browInnerUp 0.6069 @f263. Body-regions pass found ZERO oscillation bursts in any of the 10 segments — walk + band-work movement, no jiggle proxy. The 'breast' channels read 706/707 because the module tracks the chest region on whoever leads the frame — in the six male segments that is a shirtless man's chest, NOT female breast motion; recorded as a chest-region proxy there, never claimed as breast motion.",
}

def main():
    folder = os.path.join(BASE, f"video{NUM}")
    stats_doc = json.load(open(os.path.join(folder, "stats468.json")))
    stats = stats_doc["stats"]; maxima = stats_doc["maxima"]; jiggle = stats_doc["jiggle"]
    frames = stats["frames"]; fps = 30.0
    segdoc = json.load(open(os.path.join(folder, "segments.json")))
    segs = segdoc["segments"]
    notes = {"video": NUM,
             "share_url": "https://www.facebook.com/share/r/1KTZJZbdCY/",
             "canonical_url": "https://www.facebook.com/reel/2636828996760065/",
             "owner": "Ryoya",
             "caption": "A Simple Chest Workout to Make Your Chest Bigger!!",
             "download": {"file": "v468.mp4", "sha256": "0515068dbf0826515fc285314dcd00dc5274e8ae5f59653576869fc218e49f50",
                          "codec": "av1", "width": 1080, "height": 1920, "fps": 30.0,
                          "duration_s": 23.567, "nominal_frames": 707},
             "tracking_source": "v468_h264.mp4",
             "track_counts": stats, "blendshape_maxima": maxima, "jiggle_proxy": jiggle,
             "scene_cuts_frames": stats_doc["cuts"],
             "segments": segs,
             "motion_label": L["label"],
             "motion_type_derived": L["motion_type"],
             "body_regions": "v468_body_regions.csv + v468_body_regions_summary.json (BODY-CHANNELS-SPEC v1.0, per-segment summaries split by segment id 0-9)",
             "lockon": "v468_lockon_check.json — face FLAGGED 0/30 opening, backward warm-start re-track (seed f60, v468_lockon_report.json): face_before 0, face_after 0 — NOT recovered, genuinely not visible (far away on stairs in f0-29); hands 27→30/30 recovered; pose PASS 30/30. Lock-on face terminal FLAG-RETRACKED. Originals kept as *.pre-lockon.",
             "tongue": "No tongue column in tracker output. Any visible tongue is reference only, never tracked.",
             "status": "TRACKED"}
    json.dump(notes, open(os.path.join(folder, "video468_motion_notes.json"), "w"), indent=2)
    lines = []
    lines.append(f"# Video {NUM} — REPORT\n")
    lines.append("## Source")
    lines.append("- Share (verbatim): https://www.facebook.com/share/r/1KTZJZbdCY/")
    lines.append("- Canonical: https://www.facebook.com/reel/2636828996760065/")
    lines.append("- Owner (yt-dlp resolve): Ryoya")
    lines.append("- Caption: \"A Simple Chest Workout to Make Your Chest Bigger!!\" (2.2M views, 107K reactions at download)")
    lines.append("")
    lines.append("## Download (pinned route)")
    lines.append("- File: `v468.mp4` — 7227629 B, av1, 1080x1920, 30 fps, 23.567 s, SHA-256 `0515068dbf0826515fc285314dcd00dc5274e8ae5f59653576869fc218e49f50`.")
    lines.append("- Tracking source: `v468_h264.mp4` (H.264 working copy, 707 frames verified equal to source; original AV1 retained untouched — OpenCV reads 0 frames from AV1 on this VM).")
    lines.append("")
    lines.append("## Content")
    lines.append(f"- {L['label']}")
    lines.append(f"- {L['extra']}")
    lines.append("")
    lines.append("## Segments (10; cuts from ffmpeg scene detection gt(scene,0.25), pts_time x 30 fps; labels from viewed boundary frames)")
    for s in segs:
        lines.append(f"- f{s['start_frame']}–{s['end_frame']} ({s['start_s']}–{s['end_s']} s): {s['label']}")
    lines.append("")
    lines.append("## Tracking")
    lines.append("- Tracker: MediaPipe Tasks (pose 33, face 478 + 52 blendshapes, hands 2x21, selfie segmentation), venv python + LD_LIBRARY_PATH lib fix, every frame.")
    lines.append("- Lock-on: face FLAGGED 0/30 opening → backward warm-start re-track (seed f60) did NOT recover it (face_before 0, face_after 0) — genuinely not visible, she is far away on the stairs in f0–29; terminal FLAG-RETRACKED. Hands 27→30/30 recovered; pose PASS 30/30. Originals kept as *.pre-lockon.")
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
    lines.append("- View: front 706, unknown 1 of 707 frames (no back view anywhere).")
    lines.append("- Chest/breast region: 706/707 flagged visible — in the six MALE segments this is a shirtless man's chest (chest-region proxy), NOT female breast motion. Hips: 624/707. Mons: 498/707 flagged visible (clothed silhouette proxy).")
    lines.append("- Buttocks: 0/707 — NOT VISIBLE (no back view; recorded, never inferred). Cleavage: 0/707 — module flag never fired; recorded as the module reports it, never inferred.")
    lines.append("- Oscillation: ZERO bursts in all 10 segments — walk + resistance-band movement, no jiggle proxy.")
    lines.append("")
    lines.append("## Jiggle / volume proxies (2D proxies only, never tissue displacement or kg)")
    if jiggle:
        for k, v in jiggle.items():
            lines.append(f"- {k}: n={v['n']}, median {v['median']}, IQR {v['iqr']} ({v['iqr_pct_of_median']}% of median), std {v['std']} — PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement. Large IQR here = subject scale/costume changes across the two parts, not jiggle.")
    else:
        lines.append("- NOT MEASURED: fewer than 30 mask-width rows.")
    lines.append("")
    lines.append("## Overlay")
    lines.append(f"- `overlays/v{NUM}_overlay.mp4` + peak stills at frames {L['stills']}.")
    lines.append("- No tongue column exists in this tracker output — visible mouth interior is NOT in any CSV, never inferred.")
    lines.append("")
    with open(os.path.join(folder, "REPORT.md"), "w") as f:
        f.write("\n".join(lines))
    src = os.path.join(folder, "v468_h264.mp4")
    overlay_run(src, f"video{NUM}", f"v{NUM}", 0, frames - 1,
                f"VIDEO {NUM} - {L['short']}", L["stills"], f"v{NUM}_overlay.mp4")
    print(f"FINALIZED video{NUM}", flush=True)

if __name__ == "__main__":
    main()
