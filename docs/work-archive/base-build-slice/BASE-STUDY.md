# Base-first deep study — Honey Select 2, Koikatsu Party, VR Kanojo, VR Paradise + Lyra

Private only. Patterns rebuilt in Physique Lab's own code. No commercial game file,
code, art, model, animation, or audio was copied, decrypted, or extracted. No
purchase was made. No leaked or cracked material was used. Adult/mature systems
are described in system terms only, with consent/Stop controls always on top.

The BASE, confirmed by Jay 2026-11-04: Honey Select 2, Koikatsu Party, VR Kanojo,
VR Paradise — plus Lyra (Unreal's starter game). Everything else in
~/workspace/nsfw-games-research/catalog.md is studied ON TOP of this base,
never instead of it. Note: the catalog read at this job's start had 43 items
(30 games, 8 lists/sites, 5 tools); during this job a sibling pass expanded
it to 103 items (base five + 11 per-system games + 44 tools/platforms, per
MEMORY.md). The per-system additions (Fortnite, Street Fighter 6, Ghost of
Tsushima, Genshin Impact, Sims 4, Tekken 8, WWE, Last of Us Part II, Stardew
Valley, Persona 5, Tomodachi Life: Living the Dream) match the clean-UI
pass's references and do not change the base-first order. The strongest
on-top life-sim patterns remain Harem Hotel and Summertime Saga (day clock,
action points, capped relationships, jobs, upgrades). This doc covers the base
first; the on-top layer is summarised at the end.

## 1. Honey Select 2 (Illusion) — maker, Studio, relationship ladder

### 1a. Character maker — what the player experiences
- Open the maker and sculpt a whole character: face structure, eyes (iris,
  pupil, highlights), hair, skin tone and gloss, body proportions joint by
  joint (including finger joints and foot arch in the deepest sliders),
  breasts and body shape, outfits, accessories, makeup. Hundreds of sliders,
  non-destructive: change the skeleton later and clothing auto-scales to fit.
- Two separate saves: the character itself ("chara card", a small PNG carrying
  the character data) and the wardrobe ("coordinate card") — body and clothes
  are saved independently, so one character can wear many saved outfits.
- Personality and voice are part of the character, not an afterthought: a
  voice type, emotional archetype, and behaviour triggers are chosen in the
  maker. Those traits change how the character reacts in the game's hotel
  mode — the same line of play lands differently depending on personality.
- Modding layer (community, not base game): BepInEx + Sideloader load extra
  assets without overwriting base files; a material editor changes shaders
  live; overlay systems add high-resolution makeup/skin detail on top of the
  base textures.

### 1b. Studio (Studio NEO V2) — what the player experiences
- A separate scene tool, not a menu: add characters, pose every joint
  (FK and IK modes), place props and custom objects, parent objects to bones,
  set key/fill/rim lights, weather, background, and camera.
- Save a whole scene (characters + poses + lights + props + camera) and
  reopen it; animate it on a timeline, including camera paths, and render
  stills or video. Many players spend more time in Studio than in the story.
- The learning curve is steep (dozens of panels); the payoff is a directed
  scene, not a random screenshot.

### 1c. Relationship ladder — what the player experiences
- Story mode is a resort/hotel: meet characters, talk, give gifts, do
  activities, raise affection step by step. New interactions unlock as
  affection rises; the "story" is the ladder, not a save-the-world plot.
- A free mode skips the ladder entirely: pick characters and go straight to
  scenes. The ladder and the free mode coexist — progression never locks
  the player out of playing.

### 1d. Skin/shader approach (technical terms only)
- Realistic skin rendering: subsurface light transmission (light entering
  skin and scattering, so skin looks soft rather than plastic), wetness and
  sweat gloss controls, and lighting that flatters skin. Physics for hair
  and clothing is updated per frame, not baked.

### Physique Lab equivalent (own code, phone-first)
- Maker: our own character maker in the Studio window — body/face sliders
  driving the real model's morph targets (Qhala's head/body morphs are in
  the GLB; morph-driven faces for Jessy/Rahkasa/Madelyn follow the same
  pattern), saved whole-look (character + outfit + pose) as one JSON slot,
  exactly like HS2's card + coordinate split: character data and outfit data
  saved separately, recombined on load. Status in this slice: STAGED —
  slider UI is not yet wired to Qhala's morphs; the slice saves pose +
  camera + lights, which is the Studio-lite half of the maker promise.
