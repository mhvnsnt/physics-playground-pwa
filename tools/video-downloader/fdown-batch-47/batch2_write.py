#!/usr/bin/env python3
"""Write REPORT.md, RECOVERED.md, motion-notes JSON, results JSON for one batch-2 video.
Content/lesson strings come from a JSON sidecar passed as argv[2]."""
import json, os, sys
VM = "/home/hatch/workspace/video-mocap"
RES = "/home/hatch/workspace/fdown-batch-47/results"

def write_video(n, meta):
    d = os.path.join(VM, f"video{n}")
    stats = json.load(open(os.path.join(d, "stats.json")))
    s = stats
    sil = s["silhouette_px_median"]
    sil_txt = ", ".join(f"{k}: {v}" for k, v in sil.items())
    report = f"""# Video {n} — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim): {meta['share']}
- Canonical reel: {meta['canonical']}
- Owner/caption: **unknown (no caption returned — not invented)**{meta.get('owner_note', '')}
- Route history: yt-dlp FAILED first ({meta['fail_class']}; see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, highest MP4 quality offered, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and verified.

## File (verified)
- v{n}.mp4 — {meta['bytes']:,} B, {meta['codec']}, {meta['width']}×{meta['height']}, {meta['fps']} fps, {meta['duration_s']} s (ffprobe), {s['frames']} frames tracked (OpenCV read).
- SHA-256: `{meta['sha256']}`
- No H.264 working copy needed (source reads fully in OpenCV; the H.264-copy step applies to codecs that read 0 frames, e.g. AV1 originals — not the case here).
- Tracker: track{n}.py (adapted from track142.py; MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL).
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg`.

## Content (frame-checked)
{meta['content']}

## Tracks (every frame at source fps; counts are detected frames out of {s['frames']})
- Pose, 33 landmarks: v{n}_pose.csv — **{s['pose_det']}/{s['frames']}**
- Face mesh, 478 landmarks: v{n}_face_mesh.csv — **{s['face_det']}/{s['frames']}**
- Face blendshapes, 52 categories: v{n}_face_blendshapes.csv — **{s['blend_det']}/{s['frames']}**
- Eyes/lips derived table: v{n}_eyes_lips.csv — **{s['eyes_det']}/{s['frames']}**
- Hands, 2×21: v{n}_hands.csv — **{s['hand_frames']}/{s['frames']}** frames with at least one hand ({s['both_hands']} with both hands)
- Silhouette + body parameters: v{n}_body_params.csv — **{s['body_params_rows']}/{s['frames']}** rows ({s['seg_frames']} with segmentation)

## Body parameters (honesty rules)
- Filter: upright filter {s['upright_pass']}/{s['frames']} pass (pose detected AND |shoulder–hip vertical span| ≥ 0.15, i.e. torso upright rather than flat/kneeling); horizontal-adapted medians below use all pose-detected frames
- Pose medians (normalised, NOT cm): shoulder width {s['pose_norm_median_upright']['shoulder_width']}, hip width {s['pose_norm_median_upright']['hip_width']} (upright filter); hip centre median (all pose frames) cx {s['hip_median_horiz']['hip_cx']}, cy {s['hip_median_horiz']['hip_cy']}, cx range {s['hip_median_horiz']['hip_cx_range']}, cy range {s['hip_median_horiz']['hip_cy_range']}
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — 2D projection spans, arms included where they fall on the row): {{{sil_txt}}}. Circumference-style figures are pi × row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {json.dumps(s['jiggle_proxies_detrend_sd'])} — motion-dominated; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: {meta['buttocks']}
- Thigh gap: {meta['thigh_gap']}
- Knees: left knee visibility ≥0.5 on {s['knee_vis_ge05']['l_knee']}/{s['frames']} frames, right knee {s['knee_vis_ge05']['r_knee']}/{s['frames']}. Hands: {s['hand_frames']}/{s['frames']} frames. Segmentation frames {s['seg_frames']}/{s['frames']}. Mask row widths are silhouette spans at landmark rows, NOT anatomical widths; circumference figures are pi x row width, pixels only, NOT cm, NOT tape.

## Blender / gameplay lessons (only what is visible)
{meta['lessons']}

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
"""
    open(os.path.join(d, "REPORT.md"), "w").write(report)
    recovered = f"""# Video {n} — RECOVERED (was FAILED, now tracked)

Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, highest MP4 quality offered) after Jay authorised FDown browser use for struggling videos. File verified on disk: v{n}.mp4, {meta['bytes']:,} B, {meta['codec']}, {meta['width']}x{meta['height']}, {meta['fps']} fps, {s['frames']} frames tracked, SHA-256 {meta['sha256']}. Full deeper mocap then ran on that file (see REPORT.md).

## Original FAILED record (history kept, not erased)

From ~/workspace/failed-unverified-2026-11-03/fb-failed-browser-list-clean.md:

- Share link (verbatim): {meta['share']}
- Error class: {meta['fail_class']}
- Error (verbatim): `{meta['fail_error']}`
- No file, no pose track, no motion notes were claimed at that stage — NOT faked. Next route was a live-browser download, which the FDown browser route has now supplied (public link box, no login, no private-video tool).
"""
    open(os.path.join(d, "RECOVERED.md"), "w").write(recovered)
    motion = {
        "video": int(n), "share_url": meta['share'], "canonical_url": meta['canonical'],
        "owner": "unknown (no caption returned — not invented)",
        "caption": meta.get('caption', ""),
        "bytes": meta['bytes'], "sha256": meta['sha256'], "codec": meta['codec'],
        "resolution": f"{meta['width']}x{meta['height']}", "fps": meta['fps'],
        "duration_s": meta['duration_s'], "frames": s['frames'],
        "tracks": {"pose": s['pose_det'], "face_mesh": s['face_det'], "blendshapes": s['blend_det'],
                   "eyes_lips": s['eyes_det'], "hands_frames": s['hand_frames'],
                   "body_params_rows": s['body_params_rows']},
        "body_params_pose_norm_median": {
            "shoulder_width_pose_norm_median_upright": s['pose_norm_median_upright']['shoulder_width'],
            "hip_width_pose_norm_median_upright": s['pose_norm_median_upright']['hip_width'],
            "hip_cx_median_horiz": s['hip_median_horiz']['hip_cx'],
            "hip_cy_median_horiz": s['hip_median_horiz']['hip_cy'],
            "hip_cx_range_horiz": s['hip_median_horiz']['hip_cx_range'],
            "hip_cy_range_horiz": s['hip_median_horiz']['hip_cy_range']},
        "silhouette_row_width_px_median": sil,
        "jiggle_proxies_detrend_sd": s['jiggle_proxies_detrend_sd'],
        "buttocks": meta['buttocks'],
        "blender_lessons": meta['lessons_list'],
        "recovery": f"yt-dlp {meta['fail_class']}, recovered via FDown browser download 2026-11-04, public link box only",
        "notes": meta['thigh_gap'] + f" Knee visibility: left knee >=0.5 on {s['knee_vis_ge05']['l_knee']}/{s['frames']} frames, right knee {s['knee_vis_ge05']['r_knee']}/{s['frames']}. Hands: {s['hand_frames']}/{s['frames']} frames. Segmentation frames {s['seg_frames']}/{s['frames']}. Mask row widths are silhouette spans at landmark rows, NOT anatomical widths; circumference figures are pi x row width, pixels only, NOT cm, NOT tape.",
    }
    open(os.path.join(d, f"video{n}_motion_notes.json"), "w").write(json.dumps(motion, indent=2))
    result = {
        "video": int(n), "share_url": meta['share'],
        "reel_id": meta.get('reel_id'), "file_bytes": meta['bytes'], "sha256": meta['sha256'],
        "codec": meta['codec'], "width": meta['width'], "height": meta['height'],
        "fps": meta['fps'], "duration_s": meta['duration_s'], "frames": s['frames'],
        "owner": None, "caption": meta.get('caption', "") or None,
        "content": meta['content'],
        "tracks": motion["tracks"],
        "body_params_median": motion["body_params_pose_norm_median"],
        "silhouette_px_median": sil,
        "honesty_notes": meta['thigh_gap'] + " " + meta['buttocks'],
        "blender_lesson": " ".join(meta['lessons_list']),
        "recovery": motion["recovery"],
    }
    os.makedirs(RES, exist_ok=True)
    json.dump(result, open(os.path.join(RES, f"v{n}.json"), "w"), indent=2)
    print(f"v{n} docs written")

if __name__ == "__main__":
    n = sys.argv[1]
    meta = json.load(open(sys.argv[2]))
    write_video(n, meta)
