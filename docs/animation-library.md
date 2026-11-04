# Physique Lab — Animation Library

Plain version first: this is the honest list of every motion clip that
actually exists on disk for Physique Lab. **10 clips total, across 9
characters.** Everything else is plainly marked "no clip yet" — nothing
is invented to fill a gap.

Files (staging only — nothing here was pushed to the repo):

- Data file: `animation-library-work/library.json`
  (schema `physique-lab.animation-library/1`, version 1)
- Working browser screen: `animation-library-work/lab-animation-library.js`
  (drop it on a page with `<div id="animation-library"></div>` and it
  builds the whole screen by itself)
- This doc: `animation-library-work/animation-library.md`

## What the labels mean

- **REAL** — the motion came with the character's own file. Only
  Lae'zel has one of these.
- **RETARGETED** — the motion was baked from a tracked video onto the
  character's rig. Only one of these exists: Kiriko doing a spine
  stretch from video 1.
- **AUTHORED** — a small idle motion made in-house. This is real
  motion, but it is subtle: only the root bone bobs up and down
  (a breathing idle). It is NOT a dance, a walk, or a full-body
  performance, and it is NOT jiggle.
- **no clip yet** — no counted clip exists for that character on disk.

## The 10 clips

| Character | Clip | Source | Frames | Speed | Bones | Loops? |
|---|---|---|---|---|---|---|
| Lae'zel | BG3 Female Rig.001\|Scene (excerpt) | REAL | 150 | 30 fps, 5.0 s | 418 | Yes — first and last pose agree within 0.0025, end speed ~0 |
| Kiriko | RETARGETED_v01_kiriko — spine stretch | RETARGETED | 432 | 15 fps, 28.8 s | 246 | **No** — hips and shins end in a different pose, so looping would jump |
| Kiriko | AUTHORED_idle_60 — idle breathing bob | AUTHORED | 60 | 24 fps, 2.5 s | 624 | Yes — first frame equals last exactly |
| Adri | AUTHORED_idle_60 — idle breathing bob | AUTHORED | 60 | 24 fps, 2.5 s | 727 | Yes — first frame equals last exactly |
| Astra | AUTHORED_idle_60 — idle breathing bob | AUTHORED | 60 | 24 fps, 2.5 s | 1099 | Yes — first frame equals last exactly |
| BuildABod Female | AUTHORED_idle_60 — idle breathing bob | AUTHORED | 60 | 24 fps, 2.5 s | 174 | Yes — first frame equals last exactly |
| GoldenThumbs base | AUTHORED_idle_60 — idle breathing bob | AUTHORED | 60 | 15 fps, 4.0 s | 706 | Yes — first frame equals last exactly |
| Ann | AUTHORED_idle_60 — idle breathing bob | AUTHORED | 60 | 24 fps, 2.5 s | 485 | Yes — first frame equals last exactly |
| Rahkasa | AUTHORED_idle_60 — idle breathing bob | AUTHORED | 60 | 24 fps, 2.5 s | 975 | Yes — first frame equals last exactly |
| Wolf (werewolf) | AUTHORED_idle_60 — idle breathing bob | AUTHORED | 60 | 24 fps, 2.5 s | 707 | Yes — first frame equals last exactly |

Notes that matter:

- Lae'zel's clip is an **excerpt**: the phone file holds frames 1–150.
  The source profile records a full clip of frames 1–501, but frames
  151–501 are not in the phone file and are not counted here.
- Kiriko's retarget is a **2D-plane proxy bake**: spine, chest, neck,
  head, hips and legs move (11 moving channels); arms stay near rest
  pose, because the pose data used had no elbow/wrist drive. It is a
  real clip, but it is not full-body yet.
- All 8 AUTHORED idles move only the root bone (translation range
  0.06, rotation range 0.02). GoldenThumbs' idle runs at 15 fps over
  4.0 s; the other seven run at 24 fps over 2.5 s.
- "Bones" is the skin-joint count measured in the GLB file itself.

## Characters with no clip yet (shown plainly, never faked)

- **Jessy 2.0** — her source .blend was opened in Blender 5.2 in this
  job and holds **0 actions**. Her phone file holds only 4 single-key
  sphere actions, which are prop actions, not a body clip. An older
  note claimed an AUTHORED idle for Jessy; no such clip was found in
  her phone file on disk, so it is not counted.
