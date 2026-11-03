# Adult / Mature Scaling Research for Physique Lab — 2026-11-03

Plain words first: this is a research map, not a shopping list of files to copy.
It answers Jay's question from 2026-11-03 ~09:59 CST: what directions can
Physique Lab grow in — sideways (new layers) and downwards (deeper systems
under a layer) — into more simulation-style play: lifestyle, world, adult,
M-rated and NSFW, all in an adults-only, consensual framing, system numbers
only, no graphic detail in docs or code.

Rules kept throughout this research:
- Adults only. Every character in Physique Lab is an adult. Consent is a
  system state: given / paused / withdrawn / not set. Stop / pause / resume
  is always available. Nothing here is about non-consensual play.
- Pattern only for commercial games and closed programs. Behaviour is
  rebuilt in Physique Lab's own code. No commercial game file, code, art,
  or extracted asset is copied, decrypted, or claimed. No leaked or ROM
  material. No paid purchase is claimed.
- Open code is pulled only under its own licence, with credit. Closed
  programs are studied for what they do on screen, never lifted as files.
- Model files stay local / device-only. This doc is text only.

## What to call the not-open-source kind — Jay's terminology question

Jay asked, in his own words, what do you call projects that are not exactly
open source, not exactly software, not exactly a video game. Short answer:
name the KIND first, then the licence. A thing can be several kinds at once,
but do not lump everything as "software".

- **Open source** — the source code is public, and its licence allows you
  to read, change, and reuse it under that licence's terms. Example in this
  project: Blender, Three.js, Rapier.
- **Closed source / proprietary** — the source code is private. You only
  get the finished program. You may study what it does on screen, but you
  do not get its code. Most commercial games are this.
- **Binary / executable** — the finished program file itself, the thing
  you run: a `.exe` on Windows, an `.app` on macOS, an `.apk` on Android,
  an installer, a compiled library. A binary is not source code. A `.blend`
  file is not a binary in this sense — it is a project / data file that
  Blender opens. A `.glb` is a data file, not a program.
- **Freeware** — free to use, code closed. Free does not mean open.
- **Shareware / demo / trial** — a free slice, pay for the full thing.
- **Freemium** — the base is free, extras are paid. A demo with a locked
  roster is freemium in practice, even if the store calls it a demo.
- **Commercial** — sold, usually closed source, usually with a licence
  that limits copying and redistribution. Owning a copy does not transfer
  copy permission.
- **Modding API / SDK** — official tools a closed game gives you to extend
  it: an editor, a scripting hook, a file format, a plugin folder. The game
  stays closed, the extension point is public.
- **Plugin framework** — a loader that lets small add-ons run inside a
  bigger program without changing the program's own files. BepInEx is the
  classic Unity example. A plugin is an add-on; the framework is the loader.
- **Kinds, named per item in this doc:** game, software tool, website /
  service, repo (a code project, usually on GitHub), mod, plugin, asset
  pack, library / framework, engine, platform / social world, dataset.
  If an item is a game AND a platform (VRChat, Second Life), say both.

Horizontal = a NEW layer in Physique Lab. Vertical = a DEEPER system under
a layer Physique Lab already has. Each direction below names one, so Jay
can see at a glance whether it widens the game or deepens it.

## Lifestyle

1. **Daily needs + routine loop** — Horizontal, then vertical.
   Plain: hunger, energy, hygiene, fun, social, comfort, each 0–100, decay
   over the clock, fixed by using an object in the world. Example: Sims 4
   (game, commercial, closed, pattern only), inZOI (game, commercial,
   closed, pattern only), Paralives (game, commercial, closed, pattern
   only). Physique Lab already has needs 0–100, warn 25, critical 10 as
   own-design numbers. Vertical depth: mood from needs, sleep debt, meals
   that take time, a routine the player can queue and cancel.
   Pullable: pattern only for the commercial games; own code for the loop.
