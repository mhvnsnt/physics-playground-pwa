# Character-Wheel Living World — Physique Lab

> **2026-11-05 correction (binding):** The product UI is a **relaxed glass people choose-window**, not a GTA hold-button radial wheel. One tap opens the panel; Focus flies the camera; a separate Switch embodies. Historical GTA teardown notes below stay as research only.


Status at writing: **DESIGN ONLY. NOT WIRED, NOT RUN, NOT TESTED ON A PHONE.**
No game code, assets, characters, voices, or textures from GTA, Rockstar,
Lyra, or any other game are copied here. The character wheel is a *pattern*
(hold a button, pick a character on a radial menu, switch control) re-implemented
from public behaviour, with own-build code. Lyra is used as a *pattern* for a
game-project shape and movement system, not as a copied project.

Sources this design is grounded in, all already in this workspace:
- `finish-everything/unreal/ik-retarget-map.json` — 21 standard jobs,
  VRM 1.0 ↔ Mixamo ↔ Manny/Quinn, extra chains hand-mapped per character type.
- `pullin-1to6/wh-canonical-map.json` — WH-Canonical-22 (22 bones) plus
  mixamo49, rigify13, tekken3_rigid27 maps. Data only, no Godot code copied.
- `finish-everything/life-sim/clock-needs.js` — clock, schedule blocks,
  needs 0–100, critical-need override. Tested in Node as web-lab code.
- `pullin-1to6/lab-touch.js` — phone touch module (tap, 320 ms double-tap,
  press-hold, pinch, swipe) in Pointer Events, Node-tested, not yet merged
  into the real Three.js lab.
- `docs/physique-lab-stub-audit.md` — audit item 5: projects save/load
  missing in the repo; audit item 2: gesture demo unlinked. This design
  is the fix for both, for characters specifically.

## 1. The idea, in plain words

You have a small world with several characters in it at the same time.
You control one. The others do not vanish, freeze, or teleport away —
they keep living: they walk to places, eat, sleep, wash, play, talk,
following their own daily schedule and their own needs.
At any moment you hold a button, a round character wheel pops up,
you flick to another character, let go, and the camera flies to them.
The character you were just playing keeps their spot, keeps their
needs, and starts living on their own the moment you leave them.

That is the whole system. Everything below is how to build it without
copying any other game.

## 2. Lyra world + movement base, wired to ALL models

### 2.1 What "Lyra base" means here (and what it does not)

Lyra is Epic's free sample game. Its useful pattern, from public docs
and its public structure, is:

- One game project with a character that moves, a camera behind it,
  and a level it walks around in.
- Movement built from a movement component: walk, run, jump, crouch,
  with speeds, acceleration, and ground collision — not per-character
  hand animation.
- Animation retargeting: one animation set retargeted to a standard
  skeleton (Manny/Quinn in Unreal), so many characters share the same
  movement.

What is NOT claimed here: Lyra Content (levels, characters, meshes)
is not in GitHub and is not in this workspace. Lyra code lives in the
UnrealEngine repo under `Samples/Games/Lyra`, but its Content folder
must come from the Epic Launcher / Fab, or via the Legendary CLI with
the user's own Epic account (see `lyra-linux-fix.md`, separate job).
Until that Content is present, the world base in §6 is an own-build
town/room level, not Lyra's level. Do not present the own-build level
as Lyra's level.

### 2.2 One movement system for every model

Rule, same as the universal-skeleton rule for the whole project:
**one shared movement system, one bone map per rig type, never a
per-model movement fix.**

Flow, in order:

1. Model file loads (GLB to phone, FBX to Unreal — same bone map).
2. Its rig is identified: VRM 1.0, Mixamo, Rigify, MHX/Genesis,
   or WH-Canonical-22. The map for that rig type is applied once.
3. The 21 standard jobs drive movement. Extra chains (breast, butt,
   thigh, belly, hair, tail, ears, skirt) do NOT drive movement —
   they are jiggle/softbody followers, hand-mapped per character type,
   never forced onto Manny/Quinn bones.
4. Movement input (stick / drag / keys) goes to a movement component,
   not to bones directly. The component outputs root velocity, facing,
   and ground state. Animation is then layered on top: locomotion
   (walk/run) + foot planting + jiggle/softbody response.
5. The same movement component runs for the controlled character
   and, at a lower tick rate, for living NPCs (§4).

