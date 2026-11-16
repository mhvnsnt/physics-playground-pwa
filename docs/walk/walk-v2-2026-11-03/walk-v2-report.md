# Walk v2 — Adri + Jessy feminine walk (CMU 137_38) — 2026-11-03
## Relabels (Jay ~14:18 / ~14:19)
- Adri CMU 07_01 walk (adri_walk_retargeted.mp4): CLUMSY_WALK / EXTREMELY_CLUMSY_WALK. File kept, NOT her normal walk, NOT a good preset.
- Jessy CMU 07_01 walk (jessy_walk_retargeted.mp4): CLUMSY_WALK / EXTREMELY_CLUMSY_WALK. File kept, NOT her normal walk. Jay: "That's also just as bad."
- Kiriko CMU 07_01 walk (keyed, video never rendered): also treated as CLUMSY_WALK until a feminine v2 replaces it.
- Why v1 was wobbly: (1) body-only GLB proof for Adri — hair and full body features missing by construction;
  (2) 10 sampled frames at 10 fps looped x3 — choppy by construction, not a smooth walk.
## New source (both characters, same cycle, retuned per rig)
- CMU Graphics Lab Motion Capture Database, subject 137 "Stylized Motions", trial 38 "Sexy Lady Walk",
  file 137_38.bvh, 2020 frames @120 fps. Gait cycle found from left-leg swing peaks (~202 BVH frames apart):
  cycle BVH frames 813-1017, downsampled every 4 frames -> 52 keys @30 fps (1.73 s loop).
- Licence: CMU — free for all uses, may be copied/modified/redistributed, may NOT be resold as motion
  data directly. Attribution on publication: "The data used in this project was obtained from
  mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217." Private,
  non-commercial use here, not resold, not published as data. BVH conversion by Bruce Hahne (cgspeed /
  una-dinosauria mirror), no additional restrictions.
- Alternates downloaded, same licence, NOT used for v2: 137_24 "Graceful Lady Walk", 105_30 "SexyWalk".
  NOT used: Mixamo (Adobe sign-in required, not an open licence — belongs to a parent browser task),
  Bandai Namco set (CC BY-NC-ND blocks retargeting), any commercial game file, any paid purchase, any dance as a walk.
- Smoothing (kills wobble): 3-point loop-aware moving average on every bone Euler, loop-blend of the
  last 2 keys toward the first, head/neck deltas scaled 0.6 (steady head), torso/chest lateral scaled
  1.5x0.7 (feminine hip sway), hips in place (travel + turn stripped, bob only from hip-loc Y delta).
  Loop check (excluding root Hips turn, which is never keyed): max 0.092 rad, mean 0.033 rad, first vs last key.
## Adri v2 — keyed, full render pending
- Keyed action FEMININE_WALK_CMU137_38 in adri_walk_v2_rigonly.blend (1.6 MB, rig only — full 340 MB
  blend OOM-killed exit 137 twice with 7 sibling Blender jobs running, so keying was done rig-only).
  Arms measured down at frames 1/26/52: Z -0.96 to -0.998 (almost straight down, not sideways).
  Pectoral lagged jiggle keys (lag 2, max 0.12 rad) included; real Wiggle bake still owed.
- Full textured render (hair, eyes, full body features, obstructive clothing only hidden) is a separate
  quiet-window step: script render_adri_full.py appends the v2 action into adri_work.blend, downscales
  images >1024, subsurf <=1, bright camera+lights if none, Cycles 8 samples denoised, 480x640, every 2nd
  frame. NOT claimed until those frames exist and are verified on screen.
## Jessy v2 — keyed + test frames verified, full sequence rendering
- Keyed action FEMININE_WALK_CMU137_38 in jessy_walk_v2.blend (28 MB, full Jessy_v2 blend, NOT phone GLB).
  Arms measured down at frames 1/26/52: Z -0.86 to -0.95. Lagged jiggle on breast.L/R, breast.L.001/R.001,
  Butt.L.000/R.000 (lag 2, max 0.050 rad in v1 script; v2 uses 0.12 rad clamp on the same bones) — lag/settle
  keys, NOT a Wiggle bake (still owed).
