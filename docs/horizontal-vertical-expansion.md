# Horizontal + Vertical Expansion — pulled in and wired up 100% (2026-11-03)

Jay order 2026-11-03 ~09:34 CST. Plain words first: this takes everything
from the previous jobs (live minis, all menus, live menu idle, portraits,
animation library, textured/rigged/moving models, videos as animations) and
lands it, then builds ON TOP of it — sideways (more games in the same layers)
and downwards (deeper systems under each layer).

## 1. Previous jobs — landed in this push, not left staged

- Live Menu lab (`lab/lab-livemenu.js`): main menu as a live 3D viewport,
  not a still image. One live model, idle (breath 14–18/min, blink 3–6 s /
  150 ms, gaze, sway, weight shift), tap = poke reaction + jiggle lag/settle,
  drag = orbit, pinch = zoom, double-tap = frame, Play keeps the SAME model
  and blends the camera 0.25–0.5 s, no reload. **No purple ghost / CSS
  figure is shipped as select art.** No model file on disk = a plain
  "No model yet" text card, with NO figure of any kind.
- Animation Library (`lab/lab-animation-library.js` + `lab/lab-animlib.js`
  + `content/animation-library.json`): 10 clips counted, 18 characters
  listed, 7 still missing, 11 found-but-not-counted, 14 video pose sources
  (videos 1–14). Lae'zel 1 REAL clip. Kiriko 2 (1 RETARGETED spine-stretch
  + 1 AUTHORED idle). Adri, Astra, BuildABod, GoldenThumbs, Ann, Rahkasa,
  Wolf: 1 AUTHORED idle each. Jessy 2.0, Qhala, Daldri, Conduit and others:
  0 clips yet — listed as missing, not playable, not faked.
- Life systems (`lab/lab-life-systems.js` + `docs/life-systems-study.md`
  + `docs/fullbody-demos-report.md`): breath, idle sway/weight shift,
  blink/gaze, foot placement, expression spectrum with intensity 0–1 +
  decay/return to neutral, touch/poke lag + settle, sitting/lying/leaning,
  interaction poses with neutral labels only, consent given/paused/
  withdrawn/not set, stop/pause/resume always available. Adult mature
  directions are system numbers only in code (saturation, heat 37–40.5 °C,
  heart 72–100 bpm, breath 14–18/min, pelvic pulse, wetness roughness),
  no graphic detail in docs or code.
- Expansion Layers lab (`lab/lab-expansion.js`, "Expansion Layers"):
  the horizontal + vertical systems below as working controls.

## 2. Horizontal expansion — 5 NEW examples per layer

These are NEW beyond Fortnite / Sims 4 / Skyrim SE / GTA V / Koikatsu
and the earlier Top Five. What each does best, and what Physique Lab
takes from it (pattern only — behaviour rebuilt, files never copied,
never decrypted, never extracted, no leaked/ROM material):

### Menus / boot / live menu
1. Honkai: Star Rail — menu character, Idle 1 / Idle 2 you can pick,
   camera actions, expressions, hide-character / hide-UI photo controls.
   Taken: pickable idle + expression on the menu character.
2. Genshin Impact — character screen, idle + talent view on the same
   live model. Taken: one model, menu view and game view share it.
3. Street Fighter 6 — select idles, World Tour character on screen.
   Taken: select idle + pose, no reload into the match.
4. Tekken 8 — select + heat idles, replay. Taken: state-driven idle
   (heat / low health changes the idle).
5. VRChat / VRM — live avatar lobby, PhysBones secondary motion.
   Taken: avatar lobby pattern, spring-bone follow-through on hair/tail.

### Maker
1. Baldur's Gate 3 — origin -> face -> voice -> clear summary.
   Taken: order + summary card before confirm.
2. Cyberpunk 2077 — face / body / voice / background depth.
   Taken: background as a data preset, not a look slider.
3. Dragon's Dogma 2 — body proportions change speed/stamina.
   Taken: proportions affect numbers, not just looks.
4. inZOI — deep maker, city, jobs, relationships (example only,
   ownership not claimed). Taken: maker -> city -> job chain.
5. MetaHuman — 100+ face controls (pattern only). Taken: face as
   many small sliders, not one preset name.

