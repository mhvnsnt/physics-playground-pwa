# AUTHORED FROM STILLS — Pose / Motion Study (two stills, bring-to-life route)

**Label on every page of this job: AUTHORED FROM STILLS.**
This is **not** gif mocap. It is **not** tracked video mocap. No animated
frames were extracted, because no animated file exists on disk for these
stills (see verification below). Every motion below is an authored
interpretation of a single frozen pose: what each visible body part would
naturally do next, in order, so the pose can be played as a loop.

**Scope of this restart:** study only. No Blender run, no render, no video
file, no model file, no push, and no change to any live file. The verified
originals were read only and were not overwritten, renamed, or re-saved.

## 1. Verified sources — what the stills actually are

Checked directly with `file`, Python/Pillow, byte header, size, and SHA-256.
Both files start with the JPEG magic bytes `FF D8 FF E0` (`JFIF`).

| Still | File as received (read only) | Actual format | Dimensions | Frames | Size | SHA-256 |
|---|---|---|---|---|---|---|
| Still 1 | `~/workspace/user/files/1000181349_8_ink4.png` | JPEG, despite the `.png` name | 800 × 800 | 1 | 133,065 bytes | `9d7ca79e6ec02bcfe936762707bc5323d2671d9c502c896e03b39e6615ab79ce` |
| Still 2 | `~/workspace/user/files/1000181348_9_ncbm.jpg` | JPEG | 1,920 × 1,920 | 1 | 216,249 bytes | `f6581c043977dc82ad01d6df79d33beccee407b40e3a22170ded7e06e922f80f` |

**Consequence, stated plainly:** Jay said the first still "should be a gif
with movement already." The file as received is not that. It is one JPEG
frame. One frame cannot be frame-extracted, tracked, or turned into mocap,
because there is no second frame for anything to move to. The authored
route below is therefore the only honest route for these two files as they
stand. If the real animated file arrives later, Still 1 switches to real
frame extraction (see §5) — the authored study is kept separate and is
never relabelled as gif frames.

**Prior-job staging checked (targeted paths only):**
`~/workspace/still-life-work/MOTION-STUDY.md` — the prior job's study,
which records the same Still 1 correction. This restart does not copy,
overwrite, or reuse that job's Blender outputs; it builds a fresh,
non-Blender authored study.

**Watermark rule:** Still 2 carries a corner watermark from another maker.
The pose and expression only were studied. The watermark is not
reproduced, transcribed, copied into any output file, or used as a design
element in any form. Nothing in this study claims the stills as ours.

## 2. Shared character reading (pose reference only)

Both stills show the same character design, read from the images only:
pale skin, straight magenta-pink bob with a blunt fringe, two long smooth
pale horns curving up and out from the head, red glowing eyes with heavy
dark lash/winged liner, small nose markings, cheek beauty marks, red
markings on arms/shoulders/thighs, and spiked collar and wrist/ankle
bands, with long pointed nails. Thick build, adult anthro/demon design.
This study uses that design only as a pose reference. It does not claim
the character is in the collection, and it does not assign her to any
collection model.

**Rig note (applies to both loops):** this study is rig-agnostic. It names
body channels (head, eyes, jaw, tongue, shoulders, arms, wrists, fingers,
spine, hips, knees), not a specific model's bones. Horns move rigidly with
the head — horns do not flex. Hair follows the head a beat behind it.
If the rig later chosen for a test has no tongue chain, the tongue beats
are not faked: record "no tongue chain" and animate jaw/mouth only around
a still tongue, never invent a tongue bone.

## 3. Still 1 — face-forward, close-up, tongue out

Camera: extreme close-up, slightly below the face, looking up. A
first-person hand/forearm enters from the bottom-right toward her mouth.

**Frozen pose, as seen:**
- **Head:** tilted slightly forward and down toward camera, chin tucked,
  face square to the lens.
- **Eyes:** wide open, looking straight down into the camera, red glow,
  heavy upper lids, relaxed lower lids.
- **Mouth/tongue:** mouth open, tongue extended long, flat, slightly
  curled at the tip, hanging down past the chin toward the foreground hand.
  This is the key motion of this still — without tongue motion the shot
  goes dead.
- **Shoulders/arms/hands:** both arms extended out and down to the sides,
  palms open, fingers spread long, braced against the corridor side
  surfaces.
- **Spine/torso:** torso pitched forward over the camera, shoulders
  rolled forward.
- **Hips/legs:** legs bent, kneeling/crouched below frame; thighs visible
  at the bottom of frame; feet not visible.
- **NOT visible — never invented:** feet, the back of the head/horns from
  behind, the full torso below the waist, and anything behind the camera.
  The loop must not claim those parts.

**AUTHORED FROM STILLS loop — Still 1 (8.0 seconds, loops to its own
start; beat 6 returns exactly to beat 1):**