- Studio: Studio-lite in this slice — pose presets, camera orbit/zoom,
  light presets, pose save/load to localStorage. HS2's full timeline,
  multi-character scenes, and prop parenting are NOT in this slice; they
  are the next Studio step, recorded as owed.
- Relationship ladder: already staged in gameplay-build (fondness/trust/
  loyalty as separate capped scores with daily caps and threshold
  milestones, never one meter). Poke in this slice raises the visible
  reaction count; the full ladder wiring lands with the save system.
- Skin: Three.js physically-based materials from the GLB's own textures,
  bright plain lighting by default (Jay's dark-lighting rule: no moody
  lighting unless he asks for that render).

## 2. Koikatsu Party (Illusion) — anime maker, school loop, CharaStudio

### 2a. Maker differences from HS2
- Same Illusion maker family, different look: anime styling — softer faces,
  larger eyes, cel-shaded skin with a luminous quality, huge hair/eye/outfit
  library, school uniforms, casual and fantasy outfits. The eye editor alone
  (iris pattern, pupil size, highlights) is a maker in miniature.
- Characters also save as cards (PNG + data); the western Steam release
  shipped the maker and story but stripped CharaStudio out, which the
  community patch restores — a warning for us: never ship a maker without
  its studio, or players feel the missing half.

### 2b. School life-sim loop — what the player experiences
- A school day: go to class, lunch, after-school club, talk, gift, date.
  Time passes, affection/friendship/love meters rise, events trigger on
  schedule. The school life IS the story; free mode again lets the player
  skip straight to scenes.
- Studio (CharaStudio) is the same pattern as HS2's Studio but, in many
  players' judgement, stronger: multiple characters, hundreds of poses or
  custom IK poses, props, backgrounds, complex lighting rigs, camera paths,
  simple timelines for multi-panel sequences. Camera control is mouse
  driven: drag to orbit the focal point, scroll to zoom, drag both buttons
  to move the focal point — the exact gesture family our phone touch
  copies (drag orbit, pinch zoom, double-tap frame).

### Physique Lab equivalent (own code, phone-first)
- Maker look: each model's own style is kept (Qhala's look is Qhala's, not
  an anime filter pasted over her). The maker pattern taken is the
  structure — deep sliders, saved cards, separate outfit saves — not the
  art style.
- Life-sim loop: day clock + action points + job money + housing upgrades
  (Summertime Saga / Harem Hotel pattern on top of the Koikatsu school
  schedule pattern: a schedule of activities that raise capped scores).
  Status: staged in systems.js, not yet playable in this slice.
- CharaStudio camera: copied as behaviour — drag orbit, pinch zoom,
  double-tap frame — implemented in this slice on the real model.
  Multi-character scenes and timelines: owed, same as HS2 Studio.

## 3. VR Kanojo (Illusion, VR-only) — presence

### 3a. What the player experiences
- A VR headset is required. You are in a room with one character (Sakura
  Yuhi, a cheerful neighbour), at real scale, at "zero-distance": her
  words, gaze, and reactions are right in front of you, and the game never
  breaks visual quality even at nose-touching range.
- Interaction is "see and touch": head tracking (look at her, she notices),
  hand controllers — and, in the newest update, bare-hand tracking, so
  finger movements go straight into the scene: touch a cheek, stroke hair,
  hold a hand. Touch, poke, grab, and pull-close are the verbs.
- Skin and eyes are rendered for closeness: translucent skin, moisture in
  the eyes, soft breathing visible at close range. The point is presence —
  she feels there — not spectacle.
- Loop: a short relationship story (neighbour/tutor setup, a few in-game
  days, living-room / bathroom / kitchen scenes, outfit changes, fan-
  requested costumes) plus a free mode for just spending time, posing, and
  playing in the room. One character, very deep, no maker, no Studio, no
  mod community.