- **Qhala, Daldri, Conduit, Melanie Hazelton, Kasumi, Chun-li
  Summer** — no model file for these characters was found on disk at
  all, so no clip can exist locally yet.
- **Studio Female (Blender Studio, realistic)** — the rigged file has
  0 animations, and the phone bob file has no skinned rig to move.
- **Wolf (women's)** — same problem: the phone bob file has no
  skinned rig. Only the werewolf variant has a counted clip.

## What was found but deliberately NOT counted

Counting something as a clip just because a file has an animation
block would be faking it. These were found, checked, and left out,
with reasons in `library.json` under `found_but_not_counted`:

- Astra's `astra_animated.glb` holds 4 animation blocks, but they are
  two single-key poses, a 5-key pose-library transition, and a 2-key
  transition — poses, not performances.
- GoldenThumbs' rigged file holds a 1-channel `EmptyAction` —
  a placeholder, not a body clip.
- Ann's file also holds `rig_fist` (1455 channels, ~0.42 s span).
  Its content was not verified in this job, so it stays uncounted
  until its moving bones are decoded.
- Scarlett's phone file holds `Action.001` (20 channels, 90 keys).
  The header looks clip-like, but only 20 channels and content not
  verified — uncounted until decoded.
- Madelyn's decoded phone copy failed to parse (buffer overrun), and
  the source Madelyn animation is a single-key pose — uncounted.
- Wolf (women's) and Studio Female bob files, and the static Wolf
  variant — bob data with no skinned rig. They cannot move a
  character mesh.
- Ryusan/Tobi `CMU135_04_boxing` and YeahGal/YeahBoy
  `AnonRigAction` — named motion exists, but their time tracks did
  not parse cleanly in this job, and they are outside the main
  roster. Flagged for a re-export check, not counted.
- Prop files (HTST, milking machine, etc.) — props are not
  characters and are excluded from per-character counts.

## Pose videos are NOT clips

Videos 1–14 were tracked (8 tracked, 6 failed with yt-dlp "Cannot
parse data": videos 6, 7, 8, 11, 12, 13). Their pose CSVs are tracking
data, not playable clips. Only video 1 (spine stretch) has been baked
into a clip (Kiriko, above). Videos 2, 3, 4, 5, 9, 10 and 14 have pose
CSVs waiting to be baked — see `pose_sources_not_clips` in
`library.json` for the full list with row counts and detection rates.

Videos 15–58 and the newer batches (09:12 / 09:14 / 09:18) belong to a
separate video-mocap job that is still running. This job did **not**
duplicate that job and does **not** claim its clips: batch result
files show 9 tracked in 15–34 and 10 tracked in 35–58, but no retarget
GLB bake exists for any of them yet. When those bakes land, add them
as RETARGETED clips with the same measured fields — never backfill
them from CSV row counts alone.

## Library browser screen — spec

The working screen is `lab-animation-library.js`. Use it like this:

```html
<div id="animation-library"></div>
<script src="lab-animation-library.js"></script>
```

It auto-builds the screen into that container. If you build your own
page around it instead, the API is `window.AnimationLibrary`:

- `AnimationLibrary.clips` — the 10 counted clips (data, not stubs).
- `AnimationLibrary.zeroClipCharacters` — the 9 no-clip characters.
- `AnimationLibrary.filterClips({ search, character, source,
  loopableOnly })` — search matches clip name, character, or move.
- `AnimationLibrary.filterZeroClipCharacters({ search, character })`.
- `AnimationLibrary.playClip(id)` / `pauseClip()` / `togglePlay(id)` /
  `setLoop(true|false)` — timeline playback.
- `AnimationLibrary.frameAt(clip, elapsedSeconds)` — frame math with
  real loop rules (loopable clips wrap, non-loopable clips clamp at
  the last frame and stop).
- `AnimationLibrary.attachViewer(viewer)` — pass an object with
  `play(clip)`, `pause()`, `seek(frame)` and the timeline drives it.
- `AnimationLibrary.mount(container)` — build the screen by hand.

Screen layout (what the user sees, top to bottom):

1. Title "Animation Library" + a plain note: 10 real clips on disk.
2. Search box (searches clip name, character, and move).
3. Filters: character dropdown (all 18 characters), source dropdown
   (REAL / RETARGETED / AUTHORED), "Loopable only" checkbox,
   "Loop playback" checkbox.
4. Count line, e.g. "10 clip(s) shown · 9 character(s) with no clip
   yet in this filter · 10 counted clips total."
5. Clip cards, one per match, each showing: character + move,
   a labelled source badge, loop status in plain words, clip name,
   frames, fps, duration, bones, channels, moving channels, file
   size, the loop-check note, and the local file path (marked
   "local only, not served").
6. Play / Pause button, progress bar, and a live readout
   ("Frame 42 / 150 · 1.40 s / 5.00 s · playing").
7. "Characters with no clip yet" section — dashed cards that say
   "no clip yet" plus the reason. This section is never empty-filled
   with invented clips; when a filter matches no no-clip character,
   it says so.

Playback honesty: Play drives a frame-accurate timeline from the
clip's measured fps. The GLB files themselves are local-only and are
not served from this page, so until a GLB is loaded in the Lab
viewer, the timeline + frame readout is the preview, and the screen
says that. It never claims a model is moving on screen when it is
not.

Behaviour rules baked into the code:

- Loopable clips wrap when looping is on; with looping off they stop
  at the last frame.
- The non-loopable Kiriko retarget always stops at the end, even
  with looping on, because looping it would visibly jump.
- Playing an unknown clip id returns `false` — it never invents one.
- Filtering to a character with no clips shows that character only
  in the "no clip yet" section, with an empty clip list above.

## How this was measured (so it can be checked)

Every GLB below was opened and its animation block parsed directly:
animation names, channel counts, keyframe counts, time ranges, skin
joint counts, and first-frame vs last-frame values on every channel,
plus start/end velocity on moving channels. Source .blend action
counts for Jessy 2.0 and BuildABod were checked by opening the .blend
in Blender 5.2 headless in this job (both 0 actions). Adri / Kiriko
source .blend action counts (0 embedded actions) are taken from the
task brief and were not re-verified here, because their idle clips
live in the phone GLB derivatives, not in the .blends. A clip is
counted only if it is a skinned, multi-keyframe animation that
actually moves a character rig.

## What is still missing

1. Retarget bakes for tracked videos 2, 3, 4, 5, 9, 10, 14 (pose CSVs
   exist; no GLB clip yet) and for every tracked video in 15–58
   (separate job still running — do not duplicate it).
2. Any real (non-idle, non-retarget) clip for Kiriko, Adri, Jessy,
   BuildABod, Astra, GoldenThumbs, Ann, Rahkasa or Wolf — today only
   Lae'zel has one, and only as a 150-frame excerpt (full 501-frame
   clip is not in the phone file).
3. Any clip at all for Jessy, Qhala, Daldri, Conduit, Melanie
   Hazelton, Kasumi, Chun-li Summer, Studio Female and Wolf
   (women's). Model files for the middle six are not even on disk.
4. Verified clips for Scarlett (`Action.001`) and Ann (`rig_fist`) —
   both need a moving-channel decode before they can be counted.
5. Full-body retarget quality: the v01 bake drives spine/hips/legs
   only; arms need a full-landmark re-track (elbow/wrist drive).
6. On-phone playback test of every counted clip in the deployed Lab
   build — deployable build first, per Jay's sequence. This library
   verifies the files, not on-phone playback.
7. Lae'zel frames 151–501 — not in the phone file; recovering them
   needs the full source clip, not this excerpt.

## How to add a clip (for the next job)

1. Bake or export the clip to a GLB and put it on disk (private,
   never in a public repo).
2. Parse it the same way: name, channels, keyframe count, fps from
   the keyframe step, skin joints, file bytes.
3. Measure first-vs-last on every channel and start/end velocity on
   moving channels. Set `loopable` from that measurement, not from a
   guess. If first != last or end velocity != start velocity, it is
   not loopable.
4. Add one entry to `library.json` and one entry to the `CLIPS`
   array in `lab-animation-library.js`, with the source label
   (real / RETARGETED / AUTHORED) and the local file path.
5. If the character was in the no-clip list, remove them from it.
   Never keep a character in both lists.
6. Do not count pose CSVs, single-key poses, pose libraries,
   unskinned bob files, or unverified partial actions as clips.