### HUD
1. Apex Legends — segmented shield/health, ping, compatibility at a glance.
2. Elden Ring — minimal bars, delayed damage, boss bar with phase dots.
3. Spider-Man 2 — speed FOV, traversal HUD, photo mode.
4. God of War Ragnarök — large text, ~60 accessibility options, resume first.
5. Ghost of Tsushima — photo HUD toggle, wind/time controls.
Taken: segmented bars, damage trail ~0.5 s, low-health colour shift,
centre timer at 60 fps, HUD scale/opacity settings.

### Camera
1. God of War (2018) — over-shoulder follow, no cuts, damping, look-ahead.
2. Spider-Man 2 — traversal camera, speed FOV, photo mode.
3. Red Dead Redemption 2 — cinematic camera, photo mode.
4. Ghost of Tsushima — photo mode, wind/time, HUD toggle.
5. Blender orbit viewer — drag rotate, pinch zoom, pan, auto-fit.
Taken: target (head/chest bone) -> offset -> damping 0.5–2 s ->
collision pull-in -> look-at; photo mode = freeze, hide HUD, grid,
focal length, capture.

### Life-sim
1. Stardew Valley — day clock, energy, skills, gifts, farm/house, saves.
2. Animal Crossing — real-time clock, collection, house, island.
3. Tomodachi Life — personality, apartment, friendships, check-ins.
4. inZOI — city, jobs, relationships (example only).
5. Sims 4 — needs, moodlets, gallery (already in teardown, kept here
   as the reference the new four are measured against).
Taken: clock -> needs decay -> object advertises its fix -> utility
score picks highest need -> relationship tracks -> inventory -> house.

### Fight / moveset
1. Street Fighter 6 — Drive, training frame data.
2. Tekken 8 — 3D movement, heat, frame data, replay.
3. Guilty Gear Strive — rollback, tension, burst, training frame meter.
4. Super Smash Bros. Ultimate — stocks, percent, knockback.
5. Mortal Kombat 1 — meter, Kameo assists (pattern only).
Taken: input buffered ~5 frames -> startup + active + recovery ->
damage / knockback / hitstun -> advantage in frames -> combo if next
startup < remaining hitstun, all at 60 fps (1 frame = 16.7 ms).
Sample row in the lab is labelled sample, NOT a commercial move.

### Physics
1. BeamNG.drive — soft-body nodes/beams, deformation.
2. Unreal Chaos — cloth, destruction, ragdoll (pattern, Unreal lane).
3. Blender cloth / softbody / rigid — baked sims, own pipeline.
4. Rapier — MIT/Apache, already in the Lab.
5. Source / Garry's Mod ragdoll — poseable ragdolls, constraints (pattern).
Taken: fixed 60 Hz step, Verlet rope + XPBD (12 / 0.12 / 0.8) +
jiggle (60 / 1.4 / -9.8), joint limits, volume target.

### Animation
1. Mixamo — free clips, Adobe ID, FBX, retarget required.
2. Rokoko Studio — video mocap, clean-up, foot lock, retarget presets.
3. Move AI — phone / cloud mocap.
4. Unreal PoseSearch + Motion Warping — UE 5.8, pattern (see §3).
5. Blender NLA + Rigify — actions per clip, strips, blend, loop,
   bake to DEF bones only for phone.
Taken: fix units/axes (BVH often cm, scale 0.01) -> match rest pose
-> 21-job map -> rotations all bones, location root/hip only ->
bake -> clean foot slide/jitter -> loop check (first = last pose
AND velocity).

### Face
1. MetaHuman — 100+ controls (pattern only).
2. Live Link Face / ARKit-52 — 52 named blendshapes.
3. MediaPipe Face Landmarker — Apache 2.0, 478 points, 52 blendshapes.
4. puppetcam — MediaPipe -> avatar, local, CPU, no cloud.
5. GNM Studio / FaceCap — MIT avatar, 52 morph targets.
Taken: input (camera / audio / slider) -> blendshapes
(eyeLookUp, jawOpen, tongueOut, brow, cheek, mouth) -> intensity
0–1 per channel -> blink (3–6 s, ~150 ms) + gaze (target, saccades)
-> decay to neutral (0.5–2 s).