2. **Jobs, money, and bills** — Horizontal.
   Plain: a shift earns money, rent and bills take money, a shop spends it.
   Example: Sims careers, Stardew Valley farm income (game, commercial,
   closed, pattern only), inZOI active jobs (pattern only). Scales the
   life-sim layer into an economy. Vertical: skill-gated promotions,
   part-time vs full-time, self-employment (photo studio, dance studio).
   Pullable: pattern only.
3. **House, lot, and build mode** — Horizontal.
   Plain: pick a lot, place walls, furniture, and props on a grid, save the
   lot as a record. Example: Sims Build Mode, Paralives grid-less building
   (games, commercial, closed, pattern only), House Flipper 2 renovation
   (game, commercial, closed, pattern only). Physique Lab already has lot
   + catalogue as a spec. Vertical: room scores, comfort from objects,
   house fires / breakage as events, not as punishment.
   Pullable: pattern only; Kenney CC0 packs are pullable art (see §8).
4. **Care, pets, and dependents** — Vertical under life-sim.
   Plain: feed, clean, play, rest — a care bar that decays, a mood that
   rises when care is done. Example: Tamagotchi care loop, Sims pets
   (games / toy, commercial, closed, pattern only). For Physique Lab this
   is the same care system pointed at a second character, a pet, or a
   plant, not a new game. Pullable: pattern only.
5. **Calendar, seasons, and events** — Vertical under life-sim / world.
   Plain: a clock with pause / 1x / 2x / 3x, a calendar of festivals,
   birthdays, and seasons that change clothes and activities. Example:
   Stardew Valley seasons, Animal Crossing real-time clock (games,
   commercial, closed, pattern only). Pullable: pattern only.

## World

6. **Open town with shops, parks, and venues** — Horizontal.
   Plain: one town, walkable lots, enter a shop, a park, a club, a studio,
   each lot offering different objects and interactions. Example: Sims
   open neighbourhoods, Paralives open city with no loading screens,
   inZOI cities (games, commercial, closed, pattern only). Scales Physique
   Lab from one sandbox room to a small world. Vertical: districts with
   different architecture, transport (walk / bike / car), fast travel to
   discovered lots only. Pullable: pattern only.
7. **Quests, journals, and world map** — Horizontal.
   Plain: a staged quest list, a world map, fast travel to places already
   visited, a compass strip on the HUD. Example: Skyrim Special Edition
   (game, commercial, closed, pattern only — Jay owns it on Steam).
   Vertical: quest chains that unlock a new lot, a new outfit, or a new
   pose, never a locked main story. Pullable: pattern only.
8. **Party, group, and crowd play** — Horizontal.
   Plain: several characters in one room, each with their own needs and
   relationships, group activities (dance together, eat together, photo
   together). Example: House Party (game, commercial, closed, pattern
   only — custom stories are a modding API pattern), Sims group
   activities, VRChat worlds (platform, commercial, closed, pattern
   only). Vertical: group pose library, group emotes, a party host role.
   Pullable: pattern only for the games; own code for group poses.
9. **Minimap, GPS, and wanted / heat systems** — Vertical under world.
   Plain: a rotating minimap, a big map, a GPS route to a marker, and a
   heat meter that rises when you are seen doing something loud and cools
   down over time. Example: GTA V (game, commercial, closed, pattern
   only — story mode only, Online out of scope). For Physique Lab the
   heat meter is reused as a social-attention meter, not a police system.
   Pullable: pattern only.
10. **Vehicles and travel** — Vertical under world.
    Plain: walk, bike, car, boat — speed changes stride and camera, travel
    time costs clock time. Example: GTA V driving, Paralives bikes / cars,
    inZOI vehicles (games, commercial, closed, pattern only). Pullable:
    pattern only.

## Adult / Mature

11. **Relationship and romance simulation** — Horizontal.
    Plain: friendship and romance as separate tracks, −100 to +100, decay
    after a grace period, choices and gifts move them, a date is a timed
    activity with a score. Example: Sims relationships, Stardew Valley
    courtship, dating sims as a genre (games, commercial, closed, pattern
    only). Adults only, consent state always visible and changeable.
    Vertical: jealousy / rivalry as a track, anniversaries, a partner
    who remembers past choices (flags, not a script). Pullable: pattern
    only; Yarn-style dialogue nodes are open code (see §6).
