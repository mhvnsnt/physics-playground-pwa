#!/usr/bin/env python3
"""Finalize video 469: RECOVERED via fdownloader.net (FDown's 'private' verdict
was wrong, as on 464). Single-subject FEMALE cooking reel — beef stir-fry:
posing with bowl on head, slicing + seasoning raw beef, pan fry, serve over
rice, taste-to-camera. On-camera f0-716 + f1737-1798; pan-only close-ups
f717-1736. 13 segments, cuts from pts_time x 30 fps (NOT the showinfo n:
counter). Face maxima use TRUE frame numbers (maxima469_true.json).
Pan segments 7-11 carry pose false positives: median shoulder width
0.05-0.10 vs 0.43-0.49 on real-person frames — recorded, never claimed as
body motion. Run with the venv python for the overlay step.
Usage: python3 finalize_469.py
"""
import json, os, sys

BASE = "/home/hatch/workspace/video-mocap"
sys.path.insert(0, BASE)
from make_overlays_job1 import run as overlay_run

NUM = 469
LABELS = {
    0: "FEMALE single-subject, back-to-camera indoors, bowl balanced on head, swaying/posing (grey sweatshirt, white shorts)",
    1: "FEMALE front, kitchen, holding bowl of sliced peppers + onions to camera, pouting",
    2: "FEMALE front, kitchen, slicing raw beef strips on cutting board, looking down",
    3: "FEMALE front, kitchen, holding raw beef strips up to camera with both hands, pouting",
    4: "FEMALE front, kitchen, seasoning raw beef in bowl with shaker, eyes down/closed",
    5: "FEMALE front, kitchen, holding bowl of seasoned beef up to camera, pouting",
    6: "FEMALE front, kitchen, holding yellow seasoning jar over measuring jug (slurry), looking down",
    7: "NO PERSON - pan close-up, beef strips frying in sauce",
    8: "NO PERSON - pan close-up, beef + peppers + onions stir-fry, tongs lifting (hand only at edge)",
    9: "NO PERSON - hand holding wooden lid/spoon over pan, beef + peppers simmering",
    10: "NO PERSON - pan close-up, tongs lifting cooked beef + peppers",
    11: "NO PERSON - serving: tongs placing stir-fry over rice in a bowl (hand only)",
    12: "FEMALE front, kitchen, holding finished bowl, lifting forkful of beef + rice + peppers to camera, pouting",
}
L = {
    "label": "FEMALE single-subject cooking reel - beef stir-fry/fajitas: posing with bowl balanced on head, slicing + seasoning raw beef, pan fry, serve over rice, taste-to-camera. On-camera f0-716 + f1737-1798; pan-only close-ups f717-1736.",
    "short": "FEMALE COOKING BEEF STIR-FRY",
    "motion_type": "cooking_beef_stirfry",
    "stills": [65, 160, 450, 596, 1755, 1768],
    "extra": "Face lock-on FLAGGED the first-second check (face 0/30 opening vs 10.79 expected) and the backward warm-start re-track (seed f60) did NOT recover it - she is back-to-camera in f0-29, genuinely not visible; terminal FLAG-RETRACKED. Hands recovered 25->29/30; pose PASS 30/30. Originals kept as *.pre-lockon. Pan segments 7-11 (f717-1736) carry pose false positives: median shoulder width 0.05-0.10 vs 0.43-0.49 on real-person frames, face 0-1 - the tracker locks onto the pan/tongs/hand; body-region numbers in those segments are meaningless and are NOT claimed as body motion. Face peaks (true frames): pucker 0.7738 @f1755 (final forkful, segment 12), browInnerUp 0.9607 @f596, jawOpen 0.2285 @f596. Eye-blink medians are high (L 0.7511, R 0.6136) because she spends most on-camera time looking down with heavy-lidded/downcast eyes (slicing, seasoning, looking at the bowl) - verified on viewed frames, not a tracker error. CheekPuff max 0.0004 and noseSneer 0.0 - dead channels here, as across the library.",
}

