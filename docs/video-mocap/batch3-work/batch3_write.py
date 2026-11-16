#!/usr/bin/env python3
"""Write REPORT.md + motion-notes JSON + RECOVERED.md + summary JSON for one batch-3 video.
Usage: batch3_write.py <num>. Reads meta from batch3-work/batch3.log, stats from batch3-work/.
Does NOT touch MASTER-INDEX, video 148, or video 44."""
import os, sys, json, re

BASE = "/home/hatch/workspace/video-mocap"
WORK = "/home/hatch/workspace/batch3-work"
OUTDIR = "/home/hatch/workspace/fdown-batch-47/results"
os.makedirs(OUTDIR, exist_ok=True)

CONTENT = {
48: dict(share="https://www.facebook.com/share/r/1LReJP36n6/", reel="2576833822705709",
  content="One woman with red curly hair, in a white T-shirt and light-coloured underwear, dancing in a bedroom with purple LED strip lights. Mostly back view with hip/shake movement, turning to face the camera smiling at the start and end. Clothed throughout; no other person; camera is very close for much of the clip.",
  lessons=["Back-view hip/shake dance timing and turn-to-camera transitions — a reference for hip dance movement, NOT a walk or a poke reference.",
           "Close camera means pose landmarks run out of frame at times (hip ranges include out-of-frame values) — do NOT use this clip as a clean full-body reference or as body measurements.",
           "No poke/press/contact appears — teaches no dent or press timing; do not use for belly-poke parameters."],
  buttocks="Visible in back view, clothed (underwear); any central line is clothing, NOT a measured anatomical separation; no 3D depth claimed.",
  extra="360P only — the only direct download FDown offered for this video; recorded plainly. Tracker ran on the original H.264 file (no working copy needed)."),
49: dict(share="https://www.facebook.com/share/r/1CZhGjbJuu/", reel="2011705146085502",
  content="One woman in an orange bikini bottom and blue bikini top, leaning out of a car sunroof beside a lake, posing and moving to the camera in selfie style. Mostly back view, turning to face the camera. On-screen Instagram handle @KAYMONROE is visible in the frames. Clothed throughout; no other person.",
  lessons=["Leaning-out-of-sunroof posing and back-view hip movement in a selfie-held shot — a reference for leaning poses, NOT a walk or a poke reference.",
           "Selfie camera moves with the subject, so hip-centre movement mixes camera motion with body motion — do NOT read hip_cx/cy drift as pure body travel.",
           "No poke/press/contact appears — teaches no dent or press timing; do not use for belly-poke parameters."],
  buttocks="Visible in back view, clothed (swimwear); any central line is clothing, NOT a measured anatomical separation; no 3D depth claimed.",
  extra="Tracker ran on the original H.264 file (no working copy needed). On-screen handle @KAYMONROE is observed in the frames; no other owner/caption metadata was returned."),
51: dict(share="https://www.facebook.com/share/r/1CanyCCRwn/", reel="1700013287305335",
  content="A compilation of several short back-view dance clips of different women in swimwear/lingerie-style outfits, indoors (bedroom, hallway, kitchen, plain wall). Outfits change between clips (yellow fishnet-style, black thong-style, black bikini, leopard bodysuit). No single continuous person across the whole clip.",
  lessons=["COMPILATION WARNING: the single-pose tracker follows whoever is largest/central in each clip, so the pose track is NOT one continuous person's motion — do NOT use it as a single dance clip.",
           "Variety of back-view hip dance movement across clips — useful only as separate short references, cut by clip, NOT as a continuous motion.",
           "No poke/press/contact appears — teaches no dent or press timing; do not use for belly-poke parameters."],
  buttocks="Visible in back view in the clips, clothed; any central line is clothing, NOT a measured anatomical separation; no 3D depth claimed. Figures mix several people and must not be averaged into one body.",
  extra="Square 720x720 frame. Tracker ran on the original H.264 file (no working copy needed)."),
52: dict(share="https://www.facebook.com/share/v/1DANcEqDz2/", reel="893416328381821",
  content="One woman with long curly hair, in a pink and black lingerie-style dress, dancing in what looks like a restaurant/bar interior, facing the camera with side and front views, arm and hand gestures, and turns. A music sticker is visible at the bottom of the frames. Clothed throughout; no other person in focus.",
  lessons=["Front-facing dance with turns and arm/hand gestures in an indoor public space — a reference for front dance and turn transitions, NOT a walk or a poke reference.",
           "Full body is in frame for most of the clip, so this is a cleaner full-body dance reference than the close-camera clips in this batch.",
           "No poke/press/contact appears — teaches no dent or press timing; do not use for belly-poke parameters."],
  buttocks="Visible in side/back turns, clothed; any central line is clothing, NOT a measured anatomical separation; no 3D depth claimed.",
  extra="Source codec is VP9 (720x1278, not exactly 720x1280). OpenCV read all 2154 frames from the original VP9 file, so NO H.264 working copy was made and tracking ran on the original v052.mp4."),
54: dict(share="https://www.facebook.com/share/r/1DfGBXvD34/", reel="2545098445947587",
  content="One woman in light-coloured swimwear, bent forward at the waist with hands on the floor in a hallway in front of a blue door and brick wall, moving her hips. Wide shot — the subject is small in the frame. A TikTok watermark is visible but its handle is not legible in the frame checks, so no handle is claimed. Clothed throughout; no other person.",
  lessons=["Bent-forward hip movement in a wide hallway shot — a reference for bent-forward hip motion, NOT a walk or a poke reference.",
           "Subject is small in the frame, so pose resolution is low — do NOT use this clip for fine detail (hands, face, small joints).",
           "No poke/press/contact appears — teaches no dent or press timing; do not use for belly-poke parameters."],
  buttocks="Visible in bent-forward back view, clothed (swimwear); any central line is clothing, NOT a measured anatomical separation; no 3D depth claimed.",
  extra="Downloaded once only — the source list noted a duplicate row for video 54 (same link/error in two result files); it is counted once in this batch. Tracker ran on the original H.264 file."),
57: dict(share="https://www.facebook.com/share/r/1A7RyNaJjK/", reel="683417310993857",
  content="One woman with long dark hair and a tattooed arm, in a black and white bodysuit, dancing and posing indoors by a window, crouching and raising her arms. The footage has a strong green tint/filter, so her skin appears green in the frames — that is a colour filter, not claimed as body paint. Clothed throughout; no other person.",
  lessons=["Crouch-to-stand posing and arm-raise dance movement — a reference for crouch poses and arm timing, NOT a walk or a poke reference.",
           "Green colour filter means skin/texture colour in this clip is NOT a usable colour reference for a model.",
           "No poke/press/contact appears — teaches no dent or press timing; do not use for belly-poke parameters."],
  buttocks="Visible in back/side turns, clothed (bodysuit); any central line is clothing, NOT a measured anatomical separation; no 3D depth claimed.",
  extra="Actual pixels 576x1024, NOT the 720P label FDown showed. Tracker ran on the original H.264 file."),
59: dict(share="https://www.facebook.com/share/r/19e7Jx8LVQ/", reel="1072109028837727",
  content="One woman with long braids, in a light blue cropped zip top, pink shorts and red shoes, dancing in a living room — stepping, bending forward, swinging her hair and gesturing with her arms. Clothed throughout; no other person.",
  lessons=["Casual living-room dance with hair/head swing on forward bends — a reference for hair-swing timing with head movement, NOT a walk or a poke reference.",
           "Full body in frame, front view for most of the clip — a usable full-body dance reference at this batch's scale.",
           "No poke/press/contact appears — teaches no dent or press timing; do not use for belly-poke parameters."],
  buttocks="Visible in back turns, clothed (shorts); any central line is clothing, NOT a measured anatomical separation; no 3D depth claimed.",
  extra="Tracker ran on the original H.264 file (no working copy needed)."),
70: dict(share="https://www.facebook.com/share/r/1Ch58rrL6r/", reel="1130322939383143",
  content="One woman in a white crop top and blue mini skirt, standing in a room with her hands on her head/hair, swaying her hips with small movements. Front view throughout; the five frame checks look very similar because the movement is subtle. Clothed throughout; no other person.",
  lessons=["Low-amplitude hip sway with hands-on-head arm pose — a reference for subtle idle sway, NOT a vigorous dance, NOT a walk or a poke reference.",
           "Because movement is small, this clip is better for idle/sway timing than for large dance motion; do NOT stretch its small hip movement into a big dance.",
           "No poke/press/contact appears — teaches no dent or press timing; do not use for belly-poke parameters."],
  buttocks="Visible in front view only as clothed hips; back view NOT VISIBLE in the frame checks, so no back-view figure is claimed; no 3D depth claimed.",
  extra="Actual pixels 480x992, NOT the 720P label FDown showed. Tracker ran on the original H.264 file."),
85: dict(share="https://www.facebook.com/share/r/1DrPUnbgwk/", reel="2288844618622801",
  content="One woman in a white polka-dot jumpsuit, posing and slowly turning in a room with a treadmill — front, back and side views, hand on hip and on stomach, showing the outfit. An on-screen comment ('Love your outfit where did you get it up??') is visible in the first frame check. Clothed throughout; no other person.",
  lessons=["Slow outfit-showcase turning sequence (front/back/side posing) — a reference for turn-around posing, NOT a dance, NOT a walk or a poke reference.",
           "Turning is slow and controlled, so this is a good reference for pose-turn timing rather than dance timing.",
           "No poke/press/contact appears — teaches no dent or press timing; do not use for belly-poke parameters."],
  buttocks="Visible in back-view turns, clothed (jumpsuit); any central line is clothing, NOT a measured anatomical separation; no 3D depth claimed.",
  extra="Tracker ran on the original H.264 file (no working copy needed)."),
89: dict(share="https://www.facebook.com/share/r/19dUf6WV5c/", reel="1712752400462329",
  content="One woman with blonde hair, in a red and white polka-dot crop top and red pants, dancing and turning in a bathroom with a glass shower behind her — front, side and back views, with arm extensions and reaches. Clothed throughout; no other person.",
  lessons=["Turning dance with arm extensions/reaches in a bathroom setting — a reference for turn transitions and arm-reach timing, NOT a walk or a poke reference.",
           "Full body in frame for most of the short clip, front/side/back — a compact turning-dance reference.",
           "No poke/press/contact appears — teaches no dent or press timing; do not use for belly-poke parameters."],
  buttocks="Visible in back-view turns, clothed (pants); any central line is clothing, NOT a measured anatomical separation; no 3D depth claimed.",
  extra="Tracker ran on the original H.264 file (no working copy needed)."),
94: dict(share="https://www.facebook.com/share/r/1FHisv1PVp/", reel="4504925726392306",
  content="One woman with a long braid, cow-ear headband and cow face paint/filter, in a black tank top and white pants, dancing in a living room near stairs — arms out, head movements, stepping. Clothed throughout; no other person.",
  lessons=["Playful costume dance with wide arm poses and head movement — a reference for wide-arm dance posing, NOT a walk or a poke reference.",
           "Face paint/filter may reduce face-track reliability — check the face frame count before using this clip as a face reference.",
           "No poke/press/contact appears — teaches no dent or press timing; do not use for belly-poke parameters."],
  buttocks="Back view NOT VISIBLE in the frame checks (front/side dance only), so no back-view figure is claimed; no 3D depth claimed.",
  extra="Tracker ran on the original H.264 file (no working copy needed)."),
98: dict(share="https://www.facebook.com/share/r/1LufuqBzKZ/", reel="1647423987394831",
  content="One woman with long bright red hair, in a grey crop top and brown shorts, dancing and posing in a room — hands on her hair/head, hip movement, front view throughout. Clothed throughout; no other person.",
  lessons=["Front-view dance with hands-in-hair arm pose and hip sway — a reference for hands-on-hair posing with hip movement, NOT a walk or a poke reference.",
           "Arms are up on the head for much of the clip, so hand tracking is limited while the arms are raised — use the pose track, not the hands, for the arm pose.",
           "No poke/press/contact appears — teaches no dent or press timing; do not use for belly-poke parameters."],
  buttocks="Back view NOT VISIBLE in the frame checks (front view only), so no back-view figure is claimed; no 3D depth claimed.",
  extra="Actual pixels 576x1024, NOT the 720P label FDown showed. Tracker ran on the original H.264 file. This link was also one of the two links Jay re-sent on 2026-11-03 as a video-study addition; it is the same video 98, not an extra video."),
}

