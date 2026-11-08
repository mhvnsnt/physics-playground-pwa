# Video 370 — frame-exact shot split

## Source
- Share (verbatim): https://www.facebook.com/share/r/14yohSiZr3u/
- Canonical reel: https://www.facebook.com/reel/2244926882737722/
- File: `v370.mp4` — 2,512,347 B, H.264, 720x1280, 30 fps, 9.967 s, 299 frames (0-indexed frames 0–298, matching the CSV `frame` column).
- Existing whole-video CSVs were NOT overwritten. This split only adds segment labels on top of them.

## Result — 10 shots, 9 cuts (not 4)

The earlier "at least 4 distinct shots" came from check frames at 0/74/149/223/295, which skipped two whole shots (the outdoor street walk and the drink-bottle close-up) and missed the same-location cuts inside the mirror and food sections. The full video is a 10-shot montage. Frame ranges below are inclusive, 0-indexed, and sum to 299 frames.

| Shot | Frames | Length | Label | Content (system-level, technical only) | Pose / Face / Hands (detected frames, from CSV `detected` flags) |
|---|---|---|---|---|---|
| 1 | 0–35 | 36 f, 1.20 s | FEMALE | Mirror selfie, front, phone in hand, bedroom with bed behind | Pose 36, Face 0, Hands 36 frames (44 hand instances) |
| 2 | 36–63 | 28 f, 0.93 s | FEMALE | Mirror selfie, second take, same room and outfit, framing/pose jump | Pose 28, Face 0, Hands 27 frames (43 instances) |
| 3 | 64–81 | 18 f, 0.60 s | FEMALE | Mirror selfie, third take, same room and outfit, framing/pose jump | Pose 18, Face 0, Hands 17 frames (34 instances) |
| 4 | 82–107 | 26 f, 0.87 s | FEMALE | Outdoor street walk, back view, walking away down a residential street | Pose 26, Face 0, Hands 0 |
| 5 | 108–133 | 26 f, 0.87 s | NON-PERSON | Food containers, meal-prep bento boxes on a counter — cutaway, kept and labelled, never deleted | Pose 0, Face 0, Hands 0 |
| 6 | 134–156 | 23 f, 0.77 s | NON-PERSON | Food containers, meal containers, different framing on the same counter — cutaway, kept and labelled | Pose 4 (frames 153–156 only), Face 0, Hands 0 |
| 7 | 157–179 | 23 f, 0.77 s | NON-PERSON | Food containers, fruit containers on the same counter — cutaway, kept and labelled | Pose 5 (frames 157–159, 162, 170), Face 4 (frames 171–174), Hands 0 |
| 8 | 180–229 | 50 f, 1.67 s | FEMALE | Back view, placing sticky notes on a wall | Pose 44, Face 0, Hands 50 frames (97 instances) |
| 9 | 230–259 | 30 f, 1.00 s | FEMALE (hand only, close-up) | Hand holding a drink bottle outdoors; full body not visible, no full-body motion claimed | Pose 1 (frame 258 only), Face 0, Hands 0 |
| 10 | 260–298 | 39 f, 1.30 s | FEMALE (shadow + partial legs) | Shadow walk outdoors; the visible figure is the person's shadow plus lower legs/foot — pose rows track that shadow figure, not a directly imaged full body | Pose 39, Face 0, Hands 0 |

Totals check: pose 36+28+18+26+0+4+5+44+1+39 = 201 (matches REPORT), face 4, hands 36+27+17+0+0+0+0+50+0+0 = 130 (matches REPORT).

## Cuts — verified, one frame each

Cut = the first frame of the new shot. Every cut below was checked as a before/after frame pair (saved in `frames/shot_check/` as `cut<first-frame>_before_f<last-old>_after_f<first-new>.jpg`).

- Cut at 36: frame 35 mirror selfie → frame 36 mirror selfie, new take (framing/pose jump).
- Cut at 64: frame 63 mirror selfie → frame 64 mirror selfie, new take (framing/pose jump).
- Cut at 82: frame 81 mirror selfie → frame 82 outdoor street walk.
- Cut at 108: frame 107 outdoor street walk → frame 108 food containers.
- Cut at 134: frame 133 food containers → frame 134 food containers, new framing.
- Cut at 157: frame 156 food containers (meal) → frame 157 food containers (fruit).
- Cut at 180: frame 179 food containers → frame 180 sticky notes.
- Cut at 230: frame 229 sticky notes → frame 230 drink bottle close-up.
- Cut at 260: frame 259 drink bottle → frame 260 shadow walk.