def main():
    folder = os.path.join(BASE, f"video{NUM}")
    stats_doc = json.load(open(os.path.join(folder, "stats469.json")))
    stats = stats_doc["stats"]; maxima = stats_doc["maxima"]; jiggle = stats_doc["jiggle"]
    frames = stats["frames"]
    # label segments (viewed boundary/midpoint frames)
    segdoc = json.load(open(os.path.join(folder, "segments.json")))
    segs = segdoc["segments"]
    for s in segs:
        s["label"] = LABELS[s["id"]]
    json.dump({"segments": segs, "cuts": segdoc["cuts"]}, open(os.path.join(folder, "segments.json"), "w"), indent=2)
    notes = {"video": NUM,
             "share_url": "https://www.facebook.com/share/r/1E1HV3tG4k/",
             "canonical_url": "https://www.facebook.com/reel/1074282038658042/",
             "owner": None,
             "download": {"file": "v469.mp4", "sha256": "9f018535656773f7a4b775efa61be95b769805251ab1f437f73c503ea4f5d166",
                          "codec": "h264", "width": 1080, "height": 1920, "fps": 30.0,
                          "duration_s": 59.978, "nominal_frames": 1799,
                          "source": "fdownloader.net 1080p render (FDown's '?error=private' verdict on this video was wrong, as on 464)"},
             "tracking_source": "v469.mp4 (H.264 direct, no re-encode needed)",
             "track_counts": stats, "blendshape_maxima": maxima, "jiggle_proxy": jiggle,
             "scene_cuts_frames": stats_doc["cuts"],
             "segments": segs,
             "motion_label": L["label"],
             "motion_type_derived": L["motion_type"],
             "body_regions": "v469_body_regions.csv + v469_body_regions_summary.json (BODY-CHANNELS-SPEC v1.0, per-segment summaries split by segment id 0-12)",
             "lockon": "v469_lockon_check.json - pose PASS 30/30; face FLAGGED 0/30 opening -> backward warm-start re-track (seed f60, v469_lockon_report.json): face_before 0, face_after 0 - NOT recovered, genuinely not visible (back-to-camera in f0-29); hands 25->29/30 recovered. Lock-on face terminal FLAG-RETRACKED. Originals kept as *.pre-lockon.",
             "tongue": "No tongue column in tracker output. Any visible tongue is reference only, never tracked.",
             "status": "TRACKED"}
    json.dump(notes, open(os.path.join(folder, "video469_motion_notes.json"), "w"), indent=2)
    lines = []
    lines.append(f"# Video {NUM} - REPORT\n")
    lines.append("## Source")
    lines.append("- Share (verbatim): https://www.facebook.com/share/r/1E1HV3tG4k/")
    lines.append("- Canonical: https://www.facebook.com/reel/1074282038658042/")
    lines.append("- Owner: unknown (never reached the page)")
    lines.append("")
    lines.append("## Download - RECOVERED")
    lines.append("- File: `v469.mp4` - 33,842,673 B, H.264, 1080x1920, 30 fps, 59.978 s, 1,799 frames, SHA-256 `9f018535656773f7a4b775efa61be95b769805251ab1f437f73c503ea4f5d166`.")
    lines.append("- Source: fdownloader.net 1080p render. FDown (fdown.net) returned `?error=private` for the share link - WRONG, as on 464 (Jay confirmed 464 is public; 469 is a public cooking reel). No private-video tool used.")
    lines.append("- Tracking source: `v469.mp4` directly (already H.264; no re-encode needed).")
    lines.append("")
    lines.append("## Content")
    lines.append(f"- {L['label']}")
    lines.append(f"- {L['extra']}")
    lines.append("")
    lines.append("## Segments (13; cuts from ffmpeg scene detection gt(scene,0.35), pts_time x 30 fps; labels from viewed frames)")
    for s in segs:
        lines.append(f"- f{s['start_frame']}-{s['end_frame']} ({s['start_s']}-{s['end_s']} s): {s['label']}")
    lines.append("")
    lines.append("## Tracking")
    lines.append("- Tracker: MediaPipe Tasks (pose 33, face 478 + 52 blendshapes, hands 2x21, selfie segmentation), venv python + LD_LIBRARY_PATH lib fix, every frame.")
    lines.append("- Lock-on: pose PASS 30/30; face FLAGGED 0/30 opening -> backward warm-start re-track (seed f60) did NOT recover it (face_before 0, face_after 0) - genuinely not visible, she is back-to-camera in f0-29; terminal FLAG-RETRACKED. Hands 25->29/30 recovered. Originals kept as *.pre-lockon.")
    lines.append("")
    lines.append("## Tracks")
    lines.append(f"- Pose, 33 landmarks: **{stats['pose']}/{frames}**")
    lines.append(f"- Face mesh, 478 landmarks: **{stats['face_mesh']}/{frames}**; face blendshapes, 52 categories: **{stats['blendshapes']}/{frames}**")
    lines.append(f"- Eyes/lips derived table: **{stats['eyes_lips']}/{frames}**")
    lines.append(f"- Hands, 2x21: **{stats['hands']}/{frames}** ({stats['hands_one']} one-hand, {stats['hands_two']} two-hand)")
    lines.append(f"- Silhouette + body parameters: {stats['body_rows']} rows; silhouette-detected frames: {stats['seg_detected']}/{frames}")
    lines.append("")
    lines.append("## Face peaks (blendshape maxima, TRUE frame numbers, detected frames only, 0.0-1.0)")
    for k, v in sorted(maxima.items(), key=lambda kv: -kv[1]["max"])[:8]:
        lines.append(f"- {k}: {v['max']} @f{v['frame']} (median {v['median']})")
    lines.append("")
    lines.append("## Body regions (BODY-CHANNELS-SPEC v1.0, pixels/normalised only, never cm)")
    lines.append("- View: front 1024, side 27, unknown 748 of 1799 frames (module labels; the unknown count includes the pan close-ups and the back-view opening).")
    lines.append("- Breast/hip/mons channels read on the on-camera segments only - CLOTHED proxies (grey sweatshirt + white shorts), never bare-skin motion. Mons flagged visible 836/1799 (clothed silhouette proxy, front-view segments).")
    lines.append("- Buttocks: 0/1799 - NOT VISIBLE (module flag never fired, including the back-view segment 0 - shorts cover, no lobe separation; recorded, never inferred). Cleavage: 6/1799 scattered frames with wild gap values (17-510 px) - noise, not a real signal.")
    lines.append("- Oscillation: ZERO bursts in all 13 segments - cooking + posing movement, no jiggle proxy.")
    lines.append("- Pan segments 7-11 (f717-1736): pose rows are tracker false positives (median shoulder width 0.05-0.10 vs 0.43-0.49 on real-person frames; face 0-1). Body-region numbers there are meaningless and are NOT claimed as body motion.")
    lines.append("")
    lines.append("## Jiggle / volume proxies (2D proxies only, never tissue displacement or kg)")
    if jiggle:
        for k, v in jiggle.items():
            lines.append(f"- {k}: n={v['n']}, median {v['median']}, IQR {v['iqr']} ({v['iqr_pct_of_median']}% of median), std {v['std']} - PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement. Large IQR here = framing/costume changes across the cooking steps and the pan close-ups, not jiggle.")
    else:
        lines.append("- NOT MEASURED: fewer than 30 mask-width rows.")
    lines.append("")
    lines.append("## Overlay")
    lines.append(f"- `overlays/v{NUM}_overlay.mp4` + peak stills at frames {L['stills']}.")
    lines.append("- `v469_body_regions_overlay.mp4` (body-regions verification overlay).")
    lines.append("- No tongue column exists in this tracker output - visible mouth interior is NOT in any CSV, never inferred.")
    lines.append("")
    with open(os.path.join(folder, "REPORT.md"), "w") as f:
        f.write("\n".join(lines))
    src = os.path.join(folder, "v469.mp4")
    overlay_run(src, f"video{NUM}", f"v{NUM}", 0, frames - 1,
                f"VIDEO {NUM} - {L['short']}", L["stills"], f"v{NUM}_overlay.mp4")
    print(f"FINALIZED video{NUM}", flush=True)

if __name__ == "__main__":
    main()