| Beat | Time | Channels, in order | Authored action |
|---|---|---|---|
| 1 | 0.0–1.0 s | Spine, shoulders, chest | Settle into the frozen pose; one slow breath in — chest rises, shoulders lift with it, torso rocks a fraction forward. |
| 2 | 1.0–2.5 s | Head, eyes, hair | Slow head sway to one side (~5–8°), gaze slides with the head, then drifts back toward camera; hair swings a beat behind the head; horns stay rigid with the head. |
| 3 | 2.5–3.5 s | Eyes, head, tongue | One long blink (lids closing top-down), head centres, gaze returns to camera; tongue tip curls up slightly. |
| 4 | 3.5–5.0 s | Tongue, jaw | Tongue tip flicks side to side once, then the tongue retracts partway and extends again; jaw opens/closes slightly with it. |
| 5 | 5.0–6.5 s | Fingers, wrists, arms, hips, knees | Fingers flex and spread, wrists roll slightly, arms sway with the torso; weight shifts knee to knee, hips rock subtly, knees press and ease. |
| 6 | 6.5–8.0 s | All (breath out) | Breath out — chest falls, shoulders settle, head returns to the tucked-forward base, tongue returns to the extended base pose. Loop point = beat 1. |

## 4. Still 2 — bent over toward camera, back arched

Camera: high angle, looking down at her from above/front as she bends
toward the lens, body arched, back toward camera in the upper frame.

**Frozen pose, as seen:**
- **Head:** dropped forward and down, then face turned up toward camera,
  chin low, forehead toward the lens.
- **Eyes:** half-lidded, heavy-lidded, looking up into the camera, red
  glow, long lashes.
- **Mouth:** closed, lips relaxed, slight natural pout; no tongue visible.
- **Shoulders/arms/hands:** arms extended forward/down, hands planted and
  braced wide, fingers long and spread, one hand near the bottom-left of
  frame with nails extended.
- **Spine/torso:** deep forward bend, back arched upward in the upper
  frame, shoulders dropped low, chest toward the floor/camera.
- **Hips/legs:** hips raised high behind, legs bent and spread, thighs
  visible in the upper frame; feet not clearly visible.
- **NOT visible — never invented:** feet, face in profile, the front of
  the torso below the chest, and floor-surface detail. The loop must not
  claim those parts.

**AUTHORED FROM STILLS loop — Still 2 (8.0 seconds, loops to its own
start; beat 6 returns exactly to beat 1):**

| Beat | Time | Channels, in order | Authored action |
|---|---|---|---|
| 1 | 0.0–1.0 s | Spine, chest, shoulders | Settle into the frozen arch; one slow breath in — the arch deepens slightly, shoulder blades rise, chest moves toward the floor/camera. |
| 2 | 1.0–2.5 s | Head, eyes, hair | Head lifts toward camera a fraction, then drops again; gaze slides from camera to floor and back; hair swings with the head. |
| 3 | 2.5–3.5 s | Eyes, mouth | One slow blink; lids open wider on the head lift; lips part slightly on the inhale, then close to the relaxed base. |
| 4 | 3.5–5.0 s | Hips, knees, spine | Hips rock side to side once, then forward/back once; weight shifts leg to leg; knees bend and straighten slightly; the arch eases and deepens with the rock. |
| 5 | 5.0–6.5 s | Fingers, wrists, arms | Fingers curl and spread against the braced surface, wrists flex, arms sway as the torso rocks. |
| 6 | 6.5–8.0 s | All (breath out) | Breath out — arch settles to the frozen base, head returns to the dropped-and-turned-up base, gaze returns to camera. Loop point = beat 1. |

## 5. What true mocap needs — exactly what Jay should send

True mocap is **not** possible from the two files above, and no file in
this job pretends otherwise. For real mocap, Jay should send **one** of
the following, for the same pose/moment he meant:

1. **The actual animated GIF file itself, sent in chat** — a real `.gif`
   file whose header is `GIF89a` or `GIF87a`, with **more than one frame**,
   a readable frame count, and a frame rate/duration. Not a screenshot of
   it, not a still exported from it, not the current single-frame JPEG
   renamed to `.gif`, and not a link to a page that only shows a still.
2. **Or the original post/share link to that animated GIF/video** — the
   link to the post where the moving version lives, so it can be fetched
   through the pinned route (share link → canonical post/media URL →
   download, then frame extraction), rather than from a still saved off it.
3. **Or a real video file of the same moment** — `.mp4`, `.webm`, or
   `.mov`, sent in chat or by its original share link, with actual moving
   frames.

**Before any tracking starts, the parent must duplicate-check it:**
compare filename and SHA-256 against `~/workspace/user/files/` (including
the two stills above) and confirm it is not a duplicate of a file already
on disk, and confirm the frame count is greater than 1. Only then does
the treatment switch: real frame extraction → landmark tracking → mocap,
filed under a mocap name, with this authored study kept separate and
never merged into or relabelled as the tracked result.

## 6. What this job did NOT do

- No gif frames were extracted (there are none to extract).
- No tracked mocap CSV, pose track, or retarget was produced.
- No Blender file, render, video, or model file was produced in this restart.
- No file was pushed and no live file was changed.
- No watermark was reproduced, and the stills are not claimed as ours.
- Nothing here is called gif mocap, video mocap, or tracked motion.

**Companion file:** `AUTHORED-FROM-STILLS-ordered-sequence.json` — the
same two 8-second loops in machine-readable beat order, with
`"method": "AUTHORED FROM STILLS"` and `"is_mocap": false` on every entry.
