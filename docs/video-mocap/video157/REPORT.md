# Video 157 — REPORT

## Download (pinned route, first try, no login/cookie/browser)
- Share: https://www.facebook.com/share/r/1RMLbLfyfg/
- Canonical reel: https://www.facebook.com/reel/1417427847193020/
- Owner: Barli Banks (yt-dlp uploader). Caption (yt-dlp description, verbatim):
  "Me And This Mask Had A Good Run 😭😂\n\n#BarliBanks #SkincareRoutine #BeautyContent #SelfCare #SkincareReels"
  No other caption invented.
- File: `v157.mp4` — 3,087,775 B, AV1, 1080×1920, 30 fps, 15.045 s, 451 frames,
  SHA-256 `66f4882b383600696d94f5210f2d7956d2193bf20463f3fc55b6723d10a0153e`
- Working copy: `v157-h264.mp4` (H.264, 1080×1920, 6,166,580 B), used for tracking
  (OpenCV reads 0 frames from AV1 on this VM).
- Duplicate check: share code `1RMLbLfyfg` was not in
  ~/workspace/mocap-library/MASTER-INDEX.json at start (152 videos indexed).
  No collision with an existing folder. No FDown browser route needed.

## Content (frame checks 0 / 112 / 225 / 337 / 450)
Head-and-shoulders close-up, single woman talking to camera indoors. She wears
a pink perforated skincare/chin mask covering the lower face and jaw, with her
lips through its mouth opening, a black headband, braided hair, a black top,
and a gold necklace with a multicolour Africa-shaped pendant. She holds a pink
cloth/towel at the right edge of frame throughout. On-screen text in the video
itself: "The face mask is here to stay". Camera slowly pushes in, ending on an
extreme close-up of her mouth/lips (frame 450). She talks / moves her mouth
throughout; there is no body movement, no walk, no dance, no stretch, and no
poke, press, or dent — do not use for belly-poke or body-physics parameters.
This is a FACE clip, not a body clip.

## Tracks (every frame at 30 fps, 451 rows each)
- Pose, 33 landmarks: 451/451 flagged detected — BUT see honesty warning below:
  only the head/shoulders are in frame. Shoulders visible ≥0.5 on 451/451;
  hips 0/451, knees 0/451, ankles 0/451 (visibility medians ~0.01, coordinates
  extrapolated outside the frame, hip y median 1.45, knee y median 2.12).
  The pose rows exist, but every landmark below the shoulders is NOT a real
  measurement and must not be quoted.
- Face mesh, 478 landmarks: 445/451
- Face blendshapes, 52 categories: 445/451 — verified: NO tongue column in this
  tracker's blendshape output, so tongue motion is not in any CSV
- Eyes/lips derived table: 445/451 (same frames as face)
- Hands, 2×21: 0/451 — tracker found no hands, even though a hand/cloth is
  visible at the right edge in every frame check; this is a tracker miss
  (partial hand at the frame edge), not proof that no hand exists in the video
- Silhouette + body parameters: 451 rows; selfie mask detected on 451/451

## Body parameters — honesty rules
All values below are normalised (pose) or pixels (mask) only. NOT cm.
No 3D depth is claimed. This is a HEAD-AND-SHOULDERS CLOSE-UP, so:
- Hip, waist, chest, thigh, calf widths: NOT MEASURABLE — hips/knees never in
  frame, visibility ~0, so the script correctly wrote 0 rows for those widths.
  Do not quote any hip/waist/thigh number for this video.
- Pose shoulder-width median 0.7837 and torso-lean median 174.5° are NOT
  anatomical widths/leans: they are computed from a close-up, off-frame
  extrapolated pose and must not be quoted as body measurements.
- Mask shoulder-row width median 853 px (451 rows) is a mask row at shoulder
  height in a close-up that includes head, hair, top, and the pink cloth at the
  edge — NOT a shoulder width. Thigh gap: NOT MEASURABLE (no thigh rows at all).
- Buttocks: NOT VISIBLE (head-and-shoulders framing only).
- Tissue jiggle: NOT MEASURED (no body in frame to measure).

## Face parameters (the usable layer; lower face partly covered by the mask)
Medians over the 445 face-detected frames, tracker output only:
- Eye open (derived): left 0.1401, right 0.1488 (normalised eye-height/width)
- Jaw open (derived, normalised): 0.0274; mouth width 0.2500; mouth-open ratio 0.1147
- Gaze dx: left −0.0620, right 0.0422 (small, near-centre)
- Blendshapes (medians; max in brackets): jawOpen 0.0003 (0.3772),
  mouthSmileLeft 0.0588 (0.811), mouthSmileRight 0.0802 (0.9222),
  eyeBlinkLeft 0.4125 (0.5478), eyeBlinkRight 0.2704 (0.4288),
  mouthPucker 0.4636 (0.9565)
- Caution: the pink mask covers the chin/jaw, so lower-face blendshapes
  (jaw, pucker, smile) are tracker estimates over a covered jaw, not clean
  lip/jaw motion. The reliable part is eyes, brows, and upper-face motion plus
  the visible mouth opening through the mask.

## Blender / gameplay lesson (only what is visible)
In plain words: a close-up talking-head reference for a woman in a skincare
mask chatting to camera, with slow camera push-in to the lips at the end.
Useful ONLY as a face/eyes/mouth reference — talking mouth movement, blinks,
and gaze while wearing a face mask. NOT a body, walk, dance, idle, or
physics reference (no body is visible), NOT a hand reference (hands untracked),
and NOT a poke/contact reference. Any clip from it must be labelled
FACE-ONLY, HEAD-AND-SHOULDERS CLOSE-UP, LEAD-SUBJECT-ONLY.

## Files
- `v157.mp4`, `v157-h264.mp4`, `track157.py`
- `v157_pose.csv`, `v157_face_mesh.csv`, `v157_face_blendshapes.csv`,
  `v157_eyes_lips.csv`, `v157_hands.csv`, `v157_body_params.csv`
- `frames/check_1.jpg` (frame 0), `check_2.jpg` (112), `check_3.jpg` (225),
  `check_4.jpg` (337), `check_5.jpg` (450)
- `video157_motion_notes.json`, this REPORT.md

## Limits
No retarget claimed (tracking CSVs are not playable clips). No cm measurements.
No ARKit/Rokoko claims. Nothing pushed to any repo. Master index not updated
(parent consolidates).
