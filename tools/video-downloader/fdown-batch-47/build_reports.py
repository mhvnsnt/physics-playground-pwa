#!/usr/bin/env python3
"""Build REPORT.md, RECOVERED.md, motion-notes JSON and results JSON for one batch-4 video.
Usage: build_reports.py N  — reads stats via stats.py, CONTENT dict filled by hand after frame checks."""
import json, subprocess, sys, os

VM = "/home/hatch/workspace/video-mocap"
OUT = "/home/hatch/workspace/fdown-batch-47/results"

META = {
    99: dict(share="https://www.facebook.com/share/r/1Fx1QPPjnD/", reel="28969319499330908",
             bytes=11136405, sha="82ce40b1df3ae338f771bfd03d7da814dbd7db338dc754dd116d62858c536b9f",
             codec="H.264", w=720, h=1280, fps=30, dur=51.467,
             fail="ERROR: [facebook] 28969319499330908: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U",
             srcfile="batch59_100_results.json"),
    111: dict(share="https://www.facebook.com/share/r/1CrJr67a3n/", reel="1417213137274107",
             bytes=3748474, sha="bd2dec7712746402734382c728008fd88170a92c320a4efdeadf49c7a67eee25",
             codec="H.264", w=720, h=1280, fps=30, dur=12.533,
             fail="ERROR: [facebook] 1417213137274107: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U",
             srcfile="batch106_115_results.json"),
    112: dict(share="https://www.facebook.com/share/r/1F5BX2R5GB/", reel="1126034766576225",
             bytes=3883330, sha="220b35b9fda8edea5c2a6392a611062abe0df9e5529ef6bdbac6c79fa8738d7d",
             codec="H.264", w=720, h=1280, fps=30, dur=19.6,
             fail="ERROR: [facebook] 1126034766576225: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U",
             srcfile="batch106_115_results.json"),
    113: dict(share="https://www.facebook.com/share/r/1Cgov41whe/", reel="3700306950138753",
             bytes=1156107, sha="b4bf81be48742dd127d1a00e0b195903e8ba71d3ed75d16641c29b569351bccb",
             codec="H.264", w=720, h=1280, fps=30, dur=11.833,
             fail="ERROR: [facebook] 3700306950138753: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U",
             srcfile="batch106_115_results.json"),
    119: dict(share="https://www.facebook.com/share/r/1A1K9fPQUD/", reel="914326901646400",
             bytes=746013, sha="26fef854e3677a7221b924023cec1411da92c541d2c1bea377e03d350f7fec94",
             codec="H.264", w=720, h=1280, fps=30, dur=10.0,
             fail="ERROR: [facebook] 914326901646400: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U",
             srcfile="batch116_120_results.json"),
    120: dict(share="https://www.facebook.com/share/r/1F1NCvnYxm/", reel="28754778424150337",
             bytes=593479, sha="88064a6081634d4adb64f940c3f47c776e2a2924f8aa3a7da12d204116a090ba",
             codec="H.264", w=720, h=1280, fps=29.997, dur=7.034,
             fail="ERROR: [facebook] 28754778424150337: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U",
             srcfile="batch116_120_results.json"),
    121: dict(share="https://www.facebook.com/share/r/1bkBhne9tU/", reel="4276275436017171",
             bytes=2259938, sha="d6bba041b6ffb299c83b9f64abf874de64422dc3afc21ea35da4719e35ad5717",
             codec="H.264", w=720, h=1280, fps=30, dur=10.5,
             fail="ERROR: [facebook] 4276275436017171: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U",
             srcfile="batch121_124_results.json"),
    124: dict(share="https://www.facebook.com/share/r/1EEtJuWxiY/", reel="2288308415238571",
             bytes=4341641, sha="7d016f787fd5f58ca4b062c1f2d5ac4969ecc01b0505f75f11e8b4eccf9f74d7",
             codec="H.264", w=720, h=1280, fps=30, dur=27.067,
             fail="ERROR: [facebook] 2288308415238571: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U",
             srcfile="batch121_124_results.json"),
    126: dict(share="https://www.facebook.com/share/r/19qPTYjV7s/", reel="1586461559152700",
             bytes=735298, sha="b53b6cffb1c0ef2d4aa27c79720e8bc1cf2299845e1ac910f49c6ece2f581967",
             codec="H.264", w=480, h=854, fps=30, dur=3.567,
             fail="ERROR: [facebook] 1586461559152700: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U",
             srcfile="batch126_129_results.json"),
    128: dict(share="https://www.facebook.com/share/r/1CuGqvmZoZ/", reel="4601740230147509",
             bytes=2275974, sha="c6fae8c783f9fec014f03fa6adc377fcac87c449aeccaa430171ae051b712356",
             codec="H.264", w=720, h=1280, fps=29.97, dur=11.712,
             fail="ERROR: [facebook] 4601740230147509: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U",
             srcfile="batch126_129_results.json"),
    130: dict(share="https://www.facebook.com/share/r/1DsLTdsscA/", reel="2146447042923797",
             bytes=1847681, sha="9b679678c5c23e434302e4e7ddc8d9f2f1af199c58bcc0bb300b9ec84c34d97f",
             codec="H.264", w=720, h=1280, fps=30, dur=12.667,
             fail="ERROR: [facebook] 2146447042923797: Cannot parse data; please report this issue on  https://github.com/yt-dlp/yt-dlp/issues?q= , filling out the appropriate issue template. Confirm you are on the latest version using  yt-dlp -U",
             srcfile="batch130_results.json + links130.json"),
}

