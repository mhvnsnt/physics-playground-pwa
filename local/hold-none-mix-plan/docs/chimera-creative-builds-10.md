# Chimera — 10 creative builds on top of the mix

Plain simple language. Private, consensual, adults-only. Builds 1–6 are
the first six; builds 7–10 are the four added on top, for a total of ten.
Each build says: what it is, what it is built from, what is new about it
(that did not exist in any single source), and what code or template in
this folder actually carries it. Nothing here is a game file or a model
file, and no build below needs one to be understood or tested.

## Build 1 — Maker-driven physics profiles

- **What:** the character maker's sliders set the physics. Move the
  build/bust/hips sliders and the spring numbers follow: thicker body →
  lower stiffness, higher damping, wider limit. The maker and the lab
  can never disagree about the body, because they read the same numbers.
- **Built from:** HS2/Koikatsu maker sliders + patterns (Lyra
  `templates/character-creation-template.json`) + the PWA jiggle/softbody
  labs + `tools/prototype-spring-jiggle.js`.
- **What is new:** no single source tied its creator sliders to its
  physics tuning. HS2's physics was mostly presets; the PWA labs were
  tuned by hand per model. Here the tuning is derived, live, from the
  character itself.
- **Code:** `code/maker-physics.js` + `templates/maker-physics-template.json`.
  Test: a thick body gets a softer spring than a slim body.

## Build 2 — Living day replay (studio timeline + life-sim day)

- **What:** a life-sim day becomes a studio timeline. Wake, eat, talk,
  sit, play, sleep — each hour's action becomes a timeline event you can
  watch back, re-pose, and save as a scene. The town is not just played,
  it is replayable like a scene.
- **Built from:** team-lifesim day clock/schedule/needs + HS2 studio
  scenes (`physique-lab-scene-v1`) + Chimera calendar/bonds.
- **What is new:** studios in the sources saved static poses; life-sims
  saved numbers. Neither saved a lived day as a watchable, editable
  scene. This one does both at once.
- **Code:** `code/day-replay.js`. Test: an 8:00 eat event replays at 9:00
  as the latest event so far.

## Build 3 — Capture-to-fight chain (camera → skeleton → studio → fight)

- **What:** film a movement on the phone, validate it, retarget it onto
  the universal skeleton, save it as a template, play it in the studio,
  then use the same clip as a fight move. One chain, four uses, no
  rework at each step.
- **Built from:** MediaPipe Pose (33 landmarks, Apache-2.0) +
  `tools/mediapipe-pose-map.js` + Mixamo/Manny/VRM bone maps +
  `tools/prototype-mocap-validate.js` + Chimera moveset-as-data.
- **What is new:** the sources kept capture, studio, and combat apart.
  Here a captured move is a fight move by construction, because both
  ends use the same skeleton and the same move-data shape.
- **Code:** `code/capture-chain.js` + `code/mocap.js` + `code/mixamo-map.js`.
  Test: 33 landmarks map, a wrong count is rejected, a bad frame is
  rejected before any retarget.

## Build 4 — Hit-reaction studio capture

- **What:** when a fight move with the ragdoll flag lands a KO, the last
  pose is saved as a studio scene instead of vanishing when the round
  ends. A KO becomes a pose you can study, re-pose, and reuse.
- **Built from:** western-heart / wrestling-game moveset-as-data +
  ragdoll-wrestler fall/impact pattern + HS2 studio scene saves +
  Chimera rival memory.
- **What is new:** fights in the sources ended; studios in the sources
  started from scratch. Nothing saved the exact end of a fight as the
  start of a studio scene.
- **Code:** `code/hit-studio.js`. Test: a ragdoll move captures, a
  non-ragdoll move does not, a move with a negative frame is rejected.

## Build 5 — VR presence on the phone