12. **Maker + wardrobe + outfit coordinates** — Horizontal, already
    started, deepened here.
    Plain: one slider = one named morph 0–1, live preview, save an outfit
    as a coordinate (top + bottom + shoes + hair + accessories), swap
    outfits without reloading the character. Example: Koikatsu Party
    Maker, Honey Select 2 Maker (games, commercial, closed, pattern
    only), Sims Create-a-Sim (pattern only). Vertical: outfit favourites,
    outfit per activity (work / home / party / photo), wardrobe search.
    Pullable: pattern only for the games; own morph system for Physique
    Lab characters.
13. **Adult sandbox scene authoring** — Horizontal.
    Plain: place characters, props, and lights, pick poses and clips,
    set a camera path, save the scene, play it back. Example: Virt-A-Mate
    (game / software tool, commercial, closed, pattern only — VR-first
    sandbox, plugin community), Wild Life scene editor (game, commercial,
    closed, pattern only), Honey Select 2 Studio (game, commercial,
    closed, pattern only). This is the closest commercial cousin to
    Physique Lab's Studio, and the one to study hardest for camera,
    timeline, and pose workflow — without copying its files.
    Pullable: pattern only.
14. **VR presence and touch interaction** — Vertical under adult / studio.
    Plain: the character looks at you, tracks your gaze, reacts to a poke
    with lag and settle, hands can grab and move a prop. Example: VR
    Kanojo (game, commercial, closed, pattern only), Virt-A-Mate VR mode
    (pattern only), VRChat avatar interaction (platform, pattern only).
    On a phone this becomes tap / drag / pinch with the same rules:
    tap = poke, drag = orbit, pinch = zoom, double-tap = frame.
    Pullable: pattern only; WebXR (open web standard) is the pullable
    platform piece for a future VR lane.
15. **M-rated action and fight layer** — Horizontal.
    Plain: buffered input (~5 frames), startup + active + recovery, damage
    and knockback, advantage in frames, combo if the next startup is
    shorter than hitstun, 60 fps (1 frame = 16.7 ms). Example: Street
    Fighter 6, Tekken 8 (games, commercial, closed, pattern only).
    Physique Lab already has a labelled sample frame row, not a
    commercial move. Vertical: frame-data HUD, training mode with frame
    display, a fight-first flow after character select. Pullable: pattern
    only.
16. **Mature story, camp, and party systems** — Horizontal.
    Plain: a camp / hub where party members idle, you walk up and talk to
    them, a quest marker sends you out, a party collects over time.
    Example: Baldur's Gate 3 camp and Nautiloid tutorial (game,
    commercial, closed, pattern only), Elden Ring open world after a
    tutorial cave (pattern only). First goal after the tutorial: find a
    cure / collect a party — a goal, not a locked story. Pullable:
    pattern only.

## Studio / Maker

17. **Pose library and emote locker** — Vertical under studio.
    Plain: a searchable library of poses and emotes, each with a name, a
    character, a source label (REAL / RETARGETED / AUTHORED), frames,
    fps, bones, and a loop check (first = last pose AND velocity).
    Example: Koikatsu Studio pose library, Fortnite Locker (games,
    commercial, closed, pattern only), Blender Pose Library (software
    tool, open source, GPL — pullable). Vertical: pose favourites, recent
    poses, pose loadouts, two-character poses with contact frames first.
    Pullable: Blender Pose Library pattern + own code; commercial locker
    organisation as pattern only.
18. **Photo / video studio with timeline** — Vertical under studio.
    Plain: pose first, camera second, lights last; key / fill / rim lights,
    a timeline with linear / smooth / stepped interpolation, HUD hidden
    on capture, camera paths with focal length. Example: Koikatsu Studio,
    Honey Select 2 Studio, Unreal Sequencer (games / engine, commercial
    or UE-Only, pattern only in the phone app, real use in the Unreal
    lane only). Vertical: a director mode that records a clip from a
    timeline, not a screen recording. Pullable: pattern only in the
    phone app; Sequencer is real only in Unreal.