# Filled by hand after viewing frame checks. Keys: content, buttocks, thigh, lessons (list), onscreen
CONTENT = {
    99: dict(
        content="One woman in a white top and light-coloured shorts, filmed close from behind, dancing with rhythmic hip movement in a room with a pink floral backdrop; her face is turned away for most of the clip and the framing is very close, so she is often partly out of frame. Clothed throughout, no other person.",
        buttocks="Visible in rear close-up, clothed; garment centre seam visible but no anatomical separation measured from 2D video; no 3D depth claimed.",
        thigh="Thigh gap NOT MEASURABLE as a frontal gap (rear close-up, subject cropped by the frame — only 21 mask thigh-gap rows in 1544 frames, so no gap figure is reported).",
        lessons=[
            "Close-up rear hip-dance motion — a reference for rhythmic hip sway/bounce timing and hip secondary motion, NOT a walk or a poke reference.",
            "No poke/press/contact appears — teaches no dent or press timing; do not use for belly-poke parameters.",
            "Pose widths are projection-affected by extreme close framing and partial out-of-frame poses (hip centre range spans beyond the frame) — do NOT use these as body measurements.",
            "Face layer must come from another source (only 3 face frames — face is turned away for most of the clip).",
            "Jiggle proxies are large because the subject moves in and out of close framing — motion-dominated, NOT tissue jiggle.",
        ],
        onscreen="",
        caption="unknown — not invented",
    ),
    111: dict(
        content="One woman with long red hair in a striped long-sleeve top and blue overalls-style bodysuit (horror-doll costume style), posing indoors beside a doll: side pose, then turning to face the camera, looking at the lens, with one fast camera move (motion-blurred frame). On-screen text: 'Wannnaaa play ????'. Clothed throughout, no other person.",
        buttocks="Visible in side pose, clothed; no anatomical separation measured from 2D video; no 3D depth claimed.",
        thigh="Thigh gap NOT MEASURABLE as a clean frontal gap (legs together in the front poses; side profile for the rest — mask thigh-row intervals mix limbs, so no gap figure is reported).",
        lessons=[
            "Standing pose-turn reference — side-to-front turns, gaze-to-camera and hand-to-face posing for character-select / idle posing, NOT a walk or a poke reference.",
            "No poke/press/contact appears — teaches no dent or press timing; do not use for belly-poke parameters.",
            "Strong face layer (353/376 face frames) — usable as an expression/gaze reference, unlike the face-away clips.",
            "Hip centre range extends beyond the frame during the turn — partial framing, so pose medians are projection-affected; do NOT use as body measurements.",
        ],
        onscreen=" — On-screen text: 'Wannnaaa play ????'",
        caption="On-screen text: 'Wannnaaa play ????'",
    ),
    112: dict(
        content="One woman with heavily tattooed legs in a black long-sleeve top and red shorts, dancing in a room with her back mostly to the camera: hip dancing with weight shifts, bending forward and looking back at the camera. Clothed throughout, no other person.",
        buttocks="Visible in rear view, clothed; no anatomical separation measured from 2D video; no 3D depth claimed.",
        thigh="Thigh gap NOT MEASURABLE as a frontal gap (rear view throughout; mask thigh-row intervals are rear-view limb spans, not a frontal gap, so no gap figure is reported).",
        lessons=[
            "Rear hip-dance with weight shifts and forward bends — a reference for hip sway/bounce timing and bend transitions, NOT a walk or a poke reference.",
            "No poke/press/contact appears — teaches no dent or press timing; do not use for belly-poke parameters.",
            "Hip centre ranges run far beyond the frame in close bend frames — partial out-of-frame poses; pose medians are projection-affected, do NOT use as body measurements.",
            "Face layer is sparse (58/588 face frames — face mostly away from camera); face must come from another source.",
            "Jiggle proxies are large — motion-dominated by dance/bend transitions, NOT tissue jiggle.",
        ],
        onscreen="",
        caption="unknown — not invented",
    ),
    113: dict(
        content="One woman on a mat in a room holding a static extended spine stretch (child's-pose-like: arms stretched forward on the mat, hips back over her knees), wearing a black top and yellow shorts. On-screen text: 'Stretch Your Spine and make space for: Breathing, Inner Stability, Emotional Release'. The pose is held almost unchanged through the clip. Clothed throughout, no other person.",
        buttocks="Visible in side/back profile in the kneeling stretch, clothed; lobe separation / crack line NOT VISIBLE as a separation line in this pose; no 3D depth claimed.",
        thigh="Thigh gap NOT MEASURABLE (kneeling side profile, legs folded — 0 mask thigh-gap rows in 355 frames, so no gap figure is reported).",
        lessons=[
            "Held kneeling spine-stretch / child's-pose hold — a reference for static stretch poses and spine-extension lines, NOT a walk or a poke reference.",
            "No poke/press/contact appears — teaches no dent or press timing; do not use for belly-poke parameters.",
            "Static hold gives near-zero jiggle proxies (0.001–0.002) — a stillness baseline, NOT tissue jiggle; do not read stillness as stiffness.",
            "Pose widths collapse in distant side profile (shoulder median 0.0054, hip 0.0124 normalised) — projection/distance artefacts, NOT anatomical widths.",
            "Face layer must come from another source (0 face frames — face is down toward the mat) and hands read 0/355 (hands flat on the mat at the frame edge, too small/distant for the hand tracker).",
        ],
        onscreen=" — On-screen text: 'Stretch Your Spine and make space for: Breathing, Inner Stability, Emotional Release'",
        caption="On-screen text: 'Stretch Your Spine and make space for: Breathing, Inner Stability, Emotional Release'",
    ),
    119: dict(
        content="One woman filmed close from behind, wearing a jack-o'-lantern pumpkin head covering, a colourful bikini top and grey bottoms, with pumpkin-face body paint, standing mostly still with only slight shifts, in a room with a pink floral backdrop. Clothed (swimwear-style) throughout, no other person.",
        buttocks="Visible in rear close-up with body paint over them; paint pattern, not anatomy — no anatomical separation measured from 2D video; no 3D depth claimed.",
        thigh="Thigh gap NOT MEASURABLE (rear close-up, subject cropped by the frame — only 4 mask thigh-gap rows in 300 frames, 0 nonzero, so no gap figure is reported).",
        lessons=[
            "Static rear costume pose — a reference for rear standing poses and body-paint/costume presentation, NOT a walk or a poke reference.",
            "No poke/press/contact appears — teaches no dent or press timing; do not use for belly-poke parameters.",
            "Tracking failure note: pose reads only 150/300 and face 0/300 — the extreme close framing crops the body, and the pumpkin head covering defeats face tracking (face is covered, not merely turned away).",
            "Jiggle proxies are large (hip 0.0657, shoulder 0.1242) even though the subject is nearly still — tracker instability on cropped close framing, NOT tissue motion; do not use these proxies.",
        ],
        onscreen="",
        caption="unknown — not invented",
    ),
    120: dict(
        content="One woman seen from behind, wearing a jack-o'-lantern pumpkin head covering and a thong-style bottom with pumpkin-face body paint, standing still in a room with a pink floral backdrop. TikTok watermark '@daphaneytheestallion' is visible on screen (watermark text only — not confirmed as the reel owner). Bare back visible; no other person.",
        buttocks="Visible in rear view with body paint over them; paint pattern, not anatomy — no anatomical separation measured from 2D video; no 3D depth claimed.",
        thigh="Thigh gap NOT MEASURABLE (rear view, no pose detections at all — 0 mask thigh-gap rows in 211 frames, so no gap figure is reported).",
        lessons=[
            "No pose reference at all — pose, face, and hands all read 0/211, so this clip teaches no motion timing; do NOT use it for any pose, walk, or poke parameter.",
            "Tracking-failure note: back view plus pumpkin head covering defeats pose detection entirely in this clip, where the same subject in v119 still read 150/300 pose frames — head/face visibility matters to the pose tracker here.",
            "Segmentation still fires (211/211 rows) but with no pose landmarks there are no anchor rows, so every silhouette width is null — segmentation alone is not a measurement.",
            "Face layer must come from another source (0 face frames — head is covered by the pumpkin).",
        ],
        onscreen=" — TikTok watermark '@daphaneytheestallion' visible (watermark text only, not confirmed owner)",
        caption="TikTok watermark '@daphaneytheestallion' visible (watermark text only, not confirmed owner)",
    ),
    121: dict(
        content="One woman in a striped long-sleeve top and blue bodysuit (horror-doll costume style), dancing facing the camera in a carpeted room: arm gestures, weight shifts and posing, holding a costume prop knife in one hand in later frames. On-screen text: 'Itscalypsobitch'. Clothed throughout, no other person.",
        buttocks="NOT VISIBLE (front view throughout; no rear view in the frame checks).",
        thigh="Thigh gap not reported as a stable figure (front stance with legs apart varies through the dance; only 18/315 mask thigh-gap rows are nonzero, so no gap figure is reported).",
        lessons=[
            "Frontal dance/pose with arm gestures — a strong arm/hand reference (hands 312/315, both hands in most frames) with weight shifts, NOT a walk or a poke reference.",
            "No poke/press/contact appears — teaches no dent or press timing; do not use for belly-poke parameters.",
            "Hips are nearly static vertically (hip_cy range 0.4700–0.4914) — the motion is arms/upper body and weight shift, not hip bounce; jiggle proxies are tiny (0.001–0.002).",
            "Face-layer anomaly flagged: face reads 0/315 even though a frontal face is visible in the frame checks — tracker miss, reason not established from the CSVs; face layer must come from another source.",
        ],
        onscreen=" — On-screen text: 'Itscalypsobitch'",
        caption="On-screen text: 'Itscalypsobitch'",
    ),
    124: dict(
        content="Behind the scenes in a photo studio: a woman with long curly red hair in a black outfit and heels posing on a white backdrop while a second woman (white top, black trousers) does her makeup and adjusts her pose. Studio softbox, backdrop and props are visible. Lead subject only is tracked (single-pose tracker); the second person is present but not tracked separately. Clothed throughout.",
        buttocks="Visible in rear/side poses, clothed; no anatomical separation measured from 2D video; no 3D depth claimed.",
        thigh="Thigh gap not reported as a stable figure (rear/side views dominate; only 82/723 mask thigh-gap rows are nonzero, so no gap figure is reported).",
        lessons=[
            "Studio behind-the-scenes posing — standing pose holds on a backdrop with a makeup-touchup interaction; a two-person interaction reference for posing, with only the lead subject tracked, NOT a walk or a poke reference.",
            "No poke/press/contact appears — teaches no dent or press timing; do not use for belly-poke parameters.",
            "Pose widths are small because the subject is distant in the frame (silhouette widths about 150–190 px) — distance artefact, NOT anatomical widths.",
            "Face layer must come from another source (0 face frames — lead face is away, in profile, or distant in the frame checks).",
        ],
        onscreen="",
        caption="unknown — not invented",
    ),
    128: dict(
        content="One woman in a light t-shirt and light shorts dancing in a dim bedroom with shifting coloured LED lighting, turning between back view (hip dancing) and front view (facing the camera, smiling and gesturing). Low light with some motion blur. Clothed throughout, no other person.",
        buttocks="Visible in rear segments, clothed; no anatomical separation measured from 2D video; no 3D depth claimed.",
        thigh="Thigh gap NOT MEASURABLE (dance framing varies front/rear; 52 mask thigh-gap rows, 0 nonzero, so no gap figure is reported).",
        lessons=[
            "Low-light dance with back-to-front turns — a reference for hip-dance timing plus front-facing expressive segments, NOT a walk or a poke reference.",
            "No poke/press/contact appears — teaches no dent or press timing; do not use for belly-poke parameters.",
            "Pose reads only 256/351 and hands only 33/351 — low light and motion blur drop tracking; face is partial (135/351, front segments only).",
            "Pose widths are very wide (shoulder median 0.6321) — extreme close framing artefact, NOT anatomical widths.",
            "Jiggle proxies are motion-dominated by dance turns and blur; do NOT use as tissue jiggle.",
        ],
        onscreen="",
        caption="unknown — not invented",
    ),
    130: dict(
        content="One woman in a dental-clinic advertisement (Deliadental logo on screen), showing her smile to the camera: pointing at her teeth, smiling broadly, turning her head slightly, changing from a white top with headscarf to a pink top. On-screen text: '72H Magic FOR YOUR SMILE'. Upper-body close-up throughout; no other person.",
        buttocks="NOT VISIBLE (upper-body close-up; lower body out of frame).",
        thigh="Thigh gap NOT MEASURABLE (lower body out of frame — 0 mask thigh-gap rows in 380 frames, so no gap figure is reported).",
        lessons=[
            "Best face layer in this batch (373/380 face frames with 52 blendshapes) — a smile/expression reference (mouthSmile, jawOpen, lip shapes) for face work, NOT a body-motion reference.",
            "No poke/press/contact appears — teaches no dent or press timing; do not use for belly-poke parameters.",
            "Upper-body close-up breaks lower-body values: hip centre median sits beyond the frame (hip_cy 1.2178) and knees read 0/380 — do NOT use any hip/knee/silhouette-below-shoulder figure from this clip.",
            "Hand-to-face gestures read on 190/380 frames — a hand-near-face gesture reference.",
        ],
        onscreen=" — On-screen: 'Deliadental International Clinic' logo and '72H Magic FOR YOUR SMILE'",
        caption="On-screen: 'Deliadental International Clinic' logo and '72H Magic FOR YOUR SMILE'",
    ),
    126: dict(
        content="One woman in a black swimsuit crouching on a sandy beach, seen from behind, with a young child beside her playing in the sand. Very short clip (3.6 s), mostly a held crouch with slight shifts. Clothed (swimwear) throughout.",
        buttocks="Visible in rear crouch, clothed (swimsuit); no anatomical separation measured from 2D video; no 3D depth claimed.",
        thigh="Thigh gap NOT MEASURABLE (rear crouch — 0 mask thigh-gap rows in 107 frames, so no gap figure is reported).",
        lessons=[
            "Deep crouch/squat hold on sand — a reference for crouch poses, NOT a walk or a poke reference.",
            "No poke/press/contact appears — teaches no dent or press timing; do not use for belly-poke parameters.",
            "Actual pixels are 480×854, NOT the 720p in the FDown filename — recorded plainly; do not trust the filename label for resolution.",
            "Face layer must come from another source (0 face frames — back view) and hands read only 2/107 (hands in the sand, occluded).",
            "Very short clip (107 frames) — a pose hold only, no motion arc to learn timing from.",
        ],
        onscreen="",
        caption="unknown — not invented",
    ),
}

