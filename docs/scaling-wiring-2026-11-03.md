# Scaling wiring — 31 of 32 directions live (2026-11-03)

Plain words first: this is the wiring that turns the adult/mature scaling
research map into real, usable systems inside Physique Lab. Everything here
works with no character loaded — numbers, lists, and buttons first — and
hooks into a loaded character only where a system genuinely needs one.
No model, texture, clip, outfit, or voice file is claimed to exist unless
it is actually on disk. Commercial games and closed programs are pattern
only: behaviour rebuilt in Physique Lab's own code, no commercial file,
code, or art copied, decrypted, or extracted, no leaked material, no paid
purchase claimed. Adults only, consensual framing, system numbers only,
no graphic detail in docs, code, comments, or labels.

## Direction 10 — HELD, not built (read this first)

Direction 10, Vehicles and travel, is HELD per Jay's order: "no vehicles
yet, unless Lyra has them already." That condition is NOT met. Lyra
Starter Game itself is two shooter modes, Expanse (team deathmatch) and
Convolution (control point), with no drivable vehicles in its gameplay.
The vehicles in 2022 press coverage were the separate City Sample /
Matrix Awakens city, not Lyra, and Unreal's Chaos Vehicles / Vehicle
template is an engine feature, not Lyra gameplay. So there is no car,
bike, or boat driving system in this wiring, and no vehicle lab. Travel
in the Town & Quests lab stays walk + fast travel to discovered lots
only. If Jay later changes this, direction 10 is a separate job.

## What is now wired (one line per group)

- **Daily Life (dirs 1-5), lab-scaling-life.js, "Daily Life".** Daily
  needs 0-100 (hunger, energy, hygiene, fun, social, comfort), warn at
  25, critical at 10, dropping over the clock and fixed by using an
  object; mood and sleep debt; a routine queue you can add to and
  cancel from; jobs that earn money, rent and bills that take it, shops
  that spend it, skill-gated promotion, and photo-studio / dance-studio
  self-employment; lots you pick, furnish, score for comfort, and save
  as records; care bars (feed, clean, play, rest) for a pet, plant, or
  second character; clock pause / 1x / 2x / 3x with festivals, birthdays,
  and seasons.
- **Town & Quests (dirs 6-9), lab-scaling-world.js, "Town & Quests".**
  One walkable town with shops, parks, and venues across districts;
  fast travel only to lots you have already found (others plainly say
  "not found yet"); staged quests with a journal, a world map, a
  compass strip, and quest rewards as labels that unlock a lot, outfit,
  or pose record; parties of named slots with group dance, eat, and
  photo; a social-attention meter that rises and cools — not a police
  or wanted system.
- **Relationships & Scenes (dirs 11-16), lab-scaling-adult.js,
  "Relationships & Scenes".** Friendship and romance as separate tracks
  -100 to +100, decay after a grace period, gifts, choices, and timed
  dates moving them, plus jealousy/rivalry notes, anniversaries, and
  choice flags. Consent is ALWAYS visible at the top (given / paused /
  withdrawn / not set) with a Stop button that always works; nothing
  romantic or touch-based goes ahead unless consent is "given". Maker
  and wardrobe: one slider = one named shape 0-1, outfits saved as
  coordinates, swapped without reloading, favourited, and set per
  activity. Scene authoring: place characters, props, and lights, pick
  poses and clips, set a camera path, save, and step through playback
  (labels only when no clip is loaded). Touch: look-at-you, gaze,
  poke with lag and settle; on phone tap = poke, drag = orbit,
  pinch = zoom, double-tap = frame. WebXR VR is a FUTURE lane only and
  does not work on the phone now. Fight layer: buffered input ~5
  frames, startup + active + recovery, damage and knockback, advantage
  in frames, combo if next startup is shorter than hitstun, 60 fps
  (1 frame = 16.7 ms) — the frame row is a labelled SAMPLE, not a
  commercial move. Camp/hub: party members idle, walk up and talk,
  quest marker sends you out, party collects over time.
- **Pose & Photo Studio (dirs 17-20), lab-scaling-studio.js,
  "Pose & Photo Studio".** Searchable pose and emote locker with name,
  character, source label REAL / RETARGETED / AUTHORED, frames, fps,
  and bones; a loop check that passes only when first pose = last pose
  AND first velocity = last velocity; favourites, recent, loadouts,
  and two-character contact poses as labels. Photo/video studio with
  pose first, camera second, lights last; key / fill / rim lights,
  timeline linear / smooth / stepped, HUD hidden on capture, camera
  paths with focal length. Character cards PRIVATE: numbers + asset
  IDs only, versioned, missing assets reported by name, device-only,
  no public gallery, no model file in a public repo. Props with attach
  bone, scale, and physics kind (rigid / soft / cloth / fluid);
  environments with scale, lights, and camera start, plus presets.
- **Soft Body & Motion (dirs 21-24), lab-scaling-physics.js,
  "Soft Body & Motion".** Cloth with a pinned edge and free hem, hair
  strand springs with a head collider, fluids (volume, viscosity,
  flow), soft tissue XPBD (volume target, pressure), per-chain tuning
  with preview. Live defaults kept exactly: Verlet jiggle 60 / 1.4 /
  -9.8 and XPBD 12 / 0.12 / 0.8. Motion matching (query pose +
  trajectory picks the nearest clip) and 1-D / 2-D blend trees by
  speed and direction, with the rule visible: on thin clip data, a
  state machine + warping beats motion matching. Mocap retargeting:
  BVH centimetres scaled 0.01, rest-pose match, 21-job bone map,
  rotations to all bones, location only to root/hip, bake to deform
  bones, foot-slide and jitter cleaning, loop check. Ragdoll, IK, and
  foot placement: joint limits, balance, foot plant, two-bone IK for
  arms and legs, full-body IK for reach, falls that land on feet,
  sits that plant both feet. IK preview here is joint-angle maths,
  not a rendered character claim.