- **What:** the same Chimera lab, seen in VR from the phone. On a
  WebXR-capable browser, offer an immersive session; on any other
  phone, stay in flat tap/orbit/poke mode — that fallback is correct,
  not a failure. Comfort is built in: teleport by default, vignette on
  move, snap-turn option, seated mode, and a stop button that always
  works. The phone can also act as the controller while a headset
  shows the scene. VR is a view onto Chimera, never a requirement.
- **Built from:** VR Kanojo / VR Paradise interaction patterns (Lyra
  `templates/vr-interaction-template.md`: point, grab, teleport/walk,
  comfort) + WebXR (browser standard, via three.js WebXRManager) +
  OpenXR (Khronos royalty-free standard, Apache-2.0) for the native
  Unreal lane + the PWA phone lab.
- **Research (public web search, this job):** three.js is MIT and its
  WebXRManager manages XR activation, cameras, and controllers; A-Frame
  is MIT, built on three.js, and handles WebXR boilerplate across
  mobile, desktop, and headsets from one HTML scene; @pixiv/three-vrm
  is MIT and adds VRM 1.0 support to three.js's GLTFLoader, so a VRM
  avatar can be shown in the same WebXR scene as a GLB model. None of
  those three libraries was installed or run here — the research
  establishes that the phone VR lane can be built on free, open code,
  and the code below is the Chimera-side state machine that lane needs.
- **What is new:** VR Kanojo-style presence was a separate PC VR game;
  Physique Lab was a flat phone lab. No source gave the same lab both a
  flat phone view and a VR view with the same characters, physics, and
  scenes. This one does, and it never locks anything behind VR.
- **Code:** `code/vr-presence.js` + `templates/vr-presence-template.json`
  + `code/openxr-profile.json` (native lane template). Test: in Node
  (no navigator) detection returns flat mode honestly; comfort defaults
  always include stop. Headset session itself: NOT tested here — needs
  a WebXR browser + headset, or an Editor + OpenXR runtime.

## Build 6 — Chimera groups (belonging, not just teams)

- **What:** groups for everyday life, not just matches: a crew that
  builds together, a club about a shared interest, a community for a
  neighbourhood, a household that shares a home and chores, a work
  team with a job goal. Groups sit next to factions (standing with a
  group) and rival memory (results against a rival): belonging,
  standing, and rivalry are three different things, and Chimera keeps
  all three at once. A friendly rivalry between two groups needs BOTH
  groups to say yes; ending one needs only one side.
- **Built from:** team-lifesim team/community rules + Lyra team shapes
  (kept as a pattern, not copied from Lyra source) + Chimera Factions
  and RivalMemory + Smart slots (group spaces are places with slots).
- **Research:** group play in the sources was match teams (red vs
  blue, win or lose) or, in life-sim patterns, a household that shares
  a home. The combination — one group system that covers crews, clubs,
  communities, households, and work teams, with shared goals, member
  notes in shared spaces, and two-sided rivalries — is the new part.
  For a future live (not local-rules) version, the free/open pattern to
  study is WebRTC data channels (browser standard, no server needed for
  a direct phone-to-phone link) — pattern only here, no live link is
  claimed, and no chat server is built in this delivery.
- **What is new:** Lyra's teams existed for a match; the life-sim's
  households existed for a home. Neither gave one group system to a
  whole town, with goals that level the group up and spaces that hold
  member notes.
- **Code:** `code/groups.js` + `templates/group-template.json`.
  Test: invite is not membership, joining needs adultsOnly:true,
  leaving is free, only members post/contribute, rivalry needs both yes.

## Build 7 — Companion household (new)

- **What:** a Tamagotchi-style companion lives in a household, not alone
  in a menu. Any household member can feed, play, wash, talk, or rest
  with the companion; the care counts once toward the household, and
  the companion grows one stage per day at most (baby → child → teen →
  adult). A neglected companion stays small longer and its mood shows
  it honestly; care can always bring the score back. The companion is
  a creature to care for and never stands in for a human character.
