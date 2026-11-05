# Video 153 — REPORT

## Source
- Share (verbatim, as sent): https://www.facebook.com/share/r/1A7e96JJds/
- Canonical reel: https://www.facebook.com/reel/1837778697672730
- Owner (yt-dlp title/uploader): DreamThru Sinz. No separate caption returned; none invented.
- Duplicate check: share code `1A7e96JJds` was NOT in the master index at start (151 videos indexed at that time); video 152 was already taken by a sibling job, so this video took the next free number, 153. No re-download of an existing video.

## Download (pinned route, first try, no login/cookie/browser)
- `python3 -m yt_dlp` on the share link, which redirected to the canonical reel and downloaded first try.
- File: `v153.mp4` — 21,218,702 B, AV1, 1440×2560, 30 fps, 63.900 s, 1917 frames, SHA-256 `5a0ba21e0c0f5ee50ce8913a926a1aefba774913b4a7f4057391e8be9067b761`.
- Working copy: `v153-h264.mp4` — 14,573,859 B, H.264, 720×1280, 30 fps, 63.900 s. Tracking ran on the half-resolution H.264 copy: a full-resolution H.264 encode was killed by memory pressure while sibling jobs were encoding (VM 7.7 GB), so the working copy was re-encoded at 720×1280 with `-preset veryfast -threads 2`. The original full-resolution AV1 file is retained untouched; track coordinates are normalised, so the downscale does not change the reported normalised values, but mask pixel widths are on the 720 px frame — see below.

## Content (frame checks 0 / 480 / 960 / 1440 / 1916)
Single woman, alone, in a living room (large TV behind her, kettlebell on the floor), wearing a pink lip-print pajama set with a matching bonnet. She dances/performs to camera for the full clip: hip sway and weight shift, arm gestures, hand on hip, lip-sync/talking faces, wide-eyed expressions, and she moves closer to the camera toward the end. No second person, no walk, no stretch routine, no pose routine beyond dance/posing in place.
- Scene check: ffmpeg scene detection (`select='gt(scene,0.4)'`) over the full clip returned ZERO scene changes — one continuous take. Under the segment-split rule, no split is needed: same person, same room, same outfit throughout, no cut to a different subject or to non-person footage.

## Tracks (every frame at 30 fps, 1917 rows each)
- Pose, 33 landmarks: **1905/1917**
- Face mesh, 478 landmarks: **1324/1917**
- Face blendshapes, 52 categories: **1324/1917** — verified: NO `tongue*` category in this tracker's blendshape output, so tongue motion is not in any CSV.
- Eyes/lips derived table: **1324/1917**
- Hands, 2×21: **1284/1917** frames with a hand (966 one-hand, 318 two-hand)
- Silhouette + body parameters: **1917 rows** (selfie mask on 1917/1917)

Face detection runs: 207–280, 282–618, 658–981, 1022–1080, 1193–1663, 1856–1860, 1863–1916. Missing face frames (593) are the opening (face small / motion), a mid-clip gap, and the very close-up ending — nothing filled in.

## Face numbers (the usable result)
Blendshape scores, detected frames only (0.0–1.0):
- jawOpen median 0.0431 / max 0.7076 (frame 414) — mouth mostly closed, talking/lip-sync, with occasional wider openings; NOT a held wide-jaw clip.
- mouthPucker median 0.0226 / max 0.9967 (frame 858); pucker > 0.5 on 101 frames — a strong pout moment, not just a spike.
- mouthSmileLeft median 0.0106 / max 0.8235 (frame 304); mouthSmileRight median 0.0128 / max 0.8672 — smiling moments, not a sustained smile clip.
- browInnerUp median 0.9342 / max 0.9987 (frame 1438); browInnerUp > 0.5 on 1045 detected frames — the tracker reads brows as raised through most of the clip. Consistent with the expressive performance in the frame checks, but treat the absolute level cautiously: it is a blendshape score, not a measured brow angle.
- browDown medians 0.0 — not a frowning clip.
- eyeBlinkLeft/Right medians 0.0782 / 0.0940; threshold-crossing counts (score crossing 0.5) 49 left / 44 right — tracker-threshold counts, NOT a verified blink rate, and gaps in face detection break the sequence.
- Eyes/lips table: eye-open median L 0.2010 / R 0.2183; gaze (2D iris estimate) near-centre with small side movement (gaze_dx medians −0.0023 / +0.0268); mouth width median 0.0713 normalised.
- Tongue: NOT TRACKED. No tongue is clearly the focus here, but the tracker's blendshape set has no tongue channel, so any retarget from these tracks alone would leave the tongue still. A tongue layer would need a tongueOut-capable tracker (e.g. ARKit `tongueOut`) or hand-authored motion — never faked from these CSVs.