- **Face & Voice (dirs 25-27), lab-scaling-facevoice.js,
  "Face & Voice".** 52 blendshape sliders 0-1 (real ARKit-style names),
  blink every 3-6 s (~150 ms close), gaze with saccades, emotion
  intensity 0-1 decaying over 0.5-2 s, lip sync as phoneme-to-viseme
  mapping with own data. Dialogue as Yarn-style nodes (line, choice,
  flag, relationship change), voice clips as label records only,
  subtitles on/off, re-readable history. Phone-camera face tracking:
  on/off with a plain permission state, on-device only, no video
  leaves the device; default is OFF and no camera feed is ever faked.
- **Saves & Collection (dirs 28-29), lab-scaling-save.js,
  "Saves & Collection".** Versioned saves in the existing
  `physique-lab.save/1` format (save target under 200 ms), saved as
  character + sliders + pose + settings + time, with list / load /
  validate / delete. Pose, face, scene, and character are saved
  separately, never one blob, so one missing asset does not kill the
  rest; validation names any missing asset. Collection browser with
  All / Favorites / Served / Device-only / Not yet downloaded,
  search, and recent. First-goal flow finishable in minutes (move,
  poke, jiggle, camera, save a pose), then free play; milestones for
  first pose, first scene, and first character.
- **Add-ons & Worlds (dirs 30-32), lab-scaling-platform.js,
  "Add-ons & Worlds".** Own plugin framework: a loader that reads a
  plugin manifest (name, version, what it adds: pose, prop, lab,
  slider) and reports a missing asset BY NAME instead of crashing;
  own code only, loads only Physique Lab's own plugins. VRM avatar
  interchange documented (glTF-based avatar format, humanoid bone
  map, expressions, first-person settings, same 21-job map needed to
  move one here) — VRM loading itself is UNTESTED (see below). Social
  worlds PRIVATE ONLY: worlds you make, with objects, lights, and
  rules, for your use only — no public server, no public gallery.

## How to reach them

From the Lab picker in the app, the eight new entries appear after the
existing labs, in this order: Daily Life, Town & Quests, Relationships
& Scenes, Pose & Photo Studio, Soft Body & Motion, Face & Voice,
Saves & Collection, Add-ons & Worlds. Each panel uses plain everyday
words in its labels; technical detail lives in one collapsed section
where a panel has one, closed by default, never as the main view.
Everything works with no model loaded. Existing systems are untouched:
one boot, favorites order Adri, original Kiriko, Qhala, Daldri,
Conduit, Melanie, Jessy, Kasumi, Chun-li Summer, and the Lae'zel
female-default + futa-switch gate (futa applies only when a real FUTA
GLB is loaded, never substitutes another mesh) are all preserved —
this push changes only index.html script tags, lab/lab.js order and
titles, sw.js cache and assets, the eight new lab files, and this doc.

## Tests (all run 2026-11-03, before pushing)

Node logic tests, 76 passed, 0 failed in total: Daily Life 9, Town &
Quests 8, Relationships & Scenes 11, Pose & Photo Studio 11, Soft Body
& Motion 10, Face & Voice 10, Saves & Collection 9, Add-ons & Worlds 8.
Covered: needs decay and warn/critical flags, job/bill arithmetic,
quest stage order and fast-travel gating, relationship clamping and
decay-after-grace, consent transitions (withdrawn blocks proceeding,
Stop always works), outfit save/swap, scene step order, frame
advantage and combo rule, pose loop check (pose AND velocity),
timeline curves, card validation naming the missing asset, physics
defaults 60/1.4/-9.8 and 12/0.12/0.8, BVH scale 100 cm = 1 m, two-bone
IK reach, blend weights summing to 1, 52 blendshape names and 0-1
clamping, emotion decay, dialogue flags, save format
`physique-lab.save/1` with version increments, first-goal requiring
all five steps, plugin missing-asset reports without crashing, and
plain-DOM fallback rendering with Lab.ui missing. A headless/viewport
smoke also loaded all eight labs and rendered their menu entries
without a boot error (see scaling-demo.png in the coordinator's
workspace; the full PWA shell still needs its vendor files, so this
smoke covers the new labs, not a full app boot).

## Still genuinely not done (with blockers)

- **Direction 10, vehicles: HELD** per Jay's order (Lyra has no
  drivable vehicles — see above). Not a bug, a held scope.
- **VRM loading: UNTESTED.** Interchange is documented only. It counts
  as working only after a real VRM file is loaded and tested here.
- **VR on the phone: NOT working.** WebXR is a future lane only; the
  phone gestures (tap / drag / pinch / double-tap) are the live path.
- **Live phone-camera face tracking: NOT wired.** The lab gives the
  on/off state, permission wording, and the same 52 sliders tracking
  would drive; real on-device tracking (e.g. MediaPipe Face
  Landmarker) still needs wiring in the phone app itself.
- **Real-phone test: still owed.** Only headless/viewport smokes have
  run so far; a real phone test needs the deployable build up first,
  then a phone check. Not claimed here.
- **Licences marked "check at pull time"** in the research map
  (Yarn Spinner, BepInEx, UniVRM, Rokoko plugin, CMU conversions,
  Rhubarb-style lip sync, puppetcam-style tracking) must still be
  re-checked on their own pages/repos at the moment anything is
  actually pulled — nothing in this wiring copies a licence summary
  as fact, and no such code was pulled by this push.