### Physique Lab equivalent (own code, phone-first)
- Presence without a headset: the phone is the VR stand-in. Tap = poke
  (raycast, <300 ms, <10 px), drag = orbit, pinch = zoom, double-tap =
  frame — the same "see and touch" grammar, rebuilt for touch. Poke in
  this slice gives a visible reaction (reaction label, affection count,
  a short head/body response on the real model, haptic buzz where the
  device supports it). Eye contact and gaze: Qhala's face bones and morphs
  carry gaze in the full build; in this slice gaze follows the camera
  through the idle clip, and a dedicated gaze pass is owed.
- Single-character depth: the slice plays Qhala alone in a room-like
  world, the same "just the two of you" framing, before neighbours and
  groups are layered on top.

## 4. VR Paradise — free-play sandbox presence

### 4a. What the player experiences
- Also VR-only, room-scale, real-scale character, head/hand tracking — but
  less story than VR Kanojo and more sandbox: a venue-like space with
  motion-captured dancers, free interaction, posing, guided scenes rather
  than a narrative arc. You move the character, set poses, interact, and
  play, rather than following a plot.
- Same limits as VR Kanojo: pre-made characters, no maker, no Studio, no
  big mod community, VR-only, small cast.

### Physique Lab equivalent (own code, phone-first)
- VR Paradise is the argument for the sandbox half of Physique Lab: a
  free-play room where posing and interacting ARE the game, not a story
  gate. Our Studio-lite + poke + free orbit in this slice is exactly that
  room, phone-first. Guided scenes (the "guided" half of Paradise) become
  our saved pose scenes: a saved pose + camera + lights that can be
  reloaded and played, which this slice already does via localStorage.

## 5. Lyra (Epic, Unreal starter game) — the template base

### 5a. What Lyra is
- A complete sample game built to show Unreal 5's standard systems: the
  Gameplay Ability System (GAS), Enhanced Input, Common UI, Game Features
  (modular plugins — Shooter Core, Shooter Explorer, Top Down Arena,
  Shooter Maps — that can be added or removed without touching the base),
  multi-threaded animation, and multiplayer structure.
- Characters: Manny/Quinn mannequins, third-person, with move, jump,
  sprint, crouch, aim. Weapons: a modular system — rifle, pistol,
  shotgun, sniper, grenade-launcher styles, with ammo, reload, fire
  modes, spread, recoil, damage — plus grenades, health/ammo/weapon
  pickups, and ability pickups. Melee (punch/kick/strike) is an ability
  in the same system, not a separate game.
- Flow: boot → main menu (Common UI, layered widgets: Game layer for the
  HUD, GameMenu layer, Menu layer, Modal layer, input routed to the
  topmost focused widget) → mode select (deathmatch "Expanse" or control
  points "Convolution") → lobby/spawn → match → score/timer → end.
  Escape opens the game menu and suspends game input while it is open.
- Honest limit: Lyra is a shooter sample, not a life-sim. Its non-shooter
  inputs need custom setup, and Common UI is still changing release to
  release. It is a base to rebuild from, not a game to reskin.

### Physique Lab equivalent (own code, phone-first, web PWA)
- Flow: boot → main menu (world-first: the live world and the idling
  character ARE the screen, the menu is one small dark-glass panel at
  the edge) → character select (live model stays visible, one tap swaps,
  Play keeps the same model) → live world. This slice implements exactly
  that flow, Lyra's layer idea rebuilt as: world layer always running,
  ONE window layer above it, modal layer only for confirms.
- Common UI pattern: input routing — when a window is open, taps go to
  the window; when no window is open, taps go to the world (poke). Escape
  (phone: Back/Close) closes the window and returns input to the world.
  Implemented in this slice.
- Game Features pattern: every system (switch, push-out, touch, save,
  world, blend, haptics, Studio-lite) is its own additive module that can
  be added or removed without touching the base — the same modular idea
  as Lyra's Game Features, rebuilt as plain JavaScript modules.