## Body parameters (normalised / pixel units only, NOT cm)
- Upright filter (shoulders + hips visibility ≥ 0.5): **1880/1917 pass** — this is a frontal, upright, full-body clip for most of its length.
- Pose widths (normalised, upright rows): shoulder median 0.3870, hip median 0.2387. These are frontal-view pose widths for a clothed subject, NOT anatomical widths and NOT cm.
- Silhouette mask row widths (pixels on the 720 px-wide working copy, NOT anatomical widths; the mask spans loose pajamas, so rows are clothed spans): shoulder 392 px, chest 423 px, waist 382.5 px, hip 392 px, thigh 387 px, calf 279 px (medians). Circumference columns in the CSV are π × row width, pixels only.
- Thigh gap: mask rows carry a gap value on 1486 rows, median 0 px, and > 0 px on only 86 rows — the thighs touch/overlap in this stance for most of the clip. No thigh-gap figure is quoted beyond that.
- Knees ≥ 0.5 visible: left 1725/1905, right 1489/1905; hips ≥ 0.5 visible: 1880+/1905.
- Hip centre x range 0.3084–0.6389 — side-to-side sway / movement toward camera, NOT a walk path. Hip centre y reaches 1.0678 (> 1.0) on close-up frames, i.e. hips extrapolated/off-frame at the end — do not quote the y range as travel.
- Buttocks: visible clothed in frontal view; no 3D depth claimed, no separation measurement from a clothed frontal view.
- Jiggle: NOT MEASURED as tissue jiggle. Width variation here is dance sway, stance change, and camera approach — motion-dominated. Do not use as a tissue-jiggle figure.

## Blender / gameplay lesson (only what is visible)
A standing dance/posing-to-camera reference: hip sway and weight shift in place, arm gestures, hand-on-hip posing, lip-sync/talking faces with raised brows, wide-eyed expressions, and a strong pout moment — plus a move-closer-to-camera ending. It pairs with the face clips 143 (wide jaw + pucker), 147 (held closed-mouth pout), and 149 (talking/smiling): 153 adds a full-body dance context for the same expression family. NOT a walk, stretch, or locomotion reference. No poke, press, or dent appears — do not use for belly-poke parameters.

## Deliverables (all in this folder)
- `v153.mp4` (original AV1, full resolution), `v153-h264.mp4` (720p H.264 working copy, tracking source)
- `v153_pose.csv`, `v153_face_mesh.csv`, `v153_face_blendshapes.csv`, `v153_eyes_lips.csv`, `v153_hands.csv`, `v153_body_params.csv` — 1917 rows each
- `track153.py` (tracker script; adapted from the video 152 script with video-153 names, plus a neutral buttock placeholder — REPORT.md governs, not the CSV placeholder strings), `track153.log`
- `frames/check_0.jpg`, `check_480.jpg`, `check_960.jpg`, `check_1440.jpg`, `check_1916.jpg`
- `video153_motion_notes.json`

## Limits carried forward
No retarget claimed (tracking CSVs are not playable clips; no bone maps exist yet for Qhala/Daldri/Pond/Jessy). No cm measurements. No ARKit/Rokoko claims. Nothing pushed. Does NOT need the FDown browser route.