19. **Character cards and gallery sharing (private)** — Horizontal.
    Plain: a character is saved as numbers + asset IDs only (sliders,
    outfit, pose, face vector), never as a blob, with a version and a
    named missing-asset report if an asset is gone. Example: Koikatsu
    character cards (game, commercial, closed, pattern only), Sims
    Gallery (platform, commercial, closed, pattern only). In Physique
    Lab this stays private and device-only — no public gallery, no
    model file in a public repo. Pullable: pattern only.
20. **Prop, toy, and environment library** — Vertical under studio.
    Plain: every prop has an attach bone, a scale, and a physics kind
    (rigid, soft, cloth, fluid); every environment has a scale, lights,
    and a camera start. Example: Virt-A-Mate asset hub, Koikatsu Studio
    props (games / platforms, commercial, closed, pattern only), Kenney
    asset packs (asset packs, CC0 — pullable art, see §8). Vertical:
    prop favourites, prop sets per scene, environment presets (bedroom,
    studio, beach, club). Pullable: Kenney CC0 art; commercial prop
    libraries as pattern only.

## Physics / Animation

21. **Softbody, cloth, hair, and fluid layers** — Vertical under physics.
    Plain: cloth with a pinned edge and a free hem, hair as strand springs
    with a head collider, fluids as volume + viscosity + flow, soft
    tissue as an XPBD volume target with pressure. Physique Lab already
    has Verlet jiggle (60 / 1.4 / −9.8) and XPBD softbody (12 / 0.12 /
    0.8) as shared defaults. Example: BeamNG.drive softbody, Unreal Chaos
    cloth, Blender cloth / softbody (games / engine / tool, commercial
    or GPL, pattern only in the phone app, real use in Blender / Unreal
    lanes). Vertical: per-chain tuning with a preview, not a global
    slider that breaks every character. Pullable: Blender (GPL) and
    Rapier (MIT / Apache) as code; Chaos / BeamNG as pattern only.
22. **Motion matching and blend trees** — Vertical under animation.
    Plain: a query pose + trajectory picks the nearest clip and blends
    to it, or a 1-D / 2-D blend tree mixes walk / run / strafe by speed
    and direction. Example: Unreal PoseSearch + Motion Warping (engine,
    UE-Only, pattern only in the phone app), Mixamo clips (website /
    service, free with an Adobe ID, not open source — clips are pullable
    under Mixamo's terms, sign-in is Jay's step). On thin clip data, a
    state machine + warping beats motion matching — Epic's own guidance,
    kept here as a rule. Pullable: Mixamo clips under their terms;
    PoseSearch as pattern only.