- **Built from:** team-lifesim Sims/Tamagotchi design + Build 6 groups +
  Smart slots (care actions claim a slot: a bed for rest, a chair for a
  shared meal) + Yarn dialogue (care talks are dialogue, not buttons
  that touch needs directly).
- **What is new:** the sources kept the pet in its own toy and the
  household in its own sim. Here the pet's day is the household's day,
  and a chore done by anyone in the house helps the same creature.
- **Code:** `code/companion-household.js`. Test: mood 60 → +10 care,
  mood 10 → −5 but never below 0, score 75 → teen.

## Build 8 — Biomechanics profile library (new)

- **What:** the Funnel lab's numbers become a named profile library for
  the whole game. A soft part (mass-spring to rest pose) and a firm
  part (collider with push-out + grip) are stored as one profile with
  a name, so any character, outfit, or creature can pick "soft-70" or
  "firm-80" instead of re-tuning springs by hand. Profiles are
  numbers only, and user-facing text never carries clinical detail.
- **Built from:** Funnel repo (own code, PWA port) + PWA bulge/exertion
  labs + Build 1 maker physics (same spring shape, different source
  of numbers).
- **What is new:** the Funnel work was one locked scene; the PWA labs
  were per-lab tuning. Neither shipped its numbers as a reusable,
  named library other systems could pick from. This one does.
- **Code:** `code/biomech-profile.js`. Test: softer profile → lower
  stiffness than a firmer profile.

## Build 9 — Motion-notes-to-template pipeline (new)

- **What:** the video viewer's time-stamped motion notes become
  animation templates automatically. Watch a whole video, note poses at
  times, and the pipeline turns those notes into keys + gaps — looping
  if the first and last pose match, one-shot if they do not. The
  template then goes through the normal chain: Blender build, retarget,
  studio play, fight move.
- **Built from:** PWA video viewer (continuous playback + notes, not
  stills) + audit/lyra animation templates in keys and parts +
  Build 3 capture chain (same template shape at the end).
- **What is new:** the video viewer wrote notes for a human to read;
  the template system waited for a human to write keys. Nothing joined
  them, so a watched movement stayed a note instead of becoming a
  playable clip. This joins them.
- **Code:** `code/motion-notes.js`. Test: notes idle → walk loop back
  to idle with a closing key added.

## Build 10 — Creator presets + world-mix sharing, numbers only (new)

- **What:** share a character as numbers, not files. A preset is slider
  numbers + a physics profile name + a scene id. The receiver's own
  model — already theirs, licence already recorded — takes the numbers.
  A world-mix shares the same way: town + arena + wilds as a list of
  systems and spots, no duplicates, no files. Nothing shared here can
  carry a model, a texture, or a game file, because the format refuses
  file paths outright.
- **Built from:** HS2/Koikatsu preset idea (save/load as numbers) +
  Chimera `createMix` (worlds combine) + SmutBase per-project licence
  rule (the receiver's model licence is their own, checked by them) +
  the workshop-separation pattern (user content kept separate from
  base files).
- **What is new:** creator sharing in the sources meant sharing files
  (cards, mods, packs) — which is exactly how "missing mod" errors and
  licence problems spread. Sharing numbers removes both: no file to be
  missing, no file to be mis-licensed.
- **Code:** `code/creator-presets.js`. Test: a preset with sliders
  validates, a preset carrying a file path is rejected, a town+arena
  mix merges `life-sim` once.

## How the ten builds fit together

Maker (1) sets the body and its physics → the lab proves it → the
studio poses it (2, 4, 9) → capture (3) adds new moves → the town
lives a day (2, 7) → groups (6) give that day people to share it with
→ VR (5) lets you stand inside it → biomechanics (8) tunes how it
feels → presets (10) let you hand the whole setup to your own next
character, as numbers. No build stands alone; each one reads the same
spine (universal skeleton, card, scene, profile, dialogue, slot).
