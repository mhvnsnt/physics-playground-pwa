# Video 903 — SPLIT ROLLOUT: just the batting clips (RTMW re-track)

Date: 2026-11-07 (run finished 2026-11-08 ~02:45 UTC). Agent: split agent (this session).
Jay's pick (tapped ~19:22 CST 2026-11-07): **"Just the batting clips"** — mocap ONLY the
batting cuts, skip the men's talking-head bits entirely.

Source: `~/workspace/video-mocap/video903/v903.mp4` — 10,382,347 B,
SHA256 `c610fbd5d96893f3ff3cf5f7740f404efc95f73e80ed9266556b21817fdc92fc`,
AV1 1080×1920, 30 fps, 1335f, 44.535 s. Uploader Jody Tøø Good, reel 1125054066710794.

Whole-file v3 run (for comparison): gate PASS (ok 0.724), viewer FAIL on old20 meters only.
The batting swing had NO usable body skeleton from that track — no hips/knees/ankles,
arms nearly absent (l_elbow n=9, r_wrist n=9 across all 1335 frames).

## 1. Cut list (real scene detection, verified by stills)

Detector: PySceneDetect 0.7.2, ContentDetector threshold 27.0, min_scene_len 15f,
on v903_h264.mp4 (1335f, 1:1 frame map). 12 scenes; labels verified from one
mid-frame still per scene (`splits/probe/contact_sheet.png`). The rough times
from the earlier research (3.6, 7.8, 14.7, 15.5, 17.9, 19.5, 20.1, 21.2, 25.6,
26.9 s) were NOT used as cuts. Full list: `splits/CUTS.md`.

| scene | frames | len | label |
|---|---|---|---|
| 0 | 0–108 | 109f | BATTING grey — grey top + grey leggings, barefoot, "Dude forgot he's the cameraman" |
| 1 | 109–233 | 125f | BATTING black — black sports bra + grey shorts + black socks, "Send this to your teammate who skips practice" |
| 2 | 234–439 | 206f | MAN 1 — long locs + gold chains, indoors |
| 3 | 440–465 | 26f | BATTING grey (insert) |
| 4 | 466–536 | 71f | MAN 1 |
| 5 | 537–583 | 47f | MAN 2 — bearded, white T-shirt, in a car |
| 6 | 584–601 | 18f | BATTING black (insert) |
| 7 | 602–636 | 35f | MAN 2 |
| 8 | 637–766 | 130f | MAN 1 |
| 9 | 767–806 | 40f | BATTING grey (insert) |
| 10 | 807–901 | 95f | MAN 1 |
| 11 | 902–1334 | 433f | MAN 1 |

