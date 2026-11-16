#!/usr/bin/env python3
"""Generic finalize for batch 470-474.
Usage: python3 finalize.py NUM
Reads a per-video label config from batch dir: labelsNNN.json with keys:
  label, short, motion_type, stills (list of frame numbers), extra,
  body_lines (list of REPORT body-region bullet strings),
  download (dict: file, sha256, codec, width, height, fps, duration_s, nominal_frames),
  tracking_source (str), lockon (str), segments_note (str, optional)
Writes videoNNN_motion_notes.json + REPORT.md, runs the overlay (venv python).
"""
import json, os, sys

BASE = "/home/hatch/workspace/video-mocap"
sys.path.insert(0, BASE)
from make_overlays_job1 import run as overlay_run

def main():
    num = int(sys.argv[1])
    folder = os.path.join(BASE, f"video{num}")
    L = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f"labels{num}.json")))
    stats_doc = json.load(open(os.path.join(folder, f"stats{num}.json")))
    stats = stats_doc["stats"]; maxima = stats_doc["maxima"]; jiggle = stats_doc["jiggle"]
    frames = stats["frames"]
    segdoc = json.load(open(os.path.join(folder, "segments.json")))
    segs = segdoc["segments"]
    notes = {"video": num,
             "share_url": L["share_url"],
             "canonical_url": L["canonical_url"],
             "owner": L.get("owner"),
             "caption": L.get("caption", ""),
             "download": L["download"],
             "tracking_source": L["tracking_source"],
             "track_counts": stats, "blendshape_maxima": maxima, "jiggle_proxy": jiggle,
             "scene_cuts_frames": segdoc["cuts_frames"],
             "segments": segs,
             "motion_label": L["label"],
             "motion_type_derived": L["motion_type"],
             "body_regions": f"v{num}_body_regions.csv + v{num}_body_regions_summary.json (BODY-CHANNELS-SPEC v1.0)",
             "lockon": L["lockon"],
             "tongue": "No tongue column in tracker output. Any visible tongue is reference only, never tracked.",
             "status": "TRACKED"}
    json.dump(notes, open(os.path.join(folder, f"video{num}_motion_notes.json"), "w"), indent=2)
    lines = []
    lines.append(f"# Video {num} — REPORT\n")
    lines.append("## Source")
    lines.append(f"- Share (verbatim): {L['share_url']}")
    lines.append(f"- Canonical: {L['canonical_url']}")
    lines.append(f"- Owner (yt-dlp resolve): {L.get('owner')}")
    if L.get("caption"):
        lines.append(f"- Caption: \"{L['caption']}\"")
    lines.append("")
    lines.append("## Download (pinned route)")
    d = L["download"]
    lines.append(f"- File: `{d['file']}` — {d['size']} B, {d['codec']}, {d['width']}x{d['height']}, {d['fps']} fps, {d['duration_s']} s, SHA-256 `{d['sha256']}`.")
    lines.append(f"- Tracking source: `{L['tracking_source']}`.")
    lines.append("")
    lines.append("## Content")
    lines.append(f"- {L['label']}")
    lines.append(f"- {L['extra']}")
    lines.append("")
    lines.append(f"## Segments ({len(segs)}; cuts from ffmpeg scene detection gt(scene,0.35), pts_time x fps; labels from viewed boundary frames)")
    for s in segs:
        lines.append(f"- f{s['start_frame']}–{s['end_frame']} ({s['start_s']}–{s['end_s']} s): {s['label']}")
    lines.append("")
    lines.append("## Tracking")
    lines.append("- Tracker: MediaPipe Tasks (pose 33, face 478 + 52 blendshapes, hands 2x21, selfie segmentation), venv python + LD_LIBRARY_PATH lib fix, every frame.")
    lines.append(f"- Lock-on: {L['lockon']}")
    lines.append("")
    lines.append("## Tracks")
    lines.append(f"- Pose, 33 landmarks: **{stats['pose']}/{frames}**")
    lines.append(f"- Face mesh, 478 landmarks: **{stats['face_mesh']}/{frames}**; face blendshapes, 52 categories: **{stats['blendshapes']}/{frames}**")
    lines.append(f"- Eyes/lips derived table: **{stats['eyes_lips']}/{frames}**")
    lines.append(f"- Hands, 2x21: **{stats['hands']}/{frames}** ({stats['hands_one']} one-hand, {stats['hands_two']} two-hand)")
    lines.append(f"- Silhouette + body parameters: {stats['body_rows']} rows; silhouette-detected frames: {stats['seg_detected']}/{frames}")
    lines.append("")
    lines.append("## Face peaks (blendshape maxima, TRUE frame numbers, detected frames only, 0.0–1.0)")
    if maxima:
        for k, v in sorted(maxima.items(), key=lambda kv: -kv[1]["max"])[:8]:
            lines.append(f"- {k}: {v['max']} @f{v['frame']} (median {v['median']})")
    else:
        lines.append("- NONE — face mesh never detected in this clip, so no blendshape maxima exist. Recorded, never filled.")
    lines.append("")
    lines.append("## Body regions (BODY-CHANNELS-SPEC v1.0, pixels/normalised only, never cm)")
    for b in L["body_lines"]:
        lines.append(f"- {b}")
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
    src = os.path.join(folder, L["tracking_source"])
    overlay_run(src, f"video{num}", f"v{num}", 0, frames - 1,
                f"VIDEO {num} - {L['short']}", L["stills"], f"v{num}_overlay.mp4")
    print(f"FINALIZED video{num}", flush=True)

if __name__ == "__main__":
    main()