### 2.3 Lyra → model wiring table

21 standard jobs. VRM and Mixamo and Manny/Quinn names are taken from
`docs/ik-retarget-map.json`; canonical names from
`wh-canonical-map.json`. Rigify13 is missing forearms/hands — flagged,
not hidden — so Rigify characters get hand motion from the arm chain
until a full rig is supplied.

| Job | VRM 1.0 | Mixamo | Manny / Quinn (UE 5.8) | WH-Canonical-22 | Role in movement |
|---|---|---|---|---|---|
| hips | hips | Hips | pelvis | Hips | Root, velocity, crouch height |
| spine | spine | Spine | spine_01 | Spine | Lean, turn |
| chest | chest | Spine2 | spine_03 | Chest | Lean, turn |
| neck | neck | Neck | neck_01 | Neck | Look, head turn |
| head | head | Head | head | Head | Look target |
| shoulder_L | leftShoulder | LeftShoulder | clavicle_l | LeftShoulder | Arm swing |
| upperArm_L | leftUpperArm | LeftArm | upperarm_l | LeftArm | Arm swing |
| lowerArm_L | leftLowerArm | LeftForeArm | lowerarm_l | LeftForeArm | Arm swing, reach |
| hand_L | leftHand | LeftHand | hand_l | LeftHand | Reach, use Smart Object |
| shoulder_R | rightShoulder | RightShoulder | clavicle_r | RightShoulder | Arm swing |
| upperArm_R | rightUpperArm | RightArm | upperarm_r | RightArm | Arm swing |
| lowerArm_R | rightLowerArm | RightForeArm | lowerarm_r | RightForeArm | Arm swing, reach |
| hand_R | rightHand | RightHand | hand_r | RightHand | Reach, use Smart Object |
| upperLeg_L | leftUpperLeg | LeftUpLeg | thigh_l | LeftUpLeg | Step, stride |
| lowerLeg_L | leftLowerLeg | LeftLeg | calf_l | LeftLeg | Step, foot plant |
| foot_L | leftFoot | LeftFoot | foot_l | LeftFoot | Foot plant, ground contact |
| toes_L | leftToes | LeftToeBase | ball_l | LeftToeBase | Foot roll |
| upperLeg_R | rightUpperLeg | RightUpLeg | thigh_r | RightUpLeg | Step, stride |
| lowerLeg_R | rightLowerLeg | RightLeg | calf_r | RightLeg | Step, foot plant |
| foot_R | rightFoot | RightFoot | foot_r | RightFoot | Foot plant, ground contact |
| toes_R | rightToes | RightToeBase | ball_r | RightToeBase | Foot roll |

Extra chains (followers only, never movement drivers):
breast_L/R, butt_L/R, thigh_L/R, belly, hair, tail, ears_L/R, skirt.
In the phone lab they use the jiggle defaults (stiffness 60, damping
1.4, gravity −9.8) until a measured per-character profile replaces
them, and the user confirms that profile in a preview. In Unreal the
equivalent is Chaos cloth / spring dynamics — not the same solver as
the phone Verlet rope, so a profile is locked only when the same
impulse matches in both engines within ±20% frequency, ±25% amplitude,
±30% settle.

### 2.4 Movement numbers (starting values, to be measured)

These are starting values, not measured profiles. Measure on a real
model, then lock per character type, never per individual model
unless the user confirms otherwise.

| Move | Phone lab (starting) | Unreal / Lyra pattern (starting) |
|---|---|---|
| Walk | 1.4 m/s | 1.4 m/s, acceleration 800 |
| Run | 4.5 m/s | 4.5–6.0 m/s, sprint toggle |
| Jump | 3.5 m/s up, gravity −9.8 | Jump velocity ~600 cm/s, gravity scale 1.0 |
| Crouch | 0.6 × capsule height | 0.6 × capsule height |
| Turn | Face movement direction, 540°/s | Face movement direction, rotation rate 540°/s |
| Camera | Orbit behind, distance 1.0–4.5 (pinch) | Third-person spring arm, lag on, collision test |
| Collision | Capsule proxy, floor + walls | Capsule component, same proxy size |
| Foot plant | FootPlantIK: slow slide grips, fast slide free | Foot IK, same rule |

