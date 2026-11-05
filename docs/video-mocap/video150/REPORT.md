# Video 150 — TRACKED (pinned yt-dlp route, first try)

- Share link (verbatim): https://www.facebook.com/share/r/18nzTvsvSS/
- Canonical reel: https://www.facebook.com/reel/1736697534738435
- Owner: Joan Matah (yt-dlp title/uploader)
- Caption (verbatim, short): "Something for today while doing make over #longtongue #tonguetwister #facebookviral #trendingnow"
- File: v150.mp4 — 3,512,093 B, AV1, 1080×1920, 29.897 fps, 12.476 s, 373 frames,
  SHA-256 `bda28e44409966efe046844550c535b7a6b55f6e460567ab8d7f165646324064`
- Working copy: v150-h264.mp4 (H.264, 4.9 MB) — tracking ran on the H.264 copy, as
  with other AV1 originals here (OpenCV reads 0 frames from AV1 on this VM).
- Duplicate check: share code `18nzTvsvSS` was not in the master index (147 videos
  at check time, 149 by the time of writing — sibling entries 148/149 added
  separately); this video took the next free number, 150.
- Tracker: track150.py (adapted from track147.py; note: the first run wrote
  `v147_*.csv` filenames from a hardcoded name in the copied script — the files
  were renamed to `v150_*.csv` and the script was fixed; contents are video 150's
  own 373-frame run). Working combo: `LD_LIBRARY_PATH=~/workspace/video-mocap/lib`
  + video-mocap venv python.

## Content (frame checks 0/90/180/270/372)

Single woman, seated in a salon chair, filming herself in a mirror with a phone
held in both hands. She wears a black facial mask (peel-off style) covering most
of her face, a black top, short light hair, hoop earring, patterned nails. Salon
background: marble-pattern walls, mirrors, water bottles, mannequin heads on a
cabinet in later frames. She turns her head side to side, sticks her tongue out
long and repeatedly (side profile, frame ~180), and ends smiling at the mirror.
A face-expression / tongue-play clip, NOT a body, walk, stretch, or dance clip.
Clothed throughout, single subject, no second person.

## Tracks (373 frames, every frame at 29.897 fps)

- Pose, 33 landmarks: 316/373 (gaps are frames where the mirror selfie framing
  or phone occlusion drops the pose; nothing filled in)
- Face mesh, 478 landmarks: 0/373
- Face blendshapes, 52 categories: 0/373
- Eyes/lips derived table: 0/373
- Hands, 2×21: 373/373 frames with a hand (237 two-hand, 136 one-hand — hands
  holding the phone, not gesturing)
- Silhouette + body parameters: 373 rows; selfie mask detected 373/373

### Why face is 0/373 — a real result, not a tracker failure

The subject's face is covered by a black mask that hides skin landmarks, her
eyes are closed or squinting in the frontal frames, and the phone covers the
lower face in many frames. MediaPipe's face landmarker finds no face under those
conditions, so no face, blendshape, eye, or lip numbers exist for this video —
none were invented or filled in. The tongue is clearly visible in the video
(side profile, long tongue out) but has NO track channel here twice over: no
face track at all, and this tracker's blendshape output has no tongue column
(same limitation as videos 143/147). A tongue layer for this clip would need a
tongueOut-capable tracker (e.g. ARKit `tongueOut`) or hand-authored motion,
never faked from these CSVs.

## Body parameters — honesty rules

- Pose widths (normalised, pose-detected rows only, NOT cm): shoulder median
  0.4662, hip median 0.2721. These are mirror-selfie framing values for a seated
  subject whose lower body is mostly out of frame — NOT anatomical widths.
- Silhouette row widths (pixels only, NOT anatomical widths): shoulder median
  599 px, chest 824 px, waist 833 px, hip 873 px. The hip/waist rows span the
  seated body plus chair/phone area in the mask and must NOT be quoted as body
  measurements. Circumference columns in the CSV are π × row width, pixels
  only, not tape measurements.
- Hip/waist/thigh/calf widths: NOT MEASURABLE as anatomy. Thigh gap: NOT
  MEASURABLE as a standing gap — the subject is seated, legs are cropped by
  the phone/frame edge, and the 118 mask rows carrying a thigh-gap value come
  from that seated/cropped framing; no gap figure is reported.
- Buttocks: NOT VISIBLE (seated, frontal/mirror view, clothed). Tissue jiggle:
  NOT MEASURED (no body tissue in frame; width variation is head-turn and
  camera movement).
- No upright-filter pass rate is quoted: the subject is seated in a mirror
  selfie, so a standing-upright filter does not apply; pose-detected rows
  (316/373) are the usable subset.

## Blender / gameplay lesson (only what is visible)

A tongue-expression reference: head turns side to side, long tongue out in side
profile, held and repeated, ending in a smile — useful as a reference for a
tongue-out expression layer and for head-turn timing. It is NOT a body, walk,
pose, stretch, or dance reference, and it teaches NO poke/press/dent timing —
no poke, press, or contact appears. Do not use for belly-poke parameters.
Any clip from it must be labelled as a tongue-expression reference with the
face-track limitation stated (face 0/373, tongue untracked), and its pose layer
is limited to the seated mirror-selfie framing.

## Limits carried forward

No retarget claimed (tracking CSVs are not playable clips; no bone maps exist
yet for Qhala/Daldri/Pond/Jessy). No cm measurements. No ARKit/Rokoko claims.
Nothing pushed. Does NOT need the FDown browser route.
