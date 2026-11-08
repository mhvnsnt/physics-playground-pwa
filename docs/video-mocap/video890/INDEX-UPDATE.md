# Video 890 — INDEX UPDATE

- **Share/reel URL (verbatim):** https://www.facebook.com/reel/3410047679185749?mibextid=9drbnH&s=yWDuG2&fs=e
- **Canonical reel URL:** https://www.facebook.com/reel/3410047679185749
- **Reel ID:** 3410047679185749
- **Uploader:** The Cherry Needles (61591584950645)
- **Title:** 114K views · 1.5K reactions | Is goth mommy your type? 💀 | The Cherry Needles
- **Description:** Is goth mommy your type? 💀
- **Assigned:** 2026-11-07 ~10:50, video 890 (next number after 889; folders ran to video889, video890 did not exist)
- **Duplicate check:** reel ID 3410047679185749 — 0 hits in MASTER-INDEX.json, 0 hits in any INDEX-UPDATE.md, 0 hits in any FAILED.md. Not a duplicate.

## Download

- **Route:** yt-dlp (venv python `~/workspace/video-mocap/venv/bin/python -m yt_dlp --no-check-certificates`), canonical reel URL, FIRST try — succeeded.
- **File:** v890.mp4, 1,540,160 B
- **SHA256:** f8ed898f2777a360cbf0fb4b080b3dd0fe2e8888ab1b444486c6618d25fb124a
- **Video:** AV1, 1080×1920, 30 fps, 211 frames, 7.034 s
- **Info:** v890.info.json (uploader, title, description saved)

## Mocap (v3 pipeline)

- Pipeline: ~/workspace/video-mocap/mocap_pipeline.py (v3), full run (track → pose_recover → clean → recover → regions → overlay → gate), venv python + LD_LIBRARY_PATH=~/workspace/video-mocap/lib.
- Model files copied from video498 (face_landmarker.task, hand_landmarker.task, selfie_segmenter.tflite).
- **Gate: FAIL — ok-rate only.** v890_gate_v2.json: verdict FAIL, fail_reasons ["pose ok-rate 0.408 < 0.60"] (the ONLY fail reason). Pose ok-rate (in-frame) 0.408, overall 0.302. Worst body median 12.1 px/frame (l_foot, n=25) — passes ≤15. Teleports remaining 0 (raw 693). Flicker worst 0.043 (l_index) — passes ≤0.05. Face 42/211, pose 195/211, hands 47/211. One segment [0,210], verdict FAIL (ok-rate 0.408, worst 12.1, teleports 0). Arm angle L median 54.0° / R 69.0°, both above 60° longest 0.37 s — not a T-pose. Folded/occluded/unusable frames 163. Regions: breast 0, cleavage 0, hip 118, buttock 0, mons 74.
- **Viewer: PASS.** 60 Hz viewer, 211/211 frames decoded continuously, frames match ffprobe. Verdict PASS, no fail reasons. Worst median 12.11 (l_foot) — equals the gate's 12.1 exactly. Teleports 0. Flicker total 122 toggles, worst 9 (l_index, limit 10). Chest line 0 frames (CSV 0), face zigzag 0 frames (CSV 0). Bone cv low (l_hip-r_hip 0.046, l_hip-l_knee 0.045, l_knee-l_ankle 0.126). Viewer merged into v890_gate_v2.json under "viewer".
- **Watched in motion (5×15 consecutive-frame sheets + 2 full-res single frames):** f0–14 one thigh bone, correctly placed, stable. f60–74 essentially NO skeleton (ok 36/495 = 0.073) — honest, nothing invented, but the body is absent in the leg/hip close-up. f120–134 hip bone only, stable. f180–210 face mesh + hip box + thigh bones, all stable. No chest line, no face zigzag, no flicker, no jumps anywhere watched. The three 498 faults are ABSENT.
- **Overlay:** v890_overlay_v2.mp4, 13,881,171 B, SHA e37601034f55a5e07914513949b55385fd339a569dee5733393dace2a403aeef, MPEG-4, 1080×1920, 30 fps, 211 frames.
- **Content:** one woman (The Cherry Needles, goth look — long blonde hair, dark lipstick, black crop top, black lace-up jeans, Converse) outdoors on a wooden deck; camera starts on her legs/hips ("Bros type:" on screen), tilts up to full body; she poses with arms out. One take, no cuts.
- **Honest limits:** the body is too thin — the leg/hip close-up portion (f0–~170) has almost no skeleton drawn (ok-rate 0.073–0.123 there), and even the full-body portion (f180–210) is only ~0.46 ok with arms never drawn and shins/feet partial. This needs better body tracking, not a bar change. Face is strong where visible (42/211, stable mesh, no zigzag). The bar is NOT lowered.