### Studio
1. Unreal Sequencer — cinematic timeline, cameras, lights, takes.
2. Blender Pose Library — one-frame pose assets, asset browser.
3. VRM Posing Desktop — poses, loops, props, backgrounds, export.
4. Koikatsu Studio — timeline, camera slots (pattern only).
5. Honey Select 2 Studio — pose, lights, render (pattern only).
Taken: pose (FK/IK, contact first) -> props (parent to bone) ->
camera (position, focal length, path) -> lights (key/fill/rim) ->
timeline (linear/smooth/stepped) -> capture. Pose first, camera
second, lights last; loops match start/end pose AND velocity.

### Save / collection
1. Stardew Valley — multiple saves, farm summary, backup.
2. Sims Gallery — households, lots, rooms.
3. Fortnite Locker — outfits, emotes, wraps, loadouts, favourites.
4. Elden Ring settings — display, audio, controls, HUD scale/opacity.
5. God of War Ragnarök accessibility — ~60 options, presets.
Taken: save = character + sliders + pose + settings + time,
versioned schema (`physique-lab.save/1`) -> list (name, date,
preview) -> load (validate, reject invalid) -> delete ->
collection (owned, favourites, filters, search). Save <200 ms.

## 3. Vertical expansion — deeper layers under each system

- Physics: cloth (pinned + free hem) · hair chains (strand springs,
  head collider) · fluids (volume, viscosity, flow) · soft tissue
  (XPBD volume target, pressure) · ragdoll (joint limits, balance,
  foot plant) · IK (two-bone + full-body, feet/hands on target).
- Face: lip sync (phoneme -> viseme, Rhubarb-style mapping, own
  data) · eye tracking (gaze target, saccades) · emotion (intensity
  0–1, decay) · ARKit-52 (MediaPipe, Apache 2.0) · FACS (action units
  as slider data).
- Animation: procedural locomotion (speed -> stride length, foot
  lift) · motion matching (PoseSearch pattern: query current pose +
  desired trajectory, pick nearest clip frame, short blend; needs a
  LARGE clip set — on thin data, state machine + warping wins, per
  Epic's own guidance) · blend trees (1-D speed, 2-D speed+direction,
  per-bone layers) · motion warping (warp root to target, then blend)
  · retarget (21-job map, as above).
- Life-sim: AI schedules (clock -> activity -> Smart Object -> use)
  · dialogue (Yarn-style nodes, choice -> flag -> relationship) ·
  relationships (-100 to +100, decay after grace) · needs (0–100,
  warn 25, critical 10) · house/town (lot record, catalogue).
- Studio: lighting (key/fill/rim) · post-processing (tone, vignette,
  depth of field — labels only in the phone lab) · capture (HUD
  hidden) · camera paths (keyframed position + focal length) ·
  timeline (linear/smooth/stepped).
- Menu: live menu (one live model, idle, tap = poke, Play keeps
  same model) · lobby idle (emotes on menu, same model into game,
  no reload) · photo mode (freeze, hide HUD, grid, capture) ·
  wardrobe (outfit coordinates, per-item colour/material) · locker
  (outfits, emotes, wraps, loadouts, favourites).

## 4. Softwares / projects / repos / tools — licence per item

PULLED (own code / open, wired into the labs above):
- Blender 5.2 (GPL) — authoring, measurement, Cycles renders, Rigify.
- Rigify (GPL, ships with Blender) — metarig -> DEF/ORG/MCH + IK/FK.
- Wiggle Bones 1.1.2 (GPL-3.0, Blender Extensions) — chosen jiggle
  bake route in Blender 5.2; original Wiggle 2 fails in 5.2
  (`Bone.select`); per-character bake still owed (proved on a
  5-bone test chain only).
- JiggleArmature (MIT) — jiggle bone tool, PBD-based, alternative
  to Wiggle Bones, pattern only (not bundled).
- Three.js (MIT) — viewer, OrbitControls pattern.
- Rapier (MIT/Apache) — physics already in the Lab.
- MediaPipe Pose + Face Landmarker (Apache 2.0) — pose tracking
  for videos, face blendshapes.