Phone budget, from the audit and the finish-everything run: hero
character ≤50k tris, 1K textures, same skeleton. NPCs that are not
controlled use a lower-detail version of the same skeleton (same
bone map, fewer tris) so 4–8 characters can be in the world at once
on a phone without the frame rate collapsing. Exact NPC count is
measured on the user's Android, not guessed here.

## 3. Character wheel / select menu — phone-first spec

### 3.1 Wheel (primary, radial)

- **Open:** hold a dedicated wheel button (on-screen, bottom-right
  on phone; a held key on desktop). Hold time: 250 ms, so a quick tap
  does not open it by accident. While open, time does not pause —
  the world keeps living — but the controlled character idles in
  place, so you do not walk off a ledge while picking.
- **Layout:** characters arranged in a circle around the centre.
  Centre shows the currently controlled character's portrait/name.
  Each slice shows: portrait (or silhouette if no portrait yet),
  name, and a tiny status dot — green = fine, amber = a need under
  40, red = a need under 25 (critical). No portrait image is copied
  from any game; portraits are generated from the character's own
  in-world model (a small render) or a plain initial letter.
- **Pick:** drag / tilt the stick (or drag a finger) toward a slice.
  The slice highlights. A short haptic tick on slice change, if the
  phone supports it, off by default in settings.
- **Confirm:** release the hold while a slice is highlighted.
  Release with no slice highlighted = cancel, wheel closes, control
  returns to the same character.
- **Switch animation:** camera flies from the old character to the
  new one over ~0.8 s (ease in-out, no cut unless the distance is
  huge, in which case a 0.3 s fade is allowed). During the flight,
  input is ignored except wheel-cancel. On arrival, control transfers.
- **Wheel while moving:** opening the wheel stops the controlled
  character's movement input, but NPCs keep moving. Closing without
  switching resumes control where you left off.

### 3.2 List menu (fallback, always available)

Not every phone interaction suits a radial wheel, and accessibility
matters. A simple vertical list is always available:

- Open from the same wheel button with a second tap, or from the
  pause menu → Characters.
- One row per character: name, current activity ("eating in kitchen",
  "sleeping", "talking to X"), location, and the lowest need with its
  value. Tap a row = same switch flow as the wheel (§3.3).
- The list is also the roster screen (§5): it shows every character,
  controlled or not, and their saved state at a glance.

### 3.3 Switch flow, step by step

1. Player holds wheel button (250 ms) → wheel opens, controlled
   character idles, NPCs keep living.
2. Player drags to a slice (or taps a list row) → slice highlights,
   preview line shows that character's name + activity + location.
3. Player releases (or taps Confirm in the list) → wheel closes.
4. System saves the outgoing character's state (§5): position,
   pose, needs, relationships, current activity. No despawn.
5. Camera transition (~0.8 s fly, or 0.3 s fade if far) from old to
   new character.
6. Control transfers: movement input, camera, and gesture targets
   now belong to the new character. Jiggle-chain tap targets follow
   the controlled character only; NPC jiggle is simulated, not
   directly poked, unless the user taps an NPC in the world — then
   that tap is a world interaction (see §4.4), not a control switch.
7. Outgoing character's AI takes over immediately, using its
   schedule/needs (§4). It does not stand still forever and it does
   not teleport.
8. Switching back later restores the character from its saved state
   plus whatever its NPC life did in the meantime — position and
   needs are the NPC's current values, not a stale snapshot.

Edge cases, decided here so they are not improvised later:
- Switching to a character who is asleep: camera arrives, character
  wakes on control transfer (sleep need keeps its restored value,
  it does not reset to full).
- Switching to a character mid-activity (eating, showering): the
  activity pauses, the character stands, control transfers. The
  activity's need gain is kept up to the pause point.
- Switching to a character who is talking to another character:
  the conversation pauses, both characters remember the other as
  "was talking to", and the relationship gain up to that point is kept.
- Two characters in the same room: no collision push-through; the
  capsule proxies push apart gently, same as any NPC collision.
- Roster empty or one character: wheel shows one slice / one row,
  switching is a no-op, and the UI says so plainly instead of
  pretending to switch.

## 4. All characters in the world at the same time, living

### 4.1 The rule

**No despawning on switch. No freezing NPCs. No teleporting NPCs
to the player.** Every roster character is always in the world,
always ticking, always somewhere you could walk to and find them.