FAILURE = {
48: "ERROR: [facebook] 2576833822705709: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U",
49: "ERROR: [facebook] 2011705146085502: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U",
51: "ERROR: [facebook] 1700013287305335: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U",
52: "ERROR: [facebook] 893416328381821: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U",
54: "ERROR: [facebook] 2545098445947587: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U",
57: "ERROR: [facebook] 683417310993857: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U",
59: "ERROR: [facebook] 1072109028837727: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U",
70: "ERROR: [facebook] 1130322939383143: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U",
85: "ERROR: [facebook] 2288844618622801: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U",
89: "ERROR: [facebook] 1712752400462329: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U",
94: "ERROR: [facebook] 4504925726392306: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U",
98: "ERROR: [facebook] 1647423987394831: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U",
}

def parse_meta(num):
    log = open(os.path.join(WORK, "batch3.log")).read()
    m = None
    for mm in re.finditer(rf"v{num}: bytes=(\d+) sha256=([0-9a-f]+) codec=(\S+) (\d+)x(\d+) fps=(\S+) dur=(\S+)", log):
        m = mm
    assert m, f"no meta in batch3.log for v{num}"
    b, sha, codec, w, h, fps_s, dur = m.groups()
    if "/" in fps_s:
        a, bb = fps_s.split("/"); fps = round(int(a) / int(bb), 3)
    else:
        fps = float(fps_s)
    codec_map = {"h264": "H.264", "vp9": "VP9", "av1": "AV1"}
    return dict(bytes=int(b), sha256=sha, codec=codec_map.get(codec, codec), width=int(w), height=int(h),
                fps=fps, duration_s=float(dur))