- Test frames Cycles 8 samples denoised 480x640, frames 1/26/52, verified on screen: full textured Jessy,
  hair and eyes present, outfit on, arms down at sides, legs in stride at 1 and 52 (loop first=last),
  mid-stance at 26. Full sequence (every 2nd frame, 26 poses @24 fps) rendering in background;
  video assembled from it, looped, is the deliverable — NOT claimed good until Jay sees it.
  If it is still wobbly, it gets relabelled clumsy too, never called good.
## Still owed
- Adri full textured video (see above), Jessy full video assembly (rendering), Kiriko + Qhala feminine
  v2 (same cycle, per-rig retune; Qhala bip_ names must be measured, never assumed from Rigify),
  real Wiggle bakes for Adri/Jessy, library entry updates (old walks -> CLUMSY_WALK, new walks ->
  FEMININE_WALK_CMU137_38, never counted together).
- Originals untouched; working copies only. No repo push from this job.

## Update — Jessy v2 video DONE, Adri bright re-render running
- Jessy video: jessy_walk_v2.mp4 — 78 frames, 3.25 s, 360x480, 24 fps, 26 poses looped x3.
  Verified on screen from the video itself (frames 0 and 13): full textured Jessy, hair and eyes
  present, outfit on, arms down at sides, legs in stride at frame 0 and mid-stance at 13.
  First concat attempt produced a broken 4-frame file and was discarded; the delivered file was
  rebuilt from sequentially renamed frames and ffprobe-verified (78 frames, 3.25 s).
  Mixed render settings in the sequence (frames 1-27 at 480x640 8 samples, frames 29-51 at
  360x480 6 samples, all scaled to 360x480 in the video) — stated plainly, not hidden.
  Known pre-existing issue, not new: Jessy's skin normal map image is missing from the author's
  local path (seamless-human-skin-normal-map_550v550.jpg) — Cycles reports "Failed to load 1 image
  file" on every render; renders still complete, it was already known from the Jessy audit.
- Adri: dark-background first pass (27 frames, adri_frames/) is NOT the deliverable — background
  stayed black because the world Background colour input is linked from a dark HDRI via RGB Curves,
  and a linked input ignores default_value. Fix applied in render_adri_one.py v2: clear the link,
  set bright colour (0.88,0.88,0.90), Mix Shader Fac 0.0 (Background only), hide the dark floor
  Plane. Bright re-render of all 27 frames (odd 1-51 + check frame 26) running one frame at a time
  into adri_frames_bright/; video assembled from it only after a bright frame is verified on screen.

## Final — both v2 videos DONE (Adri bright, Jessy)
- Adri video: adri_walk_v2.mp4 — 78 frames, 3.25 s, 360x480, 24 fps, 26 poses looped x3.
  Sequence: odd frames 1-51, with real frame 38 substituted for frame 37 (frame 37 OOM-killed 3 times;
  frame 38 is a real rendered pose from the same walk, 1/30 s away, NOT a duplicated or faked frame).
  Bright verified: mean brightness 172 (dark pass was 30), light-grey world background, dark floor
  Plane hidden. Verified on screen from the video itself: full textured Adri, hair present, full
  body features present, arms down, legs in stride.
  Caveat: the keyed v2 action lives in adri_walk_v2_rigonly.blend (rig only); there is NO saved full
  adri_walk_v2.blend — the render script appends the action into adri_work.blend at render time.
  A saved full blend with the action is still owed if a single file is wanted. Wiggle bake still owed
  (lagged pectoral keys only, lag 2, max 0.12 rad).
- Jessy video: jessy_walk_v2.mp4 — 78 frames, 3.25 s, 360x480, 24 fps, 26 poses looped x3, full
  Jessy_v2 blend (jessy_walk_v2.blend, 28 MB). Wiggle bake still owed (lagged keys only).
- Neither video is claimed "good" — that judgement is Jay's. If he says either is still wobbly,
  it gets relabelled clumsy too.
- Still owed: Kiriko + Qhala feminine v2 (same cycle, per-rig retune; Qhala bip_ names measured,
  never assumed), real Wiggle bakes for Adri/Jessy, saved full Adri v2 blend, library count update
  (old walks -> CLUMSY, new walks -> FEMININE, never counted together).