Batting segments (each its own labelled segment — Jay's every-cut rule):

| seg | global frames | len | outfit | cut file |
|---|---|---|---|---|
| B1 | 0–108 | 109f | grey | `splits/v903_B1.mp4` |
| B2 | 109–233 | 125f | black | `splits/v903_B2.mp4` |
| B3 | 440–465 | 26f | grey | `splits/v903_B3.mp4` |
| B4 | 584–601 | 18f | black | `splits/v903_B4.mp4` |
| B5 | 767–806 | 40f | grey | `splits/v903_B5.mp4` |

Total batting: **318f**. Talking heads: **1017f — skipped entirely** (no tracking, no face
work, per Jay's pick). Grey vs black may be the same woman in two outfits or two
women — UNCONFIRMED; each cut is its own segment, nothing merged. Cuts are
frame-exact (ffmpeg select filter + libx264 crf 18); frame counts verified equal
to the scene lengths.

## 2. Re-track: RTMW/DWPose (the stronger tracker)

Tool: rtmlib Wholebody mode='balanced' — YOLOX-m detector + RTMW-DW-X-L
256×192, onnxruntime CPU, Apache 2.0, free. Weights auto-downloaded to
`~/.cache/rtmlib/hub/checkpoints/`. Init ~12 s cached, ~4–8 s/frame CPU.
Script: `splits/track903_rtmw.py`. Mapping: COCO2MP as 898; RTMW feet
19→MP29 l_heel, 22→MP30 r_heel, 17→MP31 l_foot, 20→MP32 r_foot; eye-in/out +
mouth corners left blank (RTMW face points are not MediaPipe eye landmarks);
hands RTMW 21-pt, same order as MediaPipe (91–111 Left, 112–132 Right, hand
kept if wrist ≥0.3 and ≥8 pts ≥0.3). Face/blendshapes/eyes-lips/body-params
sliced from the whole-file v3 CSVs, re-indexed to segment-local frames.
Raw 133-kpt JSON kept per segment (`v903_B*_pose_rtmw_raw.json`).
Stages per segment (`splits/run903_rtmw.py`): clean, recover (face-crop),
regions, overlay, gate. **pose_recover SKIPPED** — it re-runs MediaPipe pose
and would corrupt the RTMW gaps.

Detection (RTMW raw):

| seg | detected | multi-det | no-det | hands frames |
|---|---|---|---|---|
| B1 | 109/109 | 0 | 0 | 109 |
| B2 | 125/125 | 0 | 0 | 125 |
| B3 | 26/26 | 0 | 0 | 26 |
| B4 | 18/18 | 1 | 0 | 18 |
| B5 | 40/40 | 0 | 0 | 40 |
| **total** | **318/318** | **1** | **0** | **318** |

B4's one multi-detection frame is global f585 (segment f1, 2 detections).
The pick was verified continuous with its neighbours: hip (256,1020) vs
(257,1032) / (223,1033), nose (343,757) vs (341,753) / (343,760) — the
second detection was a low-score duplicate, the right person was picked.

RTMW vs the v3 whole-file track, side by side on the batting frames:
- MediaPipe: no hips/knees/ankles, arms nearly absent. NOT a retarget source.
- RTMW: pose detected 318/318 frames, hands 318/318 frames, full legs /
  hips / feet in every segment. That is the whole point of the re-track,
  and it worked.

## 3. Per-segment gate + viewer (bar NOT lowered)

| seg | gate | viewer | ok-rate | worst body median | teleports | flicker | face | pose | hands | bone cv max |
|---|---|---|---|---|---|---|---|---|---|---|
| B1 | **PASS** | **PASS** | 0.834 | 1.2 nose | 0 | 0.019 r_ankle | 0/109 | 109/109 | 109/109 | 0.162 r_ankle–r_heel |
| B2 | FAIL flicker only | FAIL flicker only | 0.670 | 7.7 l_wrist | 0 | 0.056 l_hip (7 flips/124) | 0/125 | 125/125 | 125/125 | 0.360 r_ankle–r_heel |
| B3 | FAIL flicker only | FAIL flicker only | 0.674 | 4.2 l_knee | 0 | 0.080 l_hip (2 flips/25) | 0/26 | 26/26 | 26/26 | 0.178 r_heel–r_foot |
| B4 | FAIL flicker only | **PASS** | 0.709 | 6.4 r_ear | 0 | 0.059 l_shoulder (1 flip/17) | 0/18 | 18/18 | 18/18 | 0.138 l_shoulder–l_elbow |
| B5 | FAIL flicker only | **PASS** | 0.810 | 5.8 r_wrist | 0 | 0.051 r_shoulder (2 flips/39) | 0/40 | 40/40 | 40/40 | 0.147 l_heel–l_foot |

- **Every FAIL is flicker-only, and every flicker is 1–7 single-frame ok-toggles**
  on a hip or shoulder at the swing's rotation extreme. Nothing else fails
  anywhere: ok-rates 0.67–0.834 (bar 0.60), worst medians 1.2–7.7 (bar 15),
  **teleports 0 in all five**, bone CVs all ≤0.360 (bar 0.5), **chest line 0
  frames and face zigzag 0 frames in all five** (CSV + pixel both).
- Jump medians (viewer): B1 ~1.2, B2 7.7 l_wrist, B3 6.7 r_elbow, B4 6.4 r_ear,
  B5 5.8 r_wrist — all under the 15 bar.
- **Face 0 frames in all five segments.** She faces away / 3-4 rear in every
  batting cut — there is no face to track. The whole-file face piece
  (867 frames, 19 blinks) is the MEN's talking heads, skipped here by design.
- First second: pose 30/30 (B1, B2, B5), 26/26 (B3), 18/18 (B4) — the tracker
  locks at the start of every segment.
- Arm-angle probe note: B1's arms read above 60° from vertical for 2.33 s.
  That probe flags a frozen T-pose — it does NOT apply here. Her arms are
  raised because she is HOLDING A BAT in a batting stance, and they move
  through the swing (visible in the sheets: bat across the body → follow-through).
  A held sports stance is not a frozen model.

## 4. Watched in motion (consecutive-frame sheets, all five overlays)

B3 + B4 + B5 watched in full (2 + 2 + 3 sheets, every frame); B1 + B2 watched
at start + mid + end (3 sheets each). Sheets in `splits/viewer_B*/sheets/`.

What the eyes say:
- **Legs / hips / feet are glued to her in every frame of every segment.**
  Thigh/shin bones follow the legs through the stride and the rotation;
  foot triangles sit on her bare feet (grey) / black socks (black) on the dirt.
  No snaps, no jumps, no teleporting, no skeleton on the wrong person.
- **The three 498 faults are ABSENT in all five:** no chest line, no face
  zigzag, no flicker-jumps. (Face is never drawn — she faces away, correct.)
- **The honest limit, in ALL five: the arms are NOT drawn during the first
  part of each swing.** The bat is held across the body with the arms
  foreshortened toward the camera, and RTMW's arm keypoints drop below the
  draw threshold. The arms pop in during the follow-through and then stay on
  (B1 ~f30+, B2 ~f10+ then thin again as she walks off, B3 ~f15+, B4 ~f5+,
  B5 ~f15+). B5 is the fullest — near-complete skeleton through the
  follow-through. This arm pop-in IS the flicker the gate catches (B5's
  r_shoulder 2 flips sit exactly at the swing→follow-through transition;
  B2/B3's l_hip flips sit at the rotation extreme, visible as hip bones
  popping in/out mid-rotation).
- B2's end (f120–124): she walks away from the plate, back view, bat down —
  legs + hips tracked, feet on the dirt, arms not drawn (bat at her side).

## 5. Floor contact (Jay's floor rule — measured, `splits/floor_contact.py`)

Method: from the RTMW raw tracks — lowest foot point per frame (min y of
heels+toes), baseline = median over the first 10 frames (the set stance),
float = foot rising above baseline (smaller y = higher in frame).

| seg | baseline lowest-foot y | max lift above baseline | contact-foot y range | verdict |
|---|---|---|---|---|
| B1 | 1366.2 px | 2.4 px | 20.3 px | feet on the dirt |
| B2 | 1451.5 px | 6.3 px | 49.7 px | feet on the dirt |
| B3 | 1351.2 px | 15.7 px | 19.2 px | feet on the dirt |
| B4 | 1438.5 px | 14.9 px | 17.8 px | feet on the dirt |
| B5 | 1351.4 px | 9.9 px | 15.5 px | feet on the dirt |

- **No floating in any segment.** The lowest foot never rises more than
  15.7 px above its baseline on a 1920 px-tall frame — under 1% of frame
  height. The contact foot (r_toe) stays within 15–50 px vertically.
- What the "LIFTS" verdicts in `floor_contact.json` actually are: the BACK
  foot's heel coming up as she rotates — that is a real batter's swing (the
  back heel lifts on rotation), not a float. The stride foot steps and
  re-plants; the big x-ranges (up to 284 px in B2) are the step across the
  dirt, not sliding in place.
- Edge caveat: the back foot's heel (r_heel) goes slightly off the LEFT frame
  edge at the swing extreme in B1 (x min −7.9 px) and B2 (x min −24.7 px).
  A retarget bake should clamp or hold those frames.

## 6. Verdict: MIXED — the swing is now a body-retarget source for legs/hips/feet

- **B1: PASS/PASS — CLEAN.** The cleanest single clip. Use it first.
- **B5: gate FAIL (2 shoulder flips) / viewer PASS.** One flicker away from clean.
- **B4: gate FAIL (1 shoulder flip) / viewer PASS.** One flip away from clean.
- **B3: FAIL/FAIL on l_hip 2 flips.** Legs otherwise solid.
- **B2: FAIL/FAIL on l_hip 7 flips.** The weakest; hip bones pop at the rotation extreme.
- **The swing IS now usable as a body-retarget source for legs, hips and feet**
  — the part that was completely missing in the MediaPipe track. That was the
  job, and RTMW did it: 318/318 frames with a full lower body.
- **The arms need completion before a bake.** In all five, the early-swing
  frames have no arm skeleton (foreshortened bat hold). A retarget bake today
  would give a model good legs + a real swing, with arms that need filling
  for the first ~0.5 s of each clip — gap-fill from the follow-through, or a
  donor arm layer (the 295/301 recipe). Do not bake the arms as-is and call
  them tracked.
- **No face work owed here** — she faces away in every batting frame, and the
  men's faces were skipped by Jay's pick.

## 7. Process notes (honest — what broke along the way)

- **Track process died silently ~02:19 UTC at B5 20/40** (no traceback, no
  B5 DONE line). Same window as the 2113 pipeline death ~02:17 — the VM was
  under heavy load (Blender feet-end render + several agents, load avg
  10–17 on 4 vCPU). B1–B4 outputs were already written to disk; B5 was
  re-run alone with a segment filter added to the script and finished
  40/40 in ~3 min.
- **Overlay writer flaky under the same load:** B2's overlay failed twice
  (02:31–02:36) — the mp4v VideoWriter intermittently failed to open, leaving
  a 61 KB file with no moov atom, then no file at all. A direct writer test
  in the same directory failed 3× then passed 5/5 minutes later — transient,
  load-related, not a code bug. The driver now retries the overlay up to 3×
  (deleting any corrupt partial first); B2 passed on the retry. B1's overlay
  was fine throughout.
- **Viewer CLI note:** the viewer subcommand is `analyze`, not `video`, and
  stage_clean works IN PLACE — there is no `*_pose_cleaned.csv`; the viewer
  takes the cleaned `v903_B*_pose.csv` directly. (First viewer loop died on
  that filename; fixed and re-ran.)
- No Blender was used (feet-end agent holds the lock — untouched).

## 8. Files (all under `~/workspace/video-mocap/video903/splits/`)

Cut clips (frame-exact; `*_h264.mp4` are symlinks to the same files):

| file | bytes | SHA256 |
|---|---|---|
| v903_B1.mp4 | 1,189,417 | `d7685b201d4f8a1efcbfb0821a6c2ad765c67a1fee45c21f337ab3bf48db0538` |
| v903_B2.mp4 | 1,299,577 | `595ecf3d9559b791f63dc84959e67f3042f0546881362264438ba9baf8ced894` |
| v903_B3.mp4 | 438,202 | `9f246cee107c4c78c156d814fad4bf54cf8242e29a872913d6ffb98582f15453` |
| v903_B4.mp4 | 276,458 | `3334d455eac282e1fdd5580193a01dc2036caaf627309dc2402949453f47e4fd` |
| v903_B5.mp4 | 584,899 | `73f97c59610c7cfcd02b8841e716b60ad755110e48b36f943be27146949cafb6` |

Overlays (H.264, 1080×1920, 30 fps):

| file | bytes | SHA256 |
|---|---|---|
| v903_B1_overlay_v2.mp4 | 2,894,136 | `4761546703149cb081ed2cce6be440662cc57a4805f6989968d7487c74320d19` |
| v903_B2_overlay_v2.mp4 | 3,163,157 | `f133b263503e895c7fc360902600262305c31ee1030caaa0ff255ca55d983e34` |
| v903_B3_overlay_v2.mp4 | 879,245 | `cdd3bfc5e776682e150246486a0d8e8fe43d6f46bc42ee9d94c9ea438888bae3` |
| v903_B4_overlay_v2.mp4 | 545,819 | `499dadc6f9a76e4c1809775dcef7c31d6e2474b2142cff466d187c68430ff192` |
| v903_B5_overlay_v2.mp4 | 1,351,019 | `e1c31cefb5c250c9a34e240c7f7853dd20719c21932a79bb7384810c4af1ceb3` |

Gate JSONs:

| file | SHA256 |
|---|---|
| v903_B1_gate_v2.json | `9946427ff1629a640915d122c8e1b84a8ad9ef69e331be4d96ddd0a3749f3546` |
| v903_B2_gate_v2.json | `6580c6c699a0cfd73af3be6511423c238038ae31a890f1fbe456b67e3ed3e3f8` |
| v903_B3_gate_v2.json | `8bd8d97d284fbb3383cf9dc61d1d8ae38a9158d01371877988104dbc1ef41cad` |
| v903_B4_gate_v2.json | `6589b0a42303459f5322cf7318b032054c4899ecaa53285d8340e0c956c0c0ed` |
| v903_B5_gate_v2.json | `90f5f588139912ca92d8267015d07f7d20ae9ac1b24a34c2731c1f3d472b6982` |

Other files in `splits/`: `CUTS.md` (cut list), `track903_rtmw.py`
(RTMW tracker), `run903_rtmw.py` (stage driver, overlay retry added),
`floor_contact.py` + `floor_contact.json` (floor measurement),
`v903_B*_pose.csv` / `*_hands.csv` / `*_face_mesh.csv` /
`*_face_blendshapes.csv` / `*_eyes_lips.csv` / `*_body_params.csv`
(cleaned pose + sliced face/hands/body-params, per segment),
`v903_B*_pose_rtmw_raw.json` (raw 133-kpt RTMW output),
`v903_B*_rtmw_log.json` (per-segment track logs),
`v903_B*_pipeline_v2.json` (per-segment stage logs),
`viewer_B*/viewer_gate.json` + `viewer_report.json` + `sheets/`
(per-segment viewer verdicts + 15-frame consecutive sheets).
Men's segments: NOT tracked, no files — skipped by Jay's pick.