def main():
    num = int(sys.argv[1])
    n = f"{num:03d}"
    folder = os.path.join(BASE, f"video{n}")
    assert os.path.exists(os.path.join(folder, f"v{n}_pose.csv")), f"v{num} CSVs missing"
    meta = parse_meta(num)
    stats = json.load(open(os.path.join(WORK, f"batch3_stats_{n}.json")))
    c = CONTENT[num]
    frames = stats["frames"]
    pm = stats["pose_medians"]
    sil = stats["silhouette_px_median"]
    jig = stats["jiggle_proxies"]
    upright = stats["upright_frames"]
    pose_det = stats["pose_det"]
    if pose_det:
        filt_note = (f"Upright filter: {upright}/{pose_det} pose-detected frames have shoulders above hips in image coords; "
                     f"medians below are over all pose-detected frames, not upright-only, so they include back-view/turning frames — projection, NOT anatomical widths.")
    else:
        filt_note = "No pose-detected frames; no medians are meaningful."
    sil_txt = ", ".join(f"{k}: {v}" for k, v in sil.items())
    report = f"""# Video {num} — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim, from Jay): {c['share']}
- Canonical reel: https://www.facebook.com/reel/{c['reel']}
- Owner/caption: not returned by the failed yt-dlp run and not invented; see content note below.
- Route history: yt-dlp FAILED first ("Cannot parse data" on the CLI forms; see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and verified.
- {c['extra']}

## File (verified)
- v{num}.mp4 — {meta['bytes']} B, {meta['codec']}, {meta['width']}×{meta['height']}, {meta['fps']} fps, {meta['duration_s']} s, {frames} frames tracked (ffprobe duration vs tracked frames may differ by a few frames at the tail).
- SHA-256: `{meta['sha256']}`
- Tracker: track{num}.py (MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL). Tracking ran on v{num}.mp4 itself.
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg` plus `frames/contact_sheet.jpg`.

## Content (frame-checked)
{c['content']}

## Tracks (every frame at source fps; counts are detected frames out of {frames})
- Pose, 33 landmarks: v{num}_pose.csv — **{pose_det}/{frames}**
- Face mesh, 478 landmarks: v{num}_face_mesh.csv — **{stats['face_det']}/{frames}**
- Face blendshapes, 52 categories: v{num}_face_blendshapes.csv — **{stats['blend_det']}/{frames}**
- Eyes/lips derived table: v{num}_eyes_lips.csv — **{stats['eyes_det']}/{frames}**
- Hands, 2×21: v{num}_hands.csv — **{stats['hands_frames']}/{frames}** frames with at least one hand
- Silhouette + body parameters: v{num}_body_params.csv — **{stats['body_rows']}/{frames}** rows; segmentation present on {stats['seg_det']} rows

## Body parameters (honesty rules)
- Filter: {filt_note}
- Pose medians (normalised, NOT cm): {json.dumps(pm)}
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — body diagonal/projection spans): {{{sil_txt}}}. Circumference-style figures are pi × row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {json.dumps(jig)} — motion-dominated by dance/turns; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: {c['buttocks']}
- Thigh gap: NO numeric figure is reported — 2D mask-row intervals are projection, not a tape measurement, and the view (back/turning/close) does not give a clean frontal gap. Knee visibility: left knee >=0.5 on {stats['knee_vis']['l_knee_ge05']}/{pose_det} pose-detected frames, right knee {stats['knee_vis']['r_knee_ge05']}/{pose_det}.

## Blender / gameplay lessons (only what is visible)
{chr(10).join('- ' + L for L in c['lessons'])}

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
"""
    with open(os.path.join(folder, "REPORT.md"), "w") as f:
        f.write(report)
    notes = {
        "video": num, "share_url": c["share"],
        "canonical_url": f"https://www.facebook.com/reel/{c['reel']}",
        "owner": None, "caption": None,
        "bytes": meta["bytes"], "sha256": meta["sha256"], "codec": meta["codec"],
        "resolution": f"{meta['width']}x{meta['height']}", "fps": meta["fps"],
        "duration_s": meta["duration_s"], "frames": frames,
        "tracks": {"pose": pose_det, "face_mesh": stats["face_det"],
                   "blendshapes": stats["blend_det"], "eyes_lips": stats["eyes_det"],
                   "hands_frames": stats["hands_frames"], "body_params_rows": stats["body_rows"]},
        "body_params_pose_norm_median": pm,
        "silhouette_row_width_px_median": sil,
        "jiggle_proxies_detrend_sd": jig,
        "buttocks": c["buttocks"],
        "blender_lessons": c["lessons"],
        "recovery": "yt-dlp Cannot parse data, recovered via FDown browser download 2026-11-04, public link box only",
        "notes": c["extra"] + " " + filt_note,
    }
    with open(os.path.join(folder, f"video{num}_motion_notes.json"), "w") as f:
        json.dump(notes, f, indent=2)
    recovered = f"""# Video {num} — RECOVERED (was FAILED, now tracked)

Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, no login, no private-video tool) after Jay authorised FDown browser use for struggling videos. File verified on disk: v{num}.mp4, {meta['bytes']} B, {meta['codec']}, {meta['width']}x{meta['height']}, {meta['fps']} fps, {frames} frames tracked, SHA-256 {meta['sha256']}. Full deeper mocap then ran on that file (see REPORT.md).

## Original FAILED record (history kept, not erased)

From ~/workspace/failed-unverified-2026-11-03/fb-failed-browser-list-clean.md, Video {num}:

- Share link (verbatim): {c['share']}
- Error class: cannot_parse_data
- Error (verbatim): `{FAILURE[num]}`

No FAILED.md existed in this folder (folder was created by this job, or by its pre-reboot run), so there is no separate FAILED.md text to preserve beyond the failed-list record quoted above.
"""
    with open(os.path.join(folder, "RECOVERED.md"), "w") as f:
        f.write(recovered)
    summary = {
        "video": num, "share_url": c["share"], "reel_id": c["reel"],
        "bytes": meta["bytes"], "sha256": meta["sha256"], "codec": meta["codec"],
        "width": meta["width"], "height": meta["height"], "fps": meta["fps"],
        "duration_s": meta["duration_s"], "frames": frames,
        "owner": None, "caption": None,
        "content": c["content"],
        "tracks": notes["tracks"],
        "body_params_pose_norm_median": pm,
        "silhouette_row_width_px_median": sil,
        "jiggle_proxies_detrend_sd": jig,
        "honesty_notes": filt_note + " Thigh gap: no numeric figure (2D projection only). No cm, no retarget, no ARKit/Rokoko.",
        "blender_lessons": c["lessons"],
    }
    with open(os.path.join(OUTDIR, f"v{num:03d}.json"), "w") as f:
        json.dump(summary, f, indent=2)
    print(f"v{num}: wrote REPORT.md, motion-notes JSON, RECOVERED.md, summary JSON")

if __name__ == "__main__":
    main()