def main():
    num = int(sys.argv[1])
    m = META[num]
    c = CONTENT[num]
    folder = os.path.join(VM, f"video{num:03d}")
    st = json.loads(subprocess.run([sys.executable, "/home/hatch/workspace/fdown-batch-47/stats.py", str(num)],
                                   capture_output=True, text=True).stdout)
    frames = st["frames"]
    fps = m["fps"]
    dur = round(frames / fps, 3) if frames else m["dur"]
    # verify sha of copied file matches source sha
    import hashlib
    h = hashlib.sha256()
    with open(os.path.join(folder, f"v{num}.mp4"), "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    assert h.hexdigest() == m["sha"], f"sha mismatch v{num}"
    pm = st["pose_median_all"]
    up = st["pose_median_upright"]
    sil = st["silhouette_px_median"]
    jig = st["jiggle_proxies"]
    filt = (f"upright filter {st['upright_frames']}/{frames} pass "
            f"(shoulders above hips in image); horizontal-adapted medians use all {st['pose_det']} pose-detected frames")
    report = f"""# Video {num} — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim, from Jay): {m['share']}
- Canonical reel: https://www.facebook.com/reel/{m['reel']}
- Owner/caption: **unknown (FDown thumbnail matched; no caption returned — not invented)**{c.get('onscreen', '')}
- Route history: yt-dlp FAILED first ("Cannot parse data" on all CLI forms; see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, highest MP4 quality offered, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and verified.
- Duplicate check: this video was already numbered {num} in the master index as FAILED; it now moves from failed to tracked, not a new number.

## File (verified)
- [v{num}.mp4](sandbox://workspace/video-mocap/video{num:03d}/v{num}.mp4) — {m['bytes']} B, {m['codec']}, {m['w']}×{m['h']}, {fps} fps, {dur} s, {frames} frames (ffprobe/tracker).
- SHA-256: `{m['sha']}`
- No H.264 working copy needed (source is already H.264, unlike the AV1 originals).
- Tracker: [track{num}.py](sandbox://workspace/video-mocap/video{num:03d}/track{num}.py) (adapted from track142.py; MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL).
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg`.

## Content (frame-checked)
{c['content']}

## Tracks (every frame at {fps} fps; counts below are detected frames out of {frames})
- Pose, 33 landmarks: [v{num}_pose.csv](sandbox://workspace/video-mocap/video{num:03d}/v{num}_pose.csv) — **{st['pose_det']}/{frames}**
- Face mesh, 478 landmarks: [v{num}_face_mesh.csv](sandbox://workspace/video-mocap/video{num:03d}/v{num}_face_mesh.csv) — **{st['face_det']}/{frames}**
- Face blendshapes, 52 categories: [v{num}_face_blendshapes.csv](sandbox://workspace/video-mocap/video{num:03d}/v{num}_face_blendshapes.csv) — **{st['blend_det']}/{frames}**
- Eyes/lips derived table: [v{num}_eyes_lips.csv](sandbox://workspace/video-mocap/video{num:03d}/v{num}_eyes_lips.csv) — **{st['eyes_det']}/{frames}**
- Hands, 2×21: [v{num}_hands.csv](sandbox://workspace/video-mocap/video{num:03d}/v{num}_hands.csv) — **{st['hand_frames']}/{frames}** frames with at least one hand
- Silhouette + body parameters: [v{num}_body_params.csv](sandbox://workspace/video-mocap/video{num:03d}/v{num}_body_params.csv) — **{st['body_rows']}/{frames}** rows

## Body parameters (honesty rules)
- Filter: {filt}
- Pose medians (normalised, NOT cm): {json.dumps(pm)}
- Pose medians, upright subset only (normalised, NOT cm): {json.dumps(up)}
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — body diagonal/projection spans): {json.dumps(sil)}. Circumference-style figures are pi × row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {json.dumps(jig)} — {'no pose detections, so no proxies exist; nothing to use as tissue jiggle.' if all(v is None for v in jig.values()) else 'motion-dominated by pose transitions; do NOT use as tissue jiggle.'} Tissue displacement NOT MEASURED.
- Buttocks: {c['buttocks']}
- {c['thigh']} Knee visibility: left knee >=0.5 on {st['knee_vis']['l_knee_ge05']}/{frames} frames, right knee {st['knee_vis']['r_knee_ge05']}/{frames}. Segmentation frames {st['seg_frames']}/{frames}. Mask row widths are silhouette spans at landmark rows, NOT anatomical widths; circumference figures are pi x row width, pixels only, NOT cm, NOT tape.

## Blender / gameplay lessons (only what is visible)
{''.join('- ' + l + chr(10) for l in c['lessons'])}
No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
"""
    with open(os.path.join(folder, "REPORT.md"), "w") as f:
        f.write(report)
    rec = f"""# Video {num} — RECOVERED (was FAILED, now tracked)

Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, highest MP4 quality offered) after Jay authorised FDown browser use for struggling videos. File verified on disk: v{num}.mp4, {m['bytes']} B, {m['codec']}, {m['w']}x{m['h']}, {fps} fps, {frames} frames, SHA-256 {m['sha']}. Full deeper mocap then ran on that file (see REPORT.md).

## Original FAILED record (history kept, not erased)

# Video {num} — FAILED, needs browser download

- Share: {m['share']}
- Canonical reel (from the share redirect): https://www.facebook.com/reel/{m['reel']}
- Error (yt-dlp, share link metadata stage): `{m['fail']}`
- Tried: share link (metadata stage failed before any download). Per the pinned
  route, no further CLI forms were retried blindly; the reel itself fails to parse.
- Owner/caption: unknown — no metadata was returned, none invented.
- Source: {m['srcfile']} (via ~/workspace/failed-unverified-2026-11-03/fb-failed-browser-list-clean.md)
- No mp4, no tracks, no study — nothing claimed. A live-browser download
  (parent agent's job; generic agents cannot operate the live browser) is the
  remaining route. Once a verified file is on disk, run full deeper mocap and
  update the master index from FAILED to tracked.
"""
    with open(os.path.join(folder, "RECOVERED.md"), "w") as f:
        f.write(rec)
    motion = {
        "video": num,
        "share_url": m["share"],
        "canonical_url": f"https://www.facebook.com/reel/{m['reel']}",
        "owner": "unknown (FDown thumbnail matched; no caption returned — not invented)",
        "caption": c.get("caption", "unknown — not invented"),
        "bytes": m["bytes"],
        "sha256": m["sha"],
        "codec": m["codec"],
        "resolution": f"{m['w']}x{m['h']}",
        "fps": fps,
        "duration_s": dur,
        "frames": frames,
        "tracks": {"pose": st["pose_det"], "face_mesh": st["face_det"], "blendshapes": st["blend_det"],
                   "eyes_lips": st["eyes_det"], "hands_frames": st["hand_frames"], "body_params_rows": st["body_rows"]},
        "body_params_pose_norm_median": pm,
        "body_params_pose_norm_median_upright": up,
        "silhouette_row_width_px_median": sil,
        "jiggle_proxies_detrend_sd": jig,
        "buttocks": c["buttocks"],
        "blender_lessons": c["lessons"],
        "recovery": "yt-dlp Cannot parse data, recovered via FDown browser download 2026-11-04, public link box only",
        "notes": c["thigh"] + f" Knee visibility: left knee >=0.5 on {st['knee_vis']['l_knee_ge05']}/{frames} frames, right knee {st['knee_vis']['r_knee_ge05']}/{frames}. Segmentation frames {st['seg_frames']}/{frames}. Mask row widths are silhouette spans at landmark rows, NOT anatomical widths; circumference figures are pi x row width, pixels only, NOT cm, NOT tape.",
    }
    with open(os.path.join(folder, f"video{num}_motion_notes.json"), "w") as f:
        json.dump(motion, f, indent=2)
    os.makedirs(OUT, exist_ok=True)
    summary = {"video": num, "share_link": m["share"], "reel_id": m["reel"],
               "file_bytes": m["bytes"], "sha256": m["sha"], "codec": m["codec"],
               "width": m["w"], "height": m["h"], "fps": fps, "duration_s": dur, "frames": frames,
               "owner": None, "caption": None,
               "content": c["content"],
               "tracks": motion["tracks"],
               "body_params_median": pm, "body_params_median_upright": up,
               "silhouette_px_median": sil, "jiggle_proxies": jig,
               "honesty_notes": c["thigh"] + " " + c["buttocks"],
               "blender_gameplay_lesson": c["lessons"]}
    with open(os.path.join(OUT, f"v{num}.json"), "w") as f:
        json.dump(summary, f, indent=2)
    print(f"v{num}: REPORT/RECOVERED/motion-notes/results written, frames={frames}")

if __name__ == "__main__":
    main()
