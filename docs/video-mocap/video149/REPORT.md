# Video 149 — REPORT

## Source
- Link sent: https://www.facebook.com/reel/1613820493564318?mibextid=9drbnH&s=yWDuG2&fs=e
- Canonical reel: https://www.facebook.com/reel/1613820493564318
- Owner: SexyBaka Cosplays (yt-dlp title/uploader)
- Caption (from metadata, verbatim short tags): "Good boy 🥹#goviral #explorepage✨ #teasers #reelsviral"
- Download: pinned route, first try, no login/cookie/browser. yt-dlp 2026.10.26.
- File: v149.mp4 — 1,580,639 B, AV1, 1080×1920, 30 fps, 7.708 s, 231 frames,
  SHA-256 `a4e0057aa78b7476e6c3e77821fd5c9166660fd602049acc98c07cde4546800f`
- Working copy: v149-h264.mp4 (3,600,122 B, H.264) — REQUIRED. OpenCV reads 0 frames
  from the AV1 original on this VM (hardware AV1 decode unsupported); all tracking
  ran on the H.264 copy.

## Content (frame checks 1/61/121/181/231)
Single woman, head-and-shoulders selfie close-up straight to camera, indoors.
Voluminous curly red/magenta hair, dark top with a white spider-web pattern.
A face-expression / talking clip, not a body clip: she talks to camera with
sustained eye contact, smiles (teeth visible in places), glances side to side,
raises her brows, and gestures with one hand near her chest. On-screen text in
the middle frames invites the viewer to look at her eyes. No second person, no
dance, stretch, walk, or pose routine.

## Tracks (every frame at 30 fps, 231 rows each)
- Pose, 33 landmarks: 231/231 flagged detected — but below-shoulder landmarks are
  extrapolations on a cropped close-up, NOT measurements (hips/knees visibility
  0/231 at >=0.5).
- Face mesh, 478 landmarks: 231/231
- Face blendshapes, 52 categories: 231/231 — NO tongue column in this tracker's
  blendshape output (verified: no `tongue*` category), so tongue motion is not
  in any CSV.
- Eyes/lips derived table: 231/231
- Hands, 2×21: 74/231 frames with a hand, all 1 hand, 0 two-hand (hand mostly out
  of frame / near chest; framing, not a tracking failure).
- Silhouette + body parameters: 231 rows; selfie mask on 231/231.

## Face numbers (the usable result)
- jawOpen median 0.3927 / max 0.5982 (frame 204) — talking with a moderately open
  jaw, not a held wide-open pose like video 143.
- browInnerUp median 0.7835 / max 0.9087 — brows held raised through most of the clip.
- mouthSmileLeft median 0.2906 / max 0.8868 (frame 230); mouthSmileRight median
  0.2615 / max 0.8881 — a smiling, talking clip.
- mouthPucker median 0.0827 / max 0.2191 — low; NOT a pout clip (unlike 143/147).
- Eye-open median L 0.2586 / R 0.2727 (normal open eyes, not narrowed).
- Gaze (2D iris estimate): near-centre with small side-to-side movement
  (gaze_dx L median −0.0203, range −0.0415 to +0.0219) — sustained eye contact
  with glances, matching the on-screen invitation to look at her eyes.
- Blink events (blendshape > 0.5): L 0, R 0 — no full blinks crossed threshold;
  not a verified blink rate.

## Body parameters — honesty rules
- Pose shoulder-width median 0.8965 normalised (range 0.7884–1.1005) is NOT an
  anatomical width: the close-up fills the frame with head/shoulders, and the
  pose model extrapolates shoulders beyond the frame edge.
- Pose hip-width median 0.6896 is likewise an extrapolation — hips are out of
  shot (visibility 0/231), never quote it as a body measurement.
- Mask shoulder row-width median 1053 px (1080 px frame) is a pixel span of the
  cropped close-up, not a shoulder width.
- Hip/waist/chest/thigh/calf mask rows: NONE (no hip row could be set, since hip
  landmarks are not visible). Hip/waist/thigh/calf widths: NOT MEASURABLE.
  Thigh gap: NOT MEASURABLE. Buttocks: NOT VISIBLE. Tissue jiggle: NOT MEASURED
  (no body tissue in frame; width variation is head/camera movement).

## Blender / gameplay lesson (only what is visible)
Strong reference for a talking, smiling, eye-contact face layer: sustained
brow raise + smile + talking jaw + direct gaze with small side glances. Pairs
with 143 (wide jaw + pucker) and 147 (held closed-mouth pout): 149 adds the
friendly talking/smiling end of the range, which neither of those covers.
NOT a body, walk, pose, stretch, or dance reference. No poke, press, or dent
appears — do not use for belly-poke parameters. Tongue limitation stated
plainly: no tongue channel in these tracks; a tongue layer would need a
tongueOut-capable tracker (e.g. ARKit `tongueOut`) or hand-authored motion,
never faked from these CSVs.

## Limits
- No retarget claimed (tracking CSVs are not playable clips; no bone maps exist
  yet for Qhala/Daldri/Pond/Jessy).
- No cm measurements anywhere. No ARKit/Rokoko claims. Nothing pushed.
- Tracker: track149.py (adapted from track147.py), MediaPipe Tasks API,
  LD_LIBRARY_PATH=~/workspace/video-mocap/lib + video-mocap venv python.