Performance version of the rule: NPCs tick at a lower rate than the
controlled character (see §4.5), and use lower-detail meshes, but
they still move, still change activities, and still change needs.
A character who is "off-screen" is still living — their position
and needs advance in simulation, so when you switch to them they
are where their life took them, not where you left them.

### 4.2 Schedule + needs (from clock-needs.js, extended to NPCs)

Base system, already tested as web-lab code in
`finish-everything/life-sim/clock-needs.js`:

- Needs: hunger, energy, hygiene, fun, social. All 0–100, clamped.
- Decay per game-hour: hunger 3, energy 2, hygiene 1, fun 2, social 2.
- Schedule blocks (game time):
  - Morning 06–12: kitchen, eat
  - Midday 12–18: work, work
  - Evening 18–22: lounge, play
  - Night 22–06: bedroom, sleep
- Decision rule: schedule wins, **except** when any need is
  critical (<25) — then fixing that need wins, regardless of the
  schedule.

NPC extension (this design, not yet code):

| Need critical (<25) | Override activity | Smart Object used | Need restored by |
|---|---|---|---|
| hunger | eat | kitchen counter / table | +30 over the meal |
| energy | sleep | bed | +40 over a sleep block |
| hygiene | wash | shower / bath | +35 over a wash |
| fun | play | stage / lounge / game object | +25 over play |
| social | talk | nearest other character | +20 per conversation |

If two needs are critical at once, the lowest wins first; the other
is queued next. If no need is critical, the schedule block's
activity wins. If the character is controlled by the player, the
player's input wins over schedule, but needs still decay — a
controlled character can get hungry, tired, or dirty, and the wheel
status dot shows it.

### 4.3 Living-NPC schedule table (one day, per character)

This is the table the NPC system walks, once per tick. "Walk to"
means path to the Smart Object's use point, then "use" means the
use animation + need gain over time, not an instant refill.

| Game time | Schedule activity | Place / Smart Object | If a need goes critical |
|---|---|---|---|
| 06–08 | Wake, wash, eat | bedroom → shower → kitchen | Critical need overrides, in lowest-first order |
| 08–12 | Morning activity | kitchen / work | Same override |
| 12–13 | Eat | kitchen table | Same override |
| 13–18 | Work / practice | work place | Same override |
| 18–19 | Eat / wash | kitchen / shower | Same override |
| 19–22 | Play / social | lounge / stage | Talk to nearest character if social is lowest |
| 22–06 | Sleep | bed | Wake only if a need is critical and cannot wait (hunger/energy) — otherwise sleep through |

Talking (social): when two NPCs are both in "talk" mode and near
each other, they face each other, play a talk loop, and both gain
social + relationship with each other (see §5). Talking is not a
cutscene — the world keeps ticking, and the player can walk up and
switch to either of them.

### 4.4 Player interaction with NPCs (without switching)