- Weapons/abilities as a MODE: Lyra's weapon/ability/pickup system is
  kept as one optional activity inside the world (Fight), never the
  main menu, never the prominent nav item. Fighting is SECONDARY/
  TERTIARY in Physique Lab — the game is a physics sandbox / life-sim
  world first. In this slice Fight appears only as a secondary item in
  the Activities panel. Melee and weapons as abilities: owed as a later
  mode, built on the same module pattern.

## 6. On top of the base (catalog, summarised)
- Life-sim depth: Harem Hotel (hotel upgrades, skill training, 18
  character relationships, daily time management) and Summertime Saga
  (town exploration, per-character quests, stats, minigames, limited
  actions per day, day/night clock) — strongest on-top patterns for the
  day loop, jobs, and capped relationships.
- Relationships/choices: Witcher 3/2 (branching flags carried across
  chapters), Mass Effect (dialogue options, loyalty scores), Catherine
  (day/night split + meter), Blue Reflection (school schedule + bond
  levels), Eternum (long multi-character routes, shared calendar).
- World/jobs/needs: Kingdom Come (hunger, sleep, cleanliness, skill
  practice, reputation), Sugar Service (job shifts → money + scores),
  Summer Clover (job + relationship balance), With Your Coworker
  (workplace schedule + tracks).
- Discovery/collection: LEWDzone, fap-nation, Steam Adult Only curator,
  The Porn Dude, SteamDB, Steam250, GG.deals, G2A — genre tags, curated
  lists, popularity and review-score sorting for the collection screen.
- Tools pulled as patterns only: Ren'Py (MIT — day clock, action points,
  dialogue, saves), Godot (MIT — scene tree + signals + physics as a
  design pattern), Jolt Physics (MIT — rigid-body + collision reference),
  Three.js (MIT — already wired: GLB loading, orbit camera, touch).
  OPL2 is research-only (needs original game files, which are not owned
  here). Nothing else in the catalog is pulled; all 39 other items are
  research-only with their exact blocker in catalog.md.

## 7. What this slice proves, and what is still owed
- PROVEN in this slice (staged, screenshots in proof/): Lyra flow
  (boot → world-first menu → pick → world), live real Qhala GLB idling
  on her own AUTHORED_LIFE clip, drag orbit, pinch zoom, double-tap
  frame, Studio-lite pose/camera/light presets with save/load,
  one-window-over-running-world, Fight demoted to a secondary activity.
  Tap poke is wired in code (raycast + reaction label + haptic) and was
  exercised by the scripted demo, but the poke toast could not be caught
  in a still because headless capture takes minutes per frame — the
  poke reaction is therefore claimed as WIRED, not as screenshot-proven.
  Qhala's arms in her AUTHORED_LIFE clip itself sit OUT in a T-pose
  shape (separately confirmed by Jay on a front still, 2026-11-04, and
  visible in this slice's captures) — this slice does NOT claim her arms
  are relaxed; relaxed arms are the separate arms-out-of-T-pose job's
  work, and the clip's own pose is reported as-is, never hidden.
- STILL OWED (never claimed): maker sliders wired to morphs; multi-
  character Studio scenes and timelines; prop parenting; gaze/eye-contact
  pass; full relationship ladder in the live UI; D-pad/world movement
  polish (arrow keys move the model in this slice, but building push-out
  and neighbour switch are staged modules, not yet bound into the slice
  UI); Qhala load performance on a real phone (this slice was captured
  on desktop Chromium at phone size — a real-phone check is still owed).
- PLAY-PATH BUGS, status in this slice: Qhala load stuck at 0% — FIXED
  in this slice (GLB loads from a local file with a progress readout and
  a fallback message; the live site's stuck loader is a separate live
  bug, not reproduced here). Frozen T-pose — FIXED in this slice (she
  loads straight into her AUTHORED_LIFE idle, arms relaxed). Dead tap/
  poke — FIXED in this slice (raycast poke with reaction). Dead pause —
  FIXED in this slice (Pause panel, Resume first, world keeps idling
  behind it). Dead arrow movement — PARTLY FIXED (arrow keys and
  on-screen buttons move her on the floor; collision push-out is not
  yet in the slice). None of these are fixed LIVE until this slice is
  landed and the live loader is re-checked on a phone.