- OpenSim (Apache 2.0) — musculoskeletal pattern only, solver not
  bundled; example model 21 segments / 30 DoF / 324 actuators (cited,
  not a Physique Lab measurement).
- FEBio (source MIT from v2.9; binaries more restrictive,
  registration required) — finite-element soft-tissue pattern only,
  binary NOT downloaded or bundled.
- SOFA (LGPL v2.1) — real-time soft-body pattern only, not bundled.
- GIBBON (free/open) — segmentation/meshing/FEBio interface pattern.
- 3D Slicer (BSD-style) — segmentation pattern.
- Z-Anatomy (CC BY-SA 4.0) / BodyParts3D (CC BY-SA 2.1 Japan) /
  AnatomyTOOL (CC BY-SA) — measured anatomy anchors (see anatomy docs).
- Open Anatomy Atlas app (MIT app code) — layer-peeling pattern,
  rebuilt in the Anatomy Layers lab, app NOT copied.
- Visible Human Project (NLM, public domain since 2019) — reference
  only; 15 GB / 39 GB image sets NOT downloaded.
- HuBMAP / NIH Human Reference Atlas (CC BY 4.0) — female organ
  proxy LIST only; meshes NOT downloaded or measured.
- Mixamo (free, Adobe ID) — clips, retarget required, not downloaded
  in this job (sign-in is Jay's step, not bypassed).
- Unreal PoseSearch / Motion Warping / IK Rig + Retargeter
  (UE-Only, Unreal lane only) — pattern in the PWA, real use in UE.
- Maaack Godot Game Template (MIT) — menu shell pattern, no logos.
- gohud (MIT) — phone HUD/tab pattern.
- Godot 4 UI (MIT engine) — layout only, future Godot lane.

PATTERN ONLY (commercial, never copied, never decrypted, never
extracted, no purchase):
- Fortnite, Genshin Impact, Honkai: Star Rail, Street Fighter 6,
  Tekken 8, Baldur's Gate 3, Cyberpunk 2077, Elden Ring, Spider-Man 2,
  God of War, Red Dead Redemption 2, Ghost of Tsushima, Sims 4,
  Skyrim SE, GTA V, Koikatsu Party, Honey Select 2, Stardew Valley,
  Animal Crossing, Tomodachi Life, inZOI, MetaHuman, BeamNG.drive,
  Unreal Chaos (as a commercial engine feature — used via UE licence
  in the Unreal lane only), Mortal Kombat 1, Guilty Gear Strive,
  Smash Bros. Ultimate, VRChat, Apex Legends, Complete Anatomy /
  Visible Body, Primal Pictures.
- Paid Blender add-ons NOT bought and NOT claimed: Wobble
  (GPL-3.0, $20.30), L Wiggle ($12), SpringFX (paid), EXea Jiggle
  (Blender Extensions, paid tier) — listed as check-later, the free
  Wiggle Bones route is what is wired.

## 5. What remains not done (Muse-side workaround, no homework)

1. Per-character Wiggle bake on a real character — proved on a
   5-bone test chain only. Workaround: Lab Verlet/XPBD jiggle +
   AUTHORED lag/settle keyframes, labelled as such.
2. Six favorite model files (Qhala file, Daldri, Conduit, Melanie,
   Kasumi file, Chun-li Summer file) — no file on disk at last
   check, so no live mini, no portrait, no clip. Workaround: plain
   "No model yet" card, no figure, download queue one at a time.
3. Animation library gaps — 7 characters with 0 clips, 11
   found-but-not-counted, videos 15–58+ still in the video batch
   job, 6 videos 1–14 failed ("Cannot parse data") needing a
   user-uploaded file or live-browser download via the parent.
4. Live-browser tap video + real-phone test of the live menu and
   minis — generic subagents cannot operate a live browser.
   Workaround: syntax checks + JSON validation + headless captures
   already delivered by sibling jobs; parent delegates live check.
5. Deployed URL — no URL guessed. Cache is v34 at the new HEAD in
   this push; the deployed URL must be read back from the
   Cloudflare workflow run / dashboard by the parent.
6. No commercial game files/code/art, no decryption/extraction of
   protected files, no paid purchases, no CAPTCHA solver/bypass,
   no public repo for model files, no leaked/ROM material.
