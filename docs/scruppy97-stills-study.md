# Scruppy97 stills study — 2026-11-04 (side-chat land + stage + wire job)

Private repo only. Study notes only. NO images are landed in this file or
in this batch, and no image bytes, links to images, or image hashes are
included. System-level technical language only, no graphic detail beyond
the framing and posture terms needed to define a trackable motion.

## Correction: these are NOT gifs, and there is NO gif motion to mocap

Verified on disk with `file` and Pillow (frame count, format, size):

- The 3 files named `*.gif` in ~/workspace/user/files/ are actually
  single-frame JPEG stills, 1 frame each:
  - scruppy_71_r2mq.gif — JPEG, 165x156, 1 frame
  - _m_ldpwiqacxtE_Ai__mh_xCv0WR7RkFtKqQvQ_51952591b__1__69_khq3.gif
    — JPEG, 430x242, 1 frame
  - _m_ldpwiqacxtE_Ai__mh_u1oG6l1jgbqbW7ue_52708451b_70_nmfg.gif
    — JPEG, 430x242, 1 frame
- The 7 files named `images_-_2026-11-04T204*.jpeg` are also single-frame
  JPEG stills, 1 frame each: six at 588x330, one at 430x241.

Total: 10 stills, 0 animated frames, 0 seconds of motion. Do NOT claim
gif mocap, do NOT present authored motion as gif frames, and do NOT
present these stills as a video. If Jay later sends actual animated gif
files, switch to real frame extraction + per-frame tracking then, with
frame counts and CSV row counts, before claiming any mocap.

## Creator note (public aggregator snippets only, not a primary profile)

Scruppy97 is a public adult creator, X handle @scruppy97, 18+ only,
described in public aggregator snippets as a US-based, non-binary,
body-positive creator with a large X following (third-party mirrors
report ~413-415k; that count is NOT verified against a primary profile
here). No named "classic meme motion" was found in a public search for
Scruppy97 in this job — the back-view framing in the stills below is
what the user sent, not a named meme found online. Any back-view hip
motion is therefore OWED as a real clip, not inferred from stills.

## Per-still framing, in upload order as displayed

Framing and tracker-usability only. No timing, rhythm, speed, or jiggle
can be derived from a single still, and none is claimed here.
"Not visible" means the still does not show it, never a filled-in value.

- Still 62 (588x330): front close-up. Face fully visible, gaze to
  camera, head upright. Tracker-usable: face landmarks, eyes, mouth.
  Not visible: full body pose, hands, back view, motion.
- Still 63 (588x330): medium seated shot, torso facing camera, head
  turned in profile looking back. Tracker-usable: torso posture, head
  turn, partial face in profile. Not visible: full face front, back
  view, hands in full, motion.
- Still 64 (588x330): front close-up, face visible, head slightly down.
  Tracker-usable: face landmarks, eyes, mouth. Not visible: body pose,
  hands, motion.
- Still 65 (588x330): front close-up, face visible, head down, hair
  partly across the face. Tracker-usable: partial face landmarks.
  Not visible: full face, body pose, motion.
- Still 66 (588x330): front close-up, head down, one hand visible near
  the torso. Tracker-usable: partial face, one hand. Not visible: full
  body pose, motion.
- Still 67 (430x241): medium seated shot, torso forward, head down,
  face partly obscured by hair. Tracker-usable: torso posture, partial
  face. Not visible: full face, back view, motion.
- Still 68 (588x330): back view, lower-torso close-up, from behind,
  standing / bent posture. Face not visible. Tracker-usable: back-view
  silhouette and hip-width proxy only. Not visible: face, front pose,
  hands in full, motion.
- Still 69 (430x242, .gif name): back view, lower torso, bent over a
  bed, from behind. Face not visible. Tracker-usable: back-view
  silhouette and hip-width proxy only. Not visible: face, front pose,
  motion.
- Still 70 (430x242, .gif name): back / side view, lower torso, on a
  bed, from behind. Face not visible. Tracker-usable: back-view
  silhouette and hip-width proxy only. Not visible: face, front pose,
  motion.
- Still 71 (165x156, .gif name): standing full-torso front view, face
  visible, hands on hips, dark top. Tracker-usable: torso posture,
  face, hand placement on hips. Not visible: full body / legs in full,
  back view, motion.

If a file was reordered on upload, re-check the filename against its
thumbnail before using a still for retargeting — the framing groups
above (face close-ups, seated torso, back view, standing torso) are
the robust part; individual order within a group is secondary.

## What these stills can and cannot be used for

Can be used for (pose reference only):
- Face reference for Adri / Kiriko original face systems (face-visible
  stills only), with the existing ARKit 52 mappings
  (docs/face-tongue/mappings/adri.md, kiriko-original.md).
- Back-view silhouette / hip-width proxy reference (back-view stills
  only), with widths labelled as pixel / normalised proxies, never cm.
- Hand-placement reference for the standing still only.

Cannot be used for, from stills alone:
- Any motion, timing, rhythm, blink rate, hip sway, or jiggle value.
- Any back-view "meme motion" — that needs a real moving clip.
- Any claim that Adri or Kiriko "does" a Scruppy97 motion — no retarget
  exists yet, and no retarget is claimed here.

## Authored bring-to-life plan (labelled AUTHOR, separate from tracked data)

If a still is to be brought to life, the motion must be AUTHORED and
labelled as such, never presented as tracked from the still:
- Idle / breathing and head-turn from the existing rig-motion idle
  template, with blink timing from the real tracked blink map
  (docs/face-tongue/BLINK-MAP.md), not from stills.
- Hip sway only if a real tracked back-view clip is supplied; otherwise
  the sway is authored, labelled authored, and its timing is a chosen
  value, not a measured one.
- The authored version is a placeholder for a real clip, not a
  replacement for one. The real clip remains owed.

## Owed, not landed

- Scruppy97 real moving clip (video or true animated gif) with
  per-frame tracking, for back-view motion and for face motion.
- Retarget of any such tracked clip to Adri first, then Kiriko original,
  viewed moving on the model before it counts as an animation.