23. **Mocap libraries and retargeting** — Vertical under animation.
    Plain: fix units / axes first (BVH in centimetres, scale 0.01), match
    rest pose, map by the 21-job bone map, copy rotations to all bones,
    location only to root / hip, bake to deform bones, clean foot slide
    and jitter, loop check first = last pose AND velocity. Sources:
    CMU Motion Capture Database conversions (dataset, free, CC0-style
    conversions — check the conversion's licence at pull time), Quaternius
    Universal Animation Library (asset pack, CC0 — pullable), Rokoko
    Studio retargeting (software tool, free tier, plugin open source on
    GitHub — pullable plugin, paid tiers not claimed). Pullable: CC0
    packs and the Rokoko plugin; commercial mocap packs as pattern only.
24. **Ragdoll, IK, and foot placement** — Vertical under physics /
    animation.
    Plain: joint limits, balance, foot plant on the ground, two-bone IK
    for arms and legs, full-body IK for reach. Example: Source / Garry's
    Mod ragdoll (engine, commercial, closed, pattern only), Blender IK
    (tool, GPL — pullable), Unreal IK Rig + Retargeter (engine, UE-Only,
    pattern only in the phone app). Vertical: a fall that lands on its
    feet, a sit that plants both feet, a lean that keeps balance.
    Pullable: Blender IK as code; Unreal IK Rig as pattern only.

## Face / Voice

25. **Face: ARKit-52, lip sync, and expression spectrum** — Vertical
    under face.
    Plain: 52 blendshape sliders 0–1, blink every 3–6 s (~150 ms close),
    gaze with saccades, emotion intensity 0–1 with decay back to neutral
    over 0.5–2 s, lip sync as phoneme-to-viseme mapping with own data.
    Sources: MediaPipe Face Landmarker (library, Apache 2.0 — pullable,
    478 points, 52 blendshapes), Live Link Face / ARKit-52 (platform /
    standard, Apple, pattern only), Rhubarb-style lip sync (tool, open
    source, MIT-style — check the repo licence at pull time).
    Pullable: MediaPipe and Rhubarb-style mapping as code; ARKit as a
    standard to match, not a file to copy.
26. **Voice and dialogue: Yarn-style nodes** — Horizontal.
    Plain: dialogue as nodes — a line, a choice, a flag, a relationship
    change — not as a wall of text. A choice sets a flag, the flag changes
    a later line and a relationship track. Example: Yarn Spinner
    (library / tool, open source — pullable, check the repo licence at
    pull time), Sims dialogue as pattern only (game, commercial, closed,
    pattern only). Vertical: voice lines as recorded clips attached to
    nodes, subtitles on / off, a dialogue history the player can re-read.
    Pullable: Yarn Spinner as code.
27. **Face tracking from the phone camera** — Vertical under face.
    Plain: the phone camera reads the player's face, the character mirrors
    blink, gaze, and smile through the same 52 sliders, with a clear
    on / off and a privacy note (on-device only, no video leaves the
    device). Sources: MediaPipe Face Landmarker (library, Apache 2.0 —
    pullable), puppetcam-style local CPU tracking (tool, open source —
    pullable, check the repo licence). Pullable: both as code, on-device
    only.

## Save / Collection

28. **Versioned saves and collection browser** — Vertical under save.
    Plain: a save = character + sliders + pose + settings + time,
    versioned, with a list / load / validate / delete flow, and a
    collection browser with filters (All / Favorites / Served /
    Device-only / Not yet downloaded), search, and recent items.
    Example: Stardew Valley saves, Sims Gallery, Fortnite Locker (games
    / platforms, commercial, closed, pattern only). Physique Lab already
    uses `physique-lab.save/1` and a save time under 200 ms as a target.
    Vertical: save a pose, a face, a scene, and a character separately —
    never as one blob — so one missing asset does not kill the rest.
    Pullable: pattern only.
29. **Achievements, milestones, and first-goal flow** — Vertical under
    save / game start.
    Plain: a first sandbox goal you can finish in minutes (move, poke,
    jiggle, camera, save a pose), then free play, with milestones for
    first pose saved, first scene saved, first character collected.
    Example: Elden Ring first unlocks, Skyrim first quest step (games,
    commercial, closed, pattern only). Pullable: pattern only.

## Platform / Modding

30. **Plugin framework for Physique Lab (own)** — Horizontal.
    Plain: a loader that scans a mods folder, loads a plugin's manifest
    (name, version, what it adds: a pose, a prop, a lab, a slider), and
    reports a missing asset by name instead of crashing. Example:
    BepInEx (framework, open source — pullable, check the repo licence
    at pull time), KKAPI / HS2API (frameworks, open source community
    projects — pullable, check licences), MelonLoader (framework, open
    source — pullable). Physique Lab's version is own code, not a copy
    of any of these, and it loads only Physique Lab's own plugins.
    Pullable: the pattern and, where the licence allows, the loader
    concept — not the commercial games these frameworks patch.
31. **Avatar platforms and VRM** — Horizontal.
    Plain: VRM is a glTF-based avatar format with a humanoid bone map,
    expressions, and first-person settings, made for social VR. A VRM
    avatar can move between VRM apps without re-rigging. Example: VRChat
    (platform, commercial, closed, pattern only), VRM / UniVRM (format /
    library, open source — pullable, check the repo licence), VRoid
    Studio (software tool, free, closed — pattern only for its maker
    flow). Vertical: import a VRM avatar into Physique Lab's viewer as a
    second avatar kind, with the same 21-job map. Pullable: VRM format
    and UniVRM library as code; VRChat as pattern only.
32. **Social worlds and user-generated worlds** — Horizontal.
    Plain: a world is a place with objects, lights, and rules, made by
    users, visited by others, with events (raves, shows, dates, weddings)
    as the content. Example: Second Life (platform, commercial, closed,
    pattern only), VRChat worlds (platform, pattern only). For Physique
    Lab this is private-world only: your worlds, your characters, no
    public server, no public gallery. Pullable: pattern only.

## Sites, softwares, repos, and projects to study next

Study order, not a purchase order. Check each licence on its own page or
repo before pulling anything. Commercial items below are pattern only.

- Blender (software tool, open source, GPL) — rigging, Rigify, pose
  library, cloth / softbody, Sequencer-style timeline. Already in use.
- Three.js (library, MIT) — phone viewer, GLB loading, orbit controls.
  Already in use.
- Rapier (library, MIT / Apache) — physics engine for the phone app.
  Already in use.
- MediaPipe Pose / Face Landmarker (library, Apache 2.0) — pose tracking
  for video mocap, face tracking for expressions. Already in use.
- Yarn Spinner (library / tool, open source) — dialogue nodes. Study
  next for direction 26.
- BepInEx (framework, open source) — plugin loader pattern for
  direction 30. Study the loader, not the games it patches.
- UniVRM / VRM (format + library, open source) — avatar interchange
  for direction 31.
- Rokoko Studio plugin for Blender (plugin, open source) — retargeting
  for direction 23.
- Quaternius Universal Animation Library (asset pack, CC0) — clips
  for direction 23. Pullable art, no licence line needed, credit kept.
- Kenney asset packs (asset packs, CC0) — UI art and props for
  directions 3 and 20. Pullable art, donation-page route, never claimed
  before the PNGs are actually obtained.
- CMU Motion Capture Database conversions (dataset, free) — mocap
  for direction 23. Check the conversion's licence at pull time.
- Mixamo (website / service, free with an Adobe ID, not open source) —
  clips for direction 22. Sign-in is Jay's step, not bypassed.
- SmutBase (website / service, adult-only, creators pick a licence per
  project, free downloads) — model and pose source for Physique Lab
  characters. One file at a time, never parallel, private use only,
  model files never into a public repo.
- Sketchfab (website / service, licences vary per model, filter by CC)
  — model source, NSFW-filtered thick search only, per the standing
  rule. Check each model's licence at download time.
- House Party custom stories (game + modding API pattern, commercial,
  closed) — study the story-script structure for direction 8, never
  copy a story file.
- inZOI, Paralives, Tiny Life (games, commercial, closed) — study the
  life-sim loop for directions 1–6, pattern only.
- Virt-A-Mate, Wild Life, Honey Select 2, Koikatsu Party (games,
  commercial, closed) — study studio, maker, and sandbox flow for
  directions 12–14, pattern only, no files copied.

## What is NOT in this research

- No commercial game file, code, art, or extracted asset is listed as
  pullable. Commercial items are marked pattern only in every entry.
- No leaked, ROM, or decrypted material. No paid purchase is claimed or
  recommended without a separate approval.
- No graphic detail. Adult directions are system numbers, labels, and
  workflows only: consent state, relationship tracks, intensity 0–1 with
  decay, saturation / heat / heart / breath numbers already in the
  life-systems study, pose and clip labels.
- No new model is claimed as downloaded by this doc. Downloads are a
  separate queue, one file at a time, with sizes verified on disk.

## What remains not done (Muse-side, no homework list)

1. None of the 32 directions is wired by this doc alone. This doc is the
   map. Wiring is the next job per direction, in the order Jay picks,
   with screenshots / video in chat as each system finishes.
2. Licences marked "check at pull time" must be re-checked on the
   source page or repo at the moment of pulling, not copied from this
   doc's summary.
3. No live-browser or real-phone check is claimed for this doc. It is
   text only, so no served-file change and no cache bump are needed.