## Method

1. PySceneDetect 0.7.2, ContentDetector, threshold 27.0, min_scene_len 15, run in an isolated `/tmp/scene-venv` (see environment note below). It returned exactly these 10 scenes: starts 0, 36, 64, 82, 108, 134, 157, 180, 230, 260.
2. Cross-check 1 — frame-difference (mean absolute grey difference, 180x320): true cuts are isolated spikes returning at once to the local baseline, not ramps. Mirror baseline is ~1–4 per frame, spikes 42.8 (35→36) and 50.5 (63→64); outdoor→food 45.6 (107→108); food baseline is a fast pan at ~17–25 per frame, spikes 42.5 (133→134) and 44.4 (156→157); food→sticky 60.5, sticky→drink 71.5, drink→shadow 74.3, mirror→outdoor 56.1. A continuous phone move would ramp over several frames; these do not.
3. Cross-check 2 — visual pairs: all 9 before/after pairs viewed (see `frames/shot_check/`). Location/subject changes confirm cuts at 82, 108, 180, 230, 260. Same-location jumps at 36, 64, 134, 157 show an abrupt framing/subject-arrangement change with no continuous motion overlap (patch NCC 0.25–0.37 for 133→134 and 156→157, vs 0.71 for a known in-shot food pan at 124→125).
4. Rejected candidates, not guessed in: PySceneDetect ContentDetector threshold 20 added splits at 123 and 140 inside the food pan — frame diffs there are 22–24, i.e. baseline pan rate, with no spike and no subject change, so they were rejected. Threshold 15 / AdaptiveDetector merged the food cuts (108–180 as one scene) and missed the 134/157 spikes, so they were rejected. The old ffmpeg `gt(scene,0.35)` result (frames 1–6 only) is unreliable for this handheld montage and was not used.

## Caveat, stated plainly

Same-location cuts (36, 64, 134, 157) are edit cuts by the isolated-spike + abrupt-jump evidence above, but a same-location cut can never be proven with absolute certainty against a hypothetical single-frame whip-pan. They are reported as cuts, not as uncertain ranges, because the evidence (isolated spike, immediate return to baseline, no motion-blur ramp, no overlapping framing) is the standard cut signature and no contrary evidence was found. If a later frame-level review contradicts one of these four, that shot boundary — not the whole split — should be revised.

## Correction to REPORT.md

REPORT.md's face-numbers table listed blendshape maxima at "frames 0–3". Those were detected-frame indices, not video frames. The 4 face-detected video frames are actually 171–174, inside shot 7 (fruit containers), not in the mirror selfie. REPORT.md's sentence "face layer is the mirror-selfie shot only" is therefore wrong and is corrected by the section appended to REPORT.md with this split. No CSV was changed; the face CSV `detected` flags already said 171–174.

## Environment note (for reruns)

- PySceneDetect was NOT installed in the tracker venv at the start of this job. A first `pip install scenedetect` into `~/workspace/video-mocap/venv/` upgraded numpy 1.26.4 → 2.5.4, which breaks MediaPipe. That was undone in the same session: the tracker venv was restored and verified working — numpy 1.26.4, MediaPipe 1.2.0, OpenCV-contrib 4.11.0, `cv2.VideoCapture` opens `v370.mp4` at 30 fps / 299 frames. (The redundant `opencv-python-headless` package was dropped in the restore; the contrib package alone now provides cv2, verified by the open/read test.)
- Scene detection itself ran in a separate isolated venv at `/tmp/scene-venv` (PySceneDetect 0.7.2, OpenCV 5.0.0), so the tracker venv is untouched by the detection run. `/tmp/scene-venv` is ephemeral and can be rebuilt with `pip install scenedetect`.
- Nothing pushed, nothing shared, nothing landed by this job. The motion-notes JSON was updated only to add a `shot_split` object and preserve the previous `segments` text under `segments_note_previous`; all other JSON fields are unchanged.
