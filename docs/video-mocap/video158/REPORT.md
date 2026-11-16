# Video 158 — REPORT

## Download (pinned route, first try, no login/cookie/browser)
- Share: https://www.facebook.com/share/r/1CF6ZoGFTU/
- Canonical reel: https://www.facebook.com/reel/1622075515956941/
- Owner: cristongue22 (yt-dlp uploader). No caption/description was returned
  by yt-dlp, none invented. (The yt-dlp title line is only a views/reactions
  line: "38K views · 948 reactions | cristongue22 on Reels".)
- File: `v158.mp4` — 3,838,561 B, AV1, 1152×2048, 30 fps, 9.963 s, 298 rows,
  SHA-256 `28b5879c9bd4ff478681bac31aab54c2542e945a831569199b915043f18902c5`
- Working copy: `v158-h264.mp4` (H.264, 1152×2048, 4,310,780 B), used for tracking
  (OpenCV reads 0 frames from AV1 on this VM).
- Duplicate check: share code `1CF6ZoGFTU` was not in
  ~/workspace/mocap-library/MASTER-INDEX.json at start (152 videos indexed).
  No collision with an existing folder. No FDown browser route needed.

## Content (frame checks 0 / 74 / 149 / 223 / 297)
Head-and-shoulders close-up, single woman, head tilted sideways, long dark
hair with fringe, nose stud, dark top with a pink/red trim at the neckline.
A hand/fingers are visible at the top-right edge, touching her hair, in every
frame check. Sequence of mouth expressions to camera: tongue stuck out flat
(frame 0), mouth open with tongue curled inside (frame 149), and a pout/kiss
shape (frame 297). Eyes look at camera with small side glances. There is no
body movement, no walk, no dance, no stretch, and no poke, press, or dent —
do not use for belly-poke or body-physics parameters. This is a FACE clip,
not a body clip. IMPORTANT: the tongue IS visible in the video frames, but
the tracker has NO tongue column (see below), so tongue motion is visible in
the video and in the frame checks, but is NOT in any CSV.

## Tracks (every frame at 30 fps, 298 rows each)
- Pose, 33 landmarks: 275/298 flagged detected — BUT only head/shoulders are
  in frame. Shoulders visible ≥0.5 on 275/298; hips 0/298, knees 0/298
  (visibility medians ~0.003, hip y median ~1.80, i.e. extrapolated outside
  the frame). Every landmark below the shoulders is NOT a real measurement
  and must not be quoted.
- Face mesh, 478 landmarks: 298/298
- Face blendshapes, 52 categories: 298/298 — verified: NO tongue column
  (`tongueOut` is not a column) in this tracker's blendshape output, so the
  tongue-out / tongue-curl motion seen in the frames is NOT in any CSV
- Eyes/lips derived table: 298/298
- Hands, 2×21: 0/298 — tracker found no hands, even though fingers are
  visible at the top-right edge in every frame check; this is a tracker miss
  (partial hand at the frame edge), not proof that no hand exists
- Silhouette + body parameters: 298 rows; selfie mask detected on 298/298

## Body parameters — honesty rules
All values below are normalised (pose) or pixels (mask) only. NOT cm.
No 3D depth is claimed. This is a TILTED HEAD-AND-SHOULDERS CLOSE-UP, so:
- Hip, waist, chest, thigh, calf widths: NOT MEASURABLE — hips/knees never in
  frame, visibility ~0, so the script correctly wrote 0 rows for those widths.
  Do not quote any hip/waist/thigh number for this video.
- Pose shoulder-width median 1.0351 and torso-lean median 170.4° are NOT
  anatomical widths/leans: they are computed from a tilted close-up with
  extrapolated off-frame landmarks and must not be quoted as body measurements.
- Mask shoulder-row width median 1151 px (275 rows) is a mask row at shoulder
  height in a close-up (frame width 1152 px, so the row is essentially the
  full frame width) — NOT a shoulder width. Thigh gap: NOT MEASURABLE
  (no thigh rows at all).
- Buttocks: NOT VISIBLE (head-and-shoulders framing only).
- Tissue jiggle: NOT MEASURED (no body in frame to measure).
- Orientation note: the head is tilted sideways in the frame throughout, so
  pose "lean" and left/right values are in tilted image space, not upright
  anatomical space.

## Face parameters (the usable layer)
Medians over the 298 face-detected frames, tracker output only:
- Eye open (derived): left 0.1024, right 0.1341 (normalised eye-height/width)
- Jaw open (derived, normalised): 0.1230 (max 0.1588); mouth width 0.3517;
  mouth-open ratio 0.3785 (max 0.6229) — the wide-open mouth frames are the
  tongue-out / open-mouth expressions in the frame checks
- Gaze dx: left 0.0011, right −0.0077 (near-centre, looking at camera)
- Blendshapes (medians; max in brackets): jawOpen 0.5097 (0.8217),
  mouthSmileLeft 0.8639 (0.9721), mouthSmileRight 0.9106 (0.9715),
  eyeBlinkLeft 0.3523 (0.4812), eyeBlinkRight 0.3715 (0.5639),
  mouthPucker 0.0199 (0.966 — low median, high max: the pout frames at the end),
  mouthFunnel 0.0817 (0.4287)
- Tongue: VISIBLE in frames 0 and 149 (out, then curled), but NOT TRACKED —
  no tongue column exists in the blendshape CSV, and no tongue landmark set
  is in the face-mesh CSV beyond the standard 478 (which do not label tongue).
  Do not claim a tongue track from this video.

## Blender / gameplay lesson (only what is visible)
In plain words: a close-up face-expression reference — a woman tilting her
head and making playful mouth faces at camera: tongue out, mouth open with
tongue curled, then a big pout/kiss shape, with eyes on camera. Useful ONLY
as a face/eyes/mouth-expression reference, especially open-mouth and pout
shapes. NOT a body, walk, dance, idle, or physics reference (no body is
visible), NOT a hand reference (hands untracked), NOT a tongue track (no
tongue column), and NOT a poke/contact reference. Any clip from it must be
labelled FACE-ONLY, TILTED HEAD-AND-SHOULDERS CLOSE-UP, LEAD-SUBJECT-ONLY.

## Files
- `v158.mp4`, `v158-h264.mp4`, `track158.py`, `track158.log`
- `v158_pose.csv`, `v158_face_mesh.csv`, `v158_face_blendshapes.csv`,
  `v158_eyes_lips.csv`, `v158_hands.csv`, `v158_body_params.csv`
- `frames/check_1.jpg` (frame 0), `check_2.jpg` (74), `check_3.jpg` (149),
  `check_4.jpg` (223), `check_5.jpg` (297)
- `video158_motion_notes.json`, this REPORT.md

## Limits
No retarget claimed (tracking CSVs are not playable clips). No cm measurements.
No ARKit/Rokoko claims. Nothing pushed to any repo. Master index not updated
(parent consolidates).
