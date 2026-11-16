# Video 903 — INDEX UPDATE

- **Share link (verbatim):** https://www.facebook.com/share/r/1G8ezxG8UA/
- **Share code:** 1G8ezxG8UA
- **Reel ID:** 1125054066710794
- **Canonical reel URL:** https://www.facebook.com/reel/1125054066710794
- **Uploader:** Jody Tøø Good (100001027837467), uploaded 2026-10-14
- **Description:** "Dr.Umar better gone 😅"
- **Duplicate check:** CLEAN — share code 1G8ezxG8UA 0 hits, reel ID 1125054066710794 0 hits (MASTER-INDEX + all INDEX-UPDATE/FAILED files). Numbering verified: folders ran to video902.
- **Download:** yt-dlp FIRST form (share link) succeeded, 2026-11-07 ~18:19 CST.
- **File:** v903.mp4 — 10,382,347 B, SHA256 `c610fbd5d96893f3ff3cf5f7740f404efc95f73e80ed9266556b21817fdc92fc`, AV1 1080×1920 portrait, 30 fps, 1335 frames, 44.535 s.

## Content (watched, 7 source frames)

A reaction montage, 44.5 s, alternating two kinds of shot — never two people in frame at once:

1. **Night baseball batting (woman):** a woman at home plate under field lights, swinging a bat. Two outfits across the cuts — grey full-length leggings + grey top, barefoot (opening, text "Dude forgot he's the cameraman 😅"), and black sports bra + grey shorts + black socks (text "Send this to your teammate who skips practice"). Same woman in two outfits, or two women — unconfirmed from stills.
2. **Talking-head reactions (two men):** a man with long locs + gold chains indoors (the "Dr.Umar" of the caption), talking to camera, hand to forehead; and a bearded man in a white T-shirt in a car, talking to camera. Both face-to-camera, mouth moving, reacting.

View runs (from clean): side 0–233, front 235–441, side 443–465, front 467–766, side 768–806, front 808–1334. Roughly ~295 batting frames, ~1040 talking-head frames.

## Mocap v3 — GATE PASS / VIEWER FAIL (old20 meter only) / WATCH MIXED

- **Gate PASS, no fail reasons:** ok-rate 0.724 (≥0.60); worst body median 3.8 (l_eye_out); teleports 0 remaining (raw 6,253, cleaner did its job); flicker worst 0.023 (nose); pose 1305/1335; face 867/1335; hands 94/1335; first second pose 30/30, face 0/30 (opening is the woman from behind — face turned away).
- **Viewer FAIL — old20-bone-list meter artifacts only:** chest-line CSV 746 frames (f235–1334) + face-zigzag CSV 824 frames (f235–1334) + pose-face bone CVs 0.518–0.588. The v3 overlay NEVER draws the (11,12) shoulder line or pose face-chain bones, and pixel green is 0 frames for both. Face-segment CVs are inflated by face-scale jumps across montage cuts (wide batting shots vs talking-head close-ups), not within-shot instability. The only body bone measured, l_shoulder–r_shoulder, is stable (cv 0.045). 1335/1335 decoded.
- **Watched in motion (7×15 sheets: f0, f180, f240, f600, f900, f1200, f1320):** the three 498 faults are ABSENT in the visible overlay in every window — no chest line, no face zigzag, no jumps/flicker. BUT the skeleton is thin where it matters: the batting windows draw only a few red dots (shoulders/feet) — no bones, no hips/knees/ankles. Talking-head windows: face mesh strong, stable, sits on each face, correctly drops when the person leaves frame (f900 sheet).
- **Why the body is missing:** the cleaner dropped hips/knees/ankles entirely (18,146 out-of-frame rejections — mostly the talking-head close-ups, where the body is out of frame — plus min-run drops; l_elbow n=9, r_wrist n=9). The ok-rate is carried by face landmarks + shoulders + fingers + heels/feet.

## Face piece (867 detected frames)