- Tap an NPC in the world: that NPC looks at the player character,
  plays a short acknowledge (wave / nod / talk line stub — dialogue
  text comes from Yarn Spinner later, not from any game's script).
- Tap a jiggle chain on an NPC: physics poke only, same impulse
  rules as the controlled character, with the same measured
  frequency/amplitude/settle check. It does not switch control.
- Walk into an NPC: capsule push-apart, no clipping through.
- Follow: an NPC the player has talked to recently may follow the
  player character for a short time if their social need is high
  and their schedule allows it — this is a later extension, not
  required for the first working version.

### 4.5 Tick rates and performance (phone-first)

- Controlled character: full tick every frame (movement, animation,
  jiggle, softbody, camera).
- NPCs within ~30 m of the camera: movement + animation every frame,
  jiggle at half rate.
- NPCs farther than ~30 m: movement + schedule/needs tick 2× per
  second, no jiggle simulation, position interpolated between ticks.
  Their needs and activities still advance correctly; only the
  visual detail drops.
- NPCs in another room/area: schedule/needs tick 1× per 5 seconds,
  position advanced along their path, no rendering until the player
  gets near or switches to them.
- Switching to a far NPC: that NPC upgrades to full tick on arrival,
  camera flight covers the LOD pop.

These numbers are starting values. Measure on the user's Android
and adjust — do not ship a fixed NPC count as a promise.

## 5. Roster + save

### 5.1 Roster

The roster is the list of characters in the world. It is not the
model list, and it is not the download list — it is the characters
actually placed in this world, each with a model, a profile, and a
state.

- Roster size for the first working version: 4–8 characters.
  More is allowed later, measured on phone performance.
- Each roster entry points to a model (GLB/FBX + bone map + physics
  profile), not a copy of the model file. The model file itself is
  not duplicated per roster entry.
- A character can be removed from the roster only by the user, from
  the list menu. Removing a character removes them from the world
  and from the save — it does not delete the model file.

### 5.2 Save schema (versioned, per character)

Schema name: `physique-lab.roster-save/1`. One save file holds the
whole roster, so characters keep their relationships with each other.
Save on: switch, activity change, every 60 seconds of game time,
and on app close. Never save only the controlled character.

```json
{
  "schema": "physique-lab.roster-save/1",
  "saved_at": "2026-11-02T17:00:00Z",
  "world": { "level": "own-build-town-v1", "game_hour": 14.5 },
  "controlled": "kiriko",
  "characters": [
    {
      "id": "kiriko",
      "model": "smutbase-kiriko-original",
      "rig_type": "Rigify",
      "position": [12.0, 0.0, -4.5],
      "facing_deg": 180,
      "pose": "idle",
      "activity": "work",
      "place": "work",
      "needs": { "hunger": 62, "energy": 71, "hygiene": 80, "fun": 55, "social": 48 },
      "relationships": { "adri": 12, "qhala": 4 },
      "physics_profile": "kiriko-default",
      "jiggle_confirmed": false
    }
  ]
}
```

Field rules:
- `position`: metres, world coordinates, Y-up, same as the bone map.
- `facing_deg`: 0–360, world facing.
- `pose` / `activity` / `place`: from the schedule/Smart Object tables.
- `needs`: 0–100, clamped, same five needs as clock-needs.js.
- `relationships`: −100 to +100 per other roster character, 0 = neutral.
  Gained by talking, playing together, and shared activities; lost
  by being ignored for a long game time. No relationship is set by
  a script from another game.
- `physics_profile`: name of the profile, not the numbers — numbers
  live in the profile file, so a profile update does not invalidate
  old saves.
- `jiggle_confirmed`: false until the user confirms that character's
  physics in a lab preview. A save with `false` still loads and plays,
  but the UI shows the profile as unconfirmed. Suggested profiles are
  never auto-applied as confirmed.

Restore rules: on load, place each character at its saved position
and facing, restore needs and relationships exactly, restart its
schedule from the saved game hour, and set the controlled character
last so the camera starts on the right character. If a model file
is missing at load, that character is listed as "model missing" in
the roster screen and is not placed — the rest of the roster still
loads, and the missing character's state is kept in the save.

### 5.3 What is NOT in the save

- Model files, textures, or animations (pointed to, not copied).
- Passwords, keys, cookies, or account tokens — never in a save file.
- Dialogue scripts (those live in Yarn files, referenced by activity).

## 6. World base (one town/room level, own-build)

Level name for the first version: `own-build-town-v1`. One connected
space, not a copy of any game's map: a house/rooms core plus a small
outdoor area, so every schedule activity has a place to happen.

Smart Objects in v1 (each: a use point, a use animation, a need
gained, and a walk-to path):

| Smart Object | Place | Use animation (own-build) | Need gained |
|---|---|---|---|
| Bed | Bedroom | Lie down, sleep loop | energy |
| Shower / bath | Bathroom | Stand, wash loop | hygiene |
| Kitchen counter / table | Kitchen | Eat loop (sit + eat) | hunger |
| Chair / sofa | Lounge | Sit, idle, talk | fun (small), social (if talking) |
| Stage / performance spot | Lounge / outdoor | Dance / perform loop | fun |
| Work desk / practice spot | Work room | Work loop | (schedule activity, no direct need) |
| Mirror / dresser | Bedroom | Pose / check loop | fun (small) |
| Door / gate | Between areas | Walk through, no loop | — |

World rules:
- Every Smart Object has a use point the character walks to first,
  then a facing, then the loop. No teleporting onto the object.
- Smart Objects are shared: if two characters want the same bed,
  the second waits nearby or picks the next-best object. No two
  characters occupy the same use point at the same time.
- The world is built from own-build geometry and free/CC0 props
  only for v1. SmutBase environments and props are added later,
  per their own licences, after download — they are not assumed
  present for the first working version.

## 7. The 5 things to complete this 100% — checklist

Each item is DONE only when it is built, run, and tested on a real
model in the real lab/world — not when its spec is written. This
file is the spec; it does not count as any item done.

1. **Lyra movement retarget — PARTIAL**
   - Evidence: bone maps exist (`ik-retarget-map.json`, `wh-canonical-map.json`),
     Lyra pattern documented (§2), movement numbers are starting values.
   - Still owed: apply the map to a real model file, run the movement
     in Unreal (needs a game .uproject + Editor, blocked) and in the
     phone lab (needs a real GLB + a movement test), measure walk/run/
     jump on that model.
   - Blocked on: Unreal game project name, Windows machine for
     Editor/Aura, a real model with a verified rig.

2. **Wheel UI + switch camera — PARTIAL**
   - Evidence: wheel spec (§3), list fallback spec, switch flow (§3.3),
     touch module exists (`lab-touch.js`, Node-tested) but is not
     merged into the real lab.
   - Still owed: wheel UI built in the real lab, camera fly/fade
     implemented, switch flow tested with at least 2 real characters,
     phone test on the user's Android.
   - Blocked on: phone test, real lab merge, at least 2 roster
     characters with models present.

3. **Persistent living-NPC system — PARTIAL**
   - Evidence: clock-needs.js tested (schedule + needs + critical
     override), living-NPC table (§4.3), tick rates (§4.5).
   - Still owed: NPC system integrated with real characters (not
     just the clock module), walk-to + use Smart Objects, talk
     between NPCs, no-despawn verified across at least 3 switches,
     NPC positions/needs advancing while off-screen.
   - Blocked on: world base (§6, item 5), roster characters, phone
     performance measurement.

4. **Roster / save — BLOCKED (schema done, code missing)**
   - Evidence: schema defined (§5.2), audit item 5 confirms save/load
     is missing in the repo today.
   - Still owed: save/load code in the real lab, save on switch /
     activity change / 60 s / close, restore with the rules in §5.2,
     "model missing" handling tested, roster screen (list menu) built.
   - Blocked on: real lab merge, at least 2 roster characters,
     user decision on save location (device-local first; cloud
     only with separate approval).

5. **World base — PARTIAL**
   - Evidence: own-build town/room level spec (§6), Smart Object
     table, funnel lab already in the repo as a physics space.
   - Still owed: level geometry built, Smart Objects placed with
     use points and loops, shared-object queuing, walk-to paths,
     a first playable version with bedroom / bathroom / kitchen /
     lounge / work room / outdoor area.
   - Blocked on: Lyra Content is NOT available from GitHub (needs
     Epic Launcher / Fab / Legendary with the user's Epic account),
     so v1 is own-build geometry only — Lyra's level is not copied
     and is not assumed present.

## 8. What still needs Jay

In order, no step skipped by guessing:

1. **Phone test** — wheel, switch, living NPCs, and performance
   (how many NPCs at once) on the user's Android. This VM has no
   touchscreen, gyro, or headset, so no phone claim can be made here.
2. **Unreal game project** — name for the game `.uproject`, or
   "create a fresh UE project" from the Lyra pattern. The engine
   fork `mhvnsnt/UnrealEngine` is known; the game project is not.
3. **Windows machine** — for Unreal Editor + Aura 1.2.4 (no Linux
   installer). Until then, Unreal work is prep + phone-lab work only.
4. **Lyra Content claim** — if Lyra is not already in the user's
   Epic / Fab library, claim it free there first, so the Legendary /
   Launcher route can actually pull Content. No password in chat;
   Epic sign-in is the user's step.
5. **Roster confirmation** — which 4–8 characters are in the first
   world (favorites first: original Kiriko, Adri, Qhala, then the
   user's pick), and per-character physics confirmation in a preview
   before any profile is marked confirmed.
6. **Sign-ins that gate models** — Sketchfab, TeraBox, Daz,
   BlendSwap — for roster models that are not yet downloaded. Never
   bypassed.

## 9. What this design deliberately does NOT do

- Does not copy GTA, Lyra, or any other game's code, map, characters,
  voices, dialogue, or assets. Patterns only, own-build everything.
- Does not claim Lyra Content, an Unreal Editor run, or an Aura run
  — all blocked as listed in §7.
- Does not auto-apply a physics profile as confirmed, does not
  despawn NPCs, does not teleport NPCs, does not freeze the world
  while the wheel is open.
- Does not put model files, passwords, keys, or cookies into a
  public repo. Save files are device-local first.