- Eyes: medians L 0.141 / R 0.148; **19 blink events** (both eyes >0.5 together), spread f263–f1287 — a real blink rate for a 44 s talking montage.
- Mouth: pucker median 0.213, max 0.892, **26 big jumps (>0.3)** spread f271–f1155 — the pucker channel snaps during talking; needs smoothing before retarget use (same family as 496's pucker flicker).
- Jaw: median 0.003, max 0.512 — jaw opens when talking. Smile max 0.88 — smiles/laughs happen.
- Face recovery: 0 merges (33 short runs dropped) — face rate was already the tracker's own.

## Verdict: MIXED — gate PASS, body thin, face strong

- **NOT a body-retarget source as-is.** The batting swing — the motion that matters — has no usable body skeleton (no hips/knees/ankles, arms nearly absent). Needs better body tracking (RTMW candidate, not tried), not a bar change.
- **Face IS retargetable** (talking-head segments, 867 frames, real blinks + jaw + smiles) after pucker smoothing.
- **Owed:** segment split — one segment [0,1334] covers a 6-cut montage (batting ↔ two different talking heads); each cut must be its own labelled segment for retargeting. Per-person/per-segment treatment (three people, never in frame together).

## SPLIT — just the batting clips (RTMW re-track, 2026-11-08 ~02:45 UTC)

Jay's pick (tapped ~19:22 CST 2026-11-07): mocap JUST the batting clips, skip the men's bits entirely. Full report: `~/workspace/video-mocap/ROLLOUT-903-SPLIT-2026-11-07.md`. Cut list: `splits/CUTS.md`.

- **Scenes (PySceneDetect 0.7.2, ContentDetector 27.0, min_scene_len 15f, verified by stills):** 12 scenes. Batting: B1 f0–108 grey (109f), B2 f109–233 black (125f), B3 f440–465 grey (26f), B4 f584–601 black (18f), B5 f767–806 grey (40f) = 318f total. Talking heads 1017f skipped entirely (no tracking, no face work). Grey vs black may be the same woman twice or two women — UNCONFIRMED; each cut its own segment, nothing merged.
- **RTMW re-track (rtmlib Wholebody balanced: YOLOX-m + RTMW-DW-X-L):** pose detected **318/318 frames**, hands 318/318. The whole-file MediaPipe track had no hips/knees/ankles on the batting frames; RTMW has full legs/hips/feet in every segment. B4's one multi-detection frame (global f585) verified as the right pick (continuous hip/nose with neighbours).
- **Per-segment verdicts (bar NOT lowered):** B1 **PASS/PASS** (ok 0.834, worst 1.2, bone cv max 0.162) — CLEAN. B2 FAIL/FAIL flicker-only l_hip 0.056 (7 flips). B3 FAIL/FAIL flicker-only l_hip 0.080 (2 flips). B4 FAIL gate / PASS viewer, flicker-only l_shoulder 0.059 (1 flip). B5 FAIL gate / PASS viewer, flicker-only r_shoulder 0.051 (2 flips). Every FAIL is 1–7 single-frame ok-toggles on a hip/shoulder at the swing's rotation extreme. Teleports 0, chest line 0, face zigzag 0, bone CVs ≤0.360, jump medians ≤7.7 in all five. Face 0 frames in all five (she faces away — correct; the whole-file face piece was the men's).
- **Watched in motion (consecutive-frame sheets, all five overlays):** legs/hips/feet glued to her in every frame; no 498 faults anywhere. Honest limit in ALL five: the arms are NOT drawn during the first part of each swing (bat held across the body, arms foreshortened toward camera) and pop in during the follow-through — that pop-in IS the flicker the gate catches. B5 is the fullest.
- **Floor contact (measured, `splits/floor_contact.py`):** feet stay on the dirt in all five — lowest foot never rises more than 15.7 px above baseline on a 1920 px frame (<1%). The back heel lifting is the real swing (batter's back heel comes up on rotation), not a float. Stride foot steps and re-plants. Edge caveat: back heel goes slightly off the left frame edge at the swing extreme in B1 (x −7.9 px) and B2 (x −24.7 px).
- **Verdict: MIXED — the swing IS now a body-retarget source for legs/hips/feet** (the part that was missing). Arms need completion (gap-fill/donor) for the early-swing frames in all five before a bake. B1 first.
- **Process notes:** track process died silently ~02:19 UTC at B5 20/40 under VM load (same window as the 2113 pipeline death); B5 re-ran alone and finished 40/40. B2's overlay failed twice on a flaky mp4v writer under load (no-moov file); driver retries 3× now and it passed. No Blender used.
- **Files:** cut clips `splits/v903_B1–B5.mp4` (SHA d7685b20… / 595ecf3d… / 9f246cee… / 3334d455… / 73f97c59…), overlays `splits/v903_B*_overlay_v2.mp4`, gate JSONs `splits/v903_B*_gate_v2.json`, viewer `splits/viewer_B*/`, floor `splits/floor_contact.json`.
- **Viewer bug fixed during this run:** `viewer.py` `_hough_longest` crashed (TypeError) when exactly one Hough line was found — `lines[:, 0]` yields bare ints on a (1,4) return. Fixed with `lines.reshape(-1, 4)`; second run completed.

## Files

- v903.mp4 (10,382,347 B, SHA `c610fbd5…`)
- v903_overlay_v2.mp4 — 44,882,704 B, SHA256 `0ea621ba717b6f8c4927f0b3bb4fcdcdb077e4b2b1b6dd8f99c834db3843f0c7`, mpeg4 1080×1920, 30 fps, 1335f, 44.5 s
- v903_gate_v2.json (gate PASS + viewer merged)
- v903_pipeline_v2.json, v903_clean_v2.json, v903_face_recovery.json
- CSVs: v903_pose.csv, v903_face_mesh.csv, v903_face_blendshapes.csv, v903_eyes_lips.csv, v903_hands.csv, v903_body_params.csv, v903_body_regions.csv (+ .pre-v2 backups)
- viewer/ (viewer_gate.json, viewer_report.json, sheets/ — 89 sheets, viewer.log, viewer2.log)
- watch/ (src_f001–f044.png source frames)
- MASTER-INDEX.json NOT edited.
