# Pattern Catalogue — Reusable Game Patterns (Studio Focus)

> **What this file is.** A reusable catalogue of *patterns* — named,
> parameterised ideas that many games use — written so any Physique
> Lab screen can reuse them without copying any one game's code,
> art, or files. Each pattern has: plain-words meaning, parameters
> (the knobs), and a Physique Lab mapping (where it lives, what is
> already there, what is still missing).
>
> **Lawful-route note.** Patterns are ideas, not assets. No pattern
> below contains or describes a commercial game's files, code, or
> art. Names like "Koikatsu-style" describe a *behaviour* (e.g.
> "pose, then face, then camera") at pattern level only.
>
> **How to read a pattern.** `parameters` are the data a designer
> sets. `physique_lab` says which lab owns it. If a mapping says
> "missing", that pattern is not done until its acceptance check
> in the companion teardown passes with screenshot/video proof.
>
> **Companion file:** `docs/teardown-koikatsu-party.md` — the full
> Koikatsu Maker + Studio teardown this catalogue was built from.
>
> **UI rule (standing, 2026-11-03):** clean, professional main view;
> technical detail in ONE collapsed section, closed by default,
> never a terminal-looking main view. Patterns below follow that:
> plain words first, parameters second, never a wall of ids up front.

---

## How patterns are written (template — copy this for new patterns)

```text
### P-XX — Pattern name
Plain words:  one or two sentences a non-technical user understands.
Parameters:
  - knob_name: what it does, type, default, allowed range
Physique Lab mapping:
  - Owns: which lab / module
  - Has: what already works
  - Missing: what still needs building + acceptance check
```

Parameter types used below: `id` (reference to a saved thing),
`number`, `0–1` (normalised slider), `vec3` (x/y/z),
`quat` (rotation), `enum`, `colour` (RGB + opacity), `bool`,
`list`, `seconds`, `curve` (`linear | smooth | stepped`).

---

## A. Menu patterns

### P-M1 — Boot → Main Menu → Character Select
Plain words: the game starts, shows its title, then lets you pick
who to play with before anything else happens.
Parameters:
  - `boot_steps: list` — screens shown in order (logo, title, menu)
  - `menu_items: list` — entries on the main menu, each with a target screen
  - `selected_character_id: id` — the character picked, remembered across sessions
  - `last_save_id: id | null` — "Continue" target, hidden when there is no save
Physique Lab mapping:
  - Owns: main-menu lab
  - Has: boot screen, main menu, character select (per task brief)
  - Missing: nothing claimed here — parent to confirm "Continue" + remembered
    character survive a restart (acceptance: quit, reopen, same character selected).

### P-M2 — Settings (grouped, not dumped)
Plain words: all options in groups you can understand — picture,
sound, controls, saves — not one endless list.
Parameters:
  - `groups: list` — e.g. display, audio, controls, gameplay, saves
  - `settings: list` — each `{ key, label, type, default, group }`
  - `reset_group: bool` — reset one group without touching the others
Physique Lab mapping:
  - Owns: main-menu lab (settings screen)
  - Has: settings screen exists (per task brief)
  - Missing: grouped layout + per-group reset + "changed" marker on groups
    the user touched (acceptance: change one setting, only its group shows "changed").

### P-M3 — Pause (freeze + resume exactly)
Plain words: pausing stops the world, shows a small menu, and
resuming puts everything back exactly where it was.
Parameters:
  - `pause_targets: list` — what freezes: animation clock, physics, input, audio
  - `pause_menu_items: list` — resume, settings, save, quit-to-menu
  - `resume_state: snapshot` — clock time + pose + camera at pause moment
Physique Lab mapping:
  - Owns: main-menu lab (pause) + timeline engine for the clock
  - Has: pause screen exists (per task brief)
  - Missing: proof that resume restores clock + pose + camera exactly
    (acceptance: pause mid-animation, resume, no jump, no reset).

### P-M4 — Save / Load browser (thumbnail + name + date)
Plain words: saves look like a photo album — a picture, a name,
and a date — not a list of file names.
Parameters:
  - `entry: { id, thumbnail, name, updated_at, kind }` — kind =
    `character | pose | face | scene`
  - `sort: enum` — newest first | name | kind
  - `filter_kind: enum | all`
  - `overwrite_confirm: bool` — ask before replacing a named save
Physique Lab mapping:
  - Owns: save lab (+ showcase lab for thumbnails)
  - Has: save/load screens exist (per task brief)
  - Missing: four separate kinds (character / pose / face / scene),
    atomic write, version field, missing-asset report (see teardown §5–§6,
    items M12). Acceptance: save each kind, reload each kind, identical.

### P-M5 — Character Select card (look + key facts, one tap)
Plain words: each character is a card with a picture and a few facts;
tapping it picks them, and a second action edits them.
Parameters:
  - `card: { character_id, thumbnail, name, personality_id, outfit_name }`
  - `order: list` — display order; favourites first
  - `actions: list` — select, edit (Maker), duplicate, delete (with confirm)
Physique Lab mapping:
  - Owns: main-menu lab (character select) + collection lab
  - Has: character select exists; favourites order supplied: Adri,
    original Kiriko, Qhala, Daldri, Conduit, Melanie Hazelton, then
    Jessy, Kasumi, Chun-li Summer
  - Missing: edit-from-card must open Maker on that character with
    sliders intact; duplicate must copy the recipe, not share it
    (acceptance: edit the copy, original unchanged).

---

## B. HUD patterns

### P-H1 — Minimal HUD (only what the moment needs)
Plain words: the screen shows only the buttons for what you are
doing right now. Everything else hides until you need it.
Parameters:
  - `context: enum` — `maker | studio-pose | studio-camera | playing | paused`
  - `visible_controls: list` — controls shown in this context
  - `auto_hide_seconds: number` — idle time before non-essential HUD fades
Physique Lab mapping:
  - Owns: main-menu lab (HUD) + studio lab
  - Has: HUD exists (per task brief)
  - Missing: per-context HUD sets + auto-hide + a single "show all"
    button to bring everything back (acceptance: switch contexts, HUD
    changes, nothing essential is ever hidden without a way back).

### P-H2 — Gizmo mode switch (Move / Rotate / Scale)
Plain words: one switch decides whether dragging moves, turns, or
sizes the thing you picked. The switch is always visible while
posing.
Parameters:
  - `mode: enum` — `move | rotate | scale`
  - `selected_id: id` — what the gizmo acts on
  - `snap: { move_step, rotate_degrees, scale_step }` — optional snapping
Physique Lab mapping:
  - Owns: studio lab (viewport) + rig lab
  - Has: rig editing exists (per task brief)
  - Missing: persistent on-screen gizmo switch on phone (tap, not
    keyboard) + snap toggles (acceptance: same move done by drag and
    by typed numbers gives the same result).

### P-H3 — Context readout (what is selected, in plain words)
Plain words: a small line always tells you what you picked and what
will happen if you drag now — no guessing.
Parameters:
  - `selected_name: string`
  - `selected_kind: enum` — `character | bone | prop | light | camera | map`
  - `hint: string` — one-line plain-words hint for the current tool
Physique Lab mapping:
  - Owns: studio lab
  - Has: not claimed — treat as missing until proven
  - Missing: readout line + per-tool hints in plain words
    (acceptance: select a bone, a prop, and a light in turn; readout
    is correct each time).

### P-H4 — Undo / Redo (every edit, in order)
Plain words: every change can be taken back, step by step, and
taken forward again. Nothing is lost because you tried something.
Parameters:
  - `history: list` — stack of `{ action, before, after }`
  - `history_limit: number` — default 100 steps
  - `undoable_kinds: list` — pose, face, transform, add, delete, material
Physique Lab mapping:
  - Owns: studio lab + maker screen
  - Has: not claimed — treat as missing until proven
  - Missing: undo/redo for pose, face, transform, add, delete, and
    slider moves (acceptance: 5 edits, 5 undos = back to start, 5
    redos = back to end).

---

## C. Camera patterns

### P-C1 — Orbit camera (free camera)
Plain words: drag to walk around your character, pinch or scroll to
get closer, drag with two fingers to slide the view sideways.
Parameters:
  - `target: vec3` — the point the camera looks at
  - `distance: number` — how far the camera is from the target
  - `orbit_x / orbit_y: number` — angles around the target
  - `fov: number` — lens width, degrees
  - `pan_offset: vec3`
Physique Lab mapping:
  - Owns: studio lab (camera system) + showcase lab
  - Has: orbit-style viewing (per task brief, phone tap/rotate)
  - Missing: formalised target/distance/FOV state that can be saved
    (see P-C3) rather than view-only state (acceptance: orbit, save
    slot, reload, same framing).

### P-C2 — Frame-selected (go to object)
Plain words: double-tap something and the camera glides to look
right at it.
Parameters:
  - `selected_id: id`
  - `frame_distance: number` — distance chosen from the object's size
  - `transition_seconds: number` — 0 = cut, >0 = glide
Physique Lab mapping:
  - Owns: studio lab
  - Has: not claimed — treat as missing until proven
  - Missing: double-tap-to-frame on phone + "frame" button on desktop
    (acceptance: frame a hand prop and a full character; both fill
    the view sensibly).

### P-C3 — Saved camera slots
Plain words: frame a shot you like, save it to a numbered button,
tap the button any time to get that exact shot back.
Parameters:
  - `slots: list` — 10 slots, each `{ camera_state | empty }`
  - `camera_state: { position, target, fov }`
  - `slot_name: string` — user label per slot, optional
Physique Lab mapping:
  - Owns: studio lab (camera system)
  - Has: not claimed — treat as missing until proven
  - Missing: 10 slots, saved per scene, with names (acceptance: save
    3 different framings, recall each, pixel-identical framing).

### P-C4 — Object camera (a camera that rides along)
Plain words: a camera you can stick to a character — on their head,
in their hand — so the shot moves when they move.
Parameters:
  - `camera_id: id`
  - `parent: id | null` — bone or prop the camera follows, or world
  - `local_offset: { position, rotation }`
  - `is_active: bool` — only one camera renders at a time
Physique Lab mapping:
  - Owns: studio lab (camera system) + rig lab (bone parents)
  - Has: not claimed — treat as missing until proven
  - Missing: object cameras as Workspace nodes (parentable,
    keyframeable, hideable) (acceptance: parent a camera to a head
    bone, move the head, shot follows).

### P-C5 — Camera track + cut (timeline camera)
Plain words: on the timeline, the camera can glide from one shot to
another — or cut instantly, like a film edit.
Parameters:
  - `track: { object: camera_id, property: position|target|fov }`
  - `keys: list` — each `{ t: seconds, value, curve }`
  - `curve: curve` — `smooth` = glide, `stepped` = instant cut
Physique Lab mapping:
  - Owns: studio lab (timeline) + mocap lab (playback)
  - Has: mocap playback exists (per task brief)
  - Missing: camera tracks + stepped curve (acceptance: a 10-second
    clip with one glide and one hard cut, both playing as authored).

---

## D. Life-sim patterns

### P-L1 — Personality as data (behaviour preset)
Plain words: a personality is a recipe for how someone acts — shy
people blush easily, bold people gesture big — picked from a list,
not written into the character's looks.
Parameters:
  - `personality_id: enum`
  - `reaction: { blush_threshold: 0–1, gesture_size: 0–1, talk_speed: 0–1 }`
  - `dialogue_style: enum` — tone/word-choice table id
  - `voice: { voice_id, pitch: 0–1, speed: 0–1 }`
Physique Lab mapping:
  - Owns: new personality-data module (see teardown §7, module 9)
  - Has: not claimed — treat as missing until proven
  - Missing: personality table as JSON data (add a row = add a
    personality, no code change) + reaction test scene (acceptance:
    swap personality on the same character, reactions change, looks
    do not).

### P-L2 — Relationship / affinity meter
Plain words: a simple meter that goes up when you spend good time
with someone and down when you ignore them, and unlocks new
reactions as it grows.
Parameters:
  - `affinity: 0–100`
  - `thresholds: list` — levels at which new reactions unlock
  - `gains: list` — which actions add or remove points, and how many
Physique Lab mapping:
  - Owns: future life-sim screen (not a current lab)
  - Has: nothing claimed — pattern only, do not present as built
  - Missing: whole pattern (acceptance, when built: do a listed
    action, meter moves by the listed amount, unlock appears at its
    threshold).

### P-L3 — Daily schedule / location (where + when)
Plain words: characters are in different places at different times
— classroom in the morning, park in the afternoon — and you go to
them.
Parameters:
  - `schedule: list` — each `{ character_id, time_range, location_id }`
  - `locations: list` — stages the schedule can point to
  - `current_time: seconds | clock`
Physique Lab mapping:
  - Owns: future life-sim screen + stage library
  - Has: nothing claimed — pattern only
  - Missing: whole pattern (acceptance, when built: advance the
    clock, character's location follows the schedule).

### P-L4 — Gift / favour (give → reaction → memory)
Plain words: give someone something they like, they react well and
remember it; give them something they hate, they remember that too.
Parameters:
  - `item_id: id`
  - `likes: list` — item tags the character likes / dislikes
  - `reaction_id: enum` — reaction played on giving
  - `memory: list` — past gifts, kept per character
Physique Lab mapping:
  - Owns: future life-sim screen + collection lab (items)
  - Has: collection lab exists (per task brief)
  - Missing: likes/dislikes tables + memory list + gift reaction
    (acceptance, when built: give a liked item twice — second
    reaction notes it is not the first time).

---

## E. Fight patterns

> Note: fight patterns are included because the catalogue brief asks
> for them, as reusable patterns for Physique Lab's wider game work
> (e.g. action poses and staged action sequences in Studio). They are
> pattern-only; no fight system is claimed as built in Physique Lab.

### P-F1 — Pose-vs-pose (staged action, not simulation)
Plain words: an action scene is two poses facing each other — an
attacker mid-swing, a defender mid-dodge — frozen or played as a
short clip. You stage it like a photo, not like a real fight engine.
Parameters:
  - `attacker_pose_id: id`, `defender_pose_id: id`
  - `distance: number`, `facing_angle: number`
  - `impact_frame: seconds` — the moment the "hit" lands in the clip
  - `reaction_id: enum` — flinch / dodge / block, as a pose + face
Physique Lab mapping:
  - Owns: studio lab (pose library) + timeline
  - Has: pose/mocap pieces exist separately (per task brief)
  - Missing: paired-pose staging + impact-frame marker on the
    timeline (acceptance: stage a pair, play the clip, impact lands
    on the marked frame).

### P-F2 — Hit reaction (flinch as face + pose + camera shake)
Plain words: when a hit lands, three things happen at once — the
body flinches, the face reacts, and the camera gives a tiny shake.
Parameters:
  - `flinch_pose_id: id`, `flinch_face_id: id`
  - `shake: { strength: 0–1, duration_seconds: number }`
  - `recover_seconds: number` — time back to the idle pose
Physique Lab mapping:
  - Owns: studio lab (face + pose + camera)
  - Has: pieces exist separately; combined reaction does not
  - Missing: one "hit reaction" trigger that fires all three channels
    together (acceptance: trigger once, body + face + camera all react,
    then recover).

### P-F3 — Action timeline (attack → impact → recover)
Plain words: a fight move is a tiny timeline with three beats:
wind up, hit, get back to ready. Each beat is just keyframes.
Parameters:
  - `beats: list` — each `{ name, start_seconds, pose_id, face_id }`
  - `loop: bool` — practice loop vs. play once
Physique Lab mapping:
  - Owns: studio lab (timeline)
  - Has: mocap playback exists (per task brief)
  - Missing: beat markers + named beat list on the timeline
    (acceptance: a move with 3 named beats scrubs beat by beat).

---

## F. Studio patterns (the core of this catalogue)

### P-S1 — Workspace scene graph (the list IS the scene)
Plain words: everything in the picture is an item in a list. Move,
hide, copy, or delete from the list and the picture follows.
Parameters:
  - `nodes: list` — each `{ id, kind, name, parent_id, visible: bool,
    transform: { position, rotation, scale } }`
  - `kinds: enum` — `character | map | prop | light | camera | folder`
  - `operations: list` — rename, reparent, duplicate, hide/show, delete
Physique Lab mapping:
  - Owns: studio lab
  - Has: not claimed — treat as missing until proven
  - Missing: full scene-graph panel (acceptance: build a scene from
    the panel alone — add, group, duplicate, hide — and the viewport
    matches the panel at every step).

### P-S2 — Pose library (save a pose, reuse it on anyone)
Plain words: bend a character into a great pose, save it with a
name and tags, put the same pose on someone else later.
Parameters:
  - `pose: { joints: { bone: quat }, hands: {}, gaze: {} }`
  - `tags: list`, `thumbnail`
  - `retarget: enum` — `same_rig | mapped_bones` (different bodies
    need a bone map; a pose that does not map must say so, not
    silently deform)
Physique Lab mapping:
  - Owns: rig lab + save lab
  - Has: rig + save labs exist (per task brief)
  - Missing: pose library UI + bone-map check (acceptance: save a
    pose on Adri, apply it to original Kiriko, no broken limbs, and
    a deliberately unmapped rig reports the gap by name).

### P-S3 — FK then IK (two ways to bend the same joints)
Plain words: turn joints one by one when you want control, or grab
a hand or foot and let the arm or leg follow when you want speed.
Switching ways must never snap the pose.
Parameters:
  - `mode: enum` — `fk | ik | fk+ik`
  - `ik_targets: list` — each `{ bone, target_position, enabled: bool }`
  - `preserve_on_switch: bool` — always true: copy current pose
    across the switch
Physique Lab mapping:
  - Owns: rig lab
  - Has: rig editing exists (per task brief)
  - Missing: IK targets + pose-preserving switch + hand-preset-to-FK
    copy step (acceptance: preset → FK tweak → IK move → FK again,
    no snap at any switch).

### P-S4 — Face channel (face is not pose)
Plain words: the face gets its own sliders and its own save, so any
face goes on any pose.
Parameters:
  - `blendshapes: { name: 0–1 }` — brow, eye, mouth, blush, etc.
  - `eye_look: { direction, target_id | null }`
  - `face_preset_id: id | null` — resolves to a weight vector at save
Physique Lab mapping:
  - Owns: face lab + save lab
  - Has: face + faceparams labs exist (per task brief)
  - Missing: Studio-side face editor + separate face saves
    (acceptance: same pose, three different faces, each saved and
    reloaded on its own).

### P-S5 — Three-light rig (key / fill / rim)
Plain words: one main light, one soft light to fill shadows, one
light behind to outline the character. In that order, every time.
Parameters:
  - `key: { position, colour, intensity, shadow: bool }`
  - `fill: { position, colour, intensity }`
  - `rim: { position, colour, intensity }`
  - `preset_id: id` — saved rig, reusable across scenes
Physique Lab mapping:
  - Owns: studio lab (light panel)
  - Has: not claimed — treat as missing until proven
  - Missing: three-light preset + per-light panel + keyframeable
    lights (acceptance: preset lights a favourite correctly from
    front, side, and back — screenshot each).

### P-S6 — Stage + prop + attach (room, furniture, hold this)
Plain words: pick a room, add furniture and objects, and stick an
object to a hand so the character holds it.
Parameters:
  - `map_id: id`, `map_variant: enum` — e.g. day / evening / night
  - `props: list` — each `{ prop_id, transform, parent_bone | null }`
  - `attach: { prop_id, bone, keep_world_transform: bool }`
Physique Lab mapping:
  - Owns: studio lab (stage/prop library)
  - Has: collection lab exists (per task brief)
  - Missing: stage library + prop nodes + attach/detach
    (acceptance: attach a prop to a hand, move the hand, prop
    follows; detach, prop stays where it was).

### P-S7 — Timeline (values over time, with cuts)
Plain words: pick a moment, set a value, pick a later moment, set a
different value — the app fills in between. A stepped curve means
"cut instantly" instead of gliding.
Parameters:
  - `tracks: list` — each `{ object_id, property, keys: list }`
  - `key: { t: seconds, value, curve: curve }`
  - `playback: { playing: bool, time: seconds, loop: bool }`
  - `bake: { source: pose_or_animation_id }` — turn a preset into
    editable keyframes
Physique Lab mapping:
  - Owns: studio lab (timeline) + mocap lab (playback)
  - Has: mocap playback exists (per task brief)
  - Missing: timeline UI, per-property tracks, three curves, bake
    (acceptance: 10-second clip with a pose change, a face change,
    and a camera cut, playing on the phone build).

### P-S8 — Replace character (same place, same pose, new person)
Plain words: swap the actor without rebuilding the scene — the new
character stands where the old one stood, in the same pose.
Parameters:
  - `old_character_id: id`, `new_character_id: id`
  - `keep: list` — `pose | face | parent | transform` (all, by default)
Physique Lab mapping:
  - Owns: studio lab
  - Has: not claimed — treat as missing until proven
  - Missing: replace operation (acceptance: replace a character
    mid-scene; pose, parent, and camera framing are unchanged).

### P-S9 — Capture (still + clip, UI hidden)
Plain words: one button takes a clean picture or a short video from
the camera you framed, with all menus hidden.
Parameters:
  - `kind: enum` — `still | clip`
  - `camera_id: id`, `resolution: enum`, `clip_seconds: number`
  - `hide_ui: bool` — always true for capture
Physique Lab mapping:
  - Owns: showcase lab
  - Has: showcase lab exists (per task brief)
  - Missing: proof that capture hides UI and uses the active camera
    (acceptance: capture from a saved camera slot, output matches
    that framing, no menus visible).

---

## G. Cross-cutting patterns (apply to every pattern above)

### P-X1 — Recipe, not blob (data is numbers + ids)
Plain words: a save is a recipe card — numbers and names — not a
copy of the whole model. Recipes stay small and work on the phone.
Parameters:
  - `format_version: number`
  - `references: list` — asset ids only, never asset bytes
  - `values: object` — numbers, colours, enums
Applies to: every save in P-M4, P-S2, P-S4, P-S7.

### P-X2 — Copy, don't share (editing a copy never touches the original)
Plain words: when you load something to edit, you edit a copy.
The original only changes when you press Save on it by name.
Applies to: character recipes in Studio, poses applied to a new
character, outfit copies from P-M5.

### P-X3 — Named gap, never silent drop
Plain words: if something is missing — a hair style, a prop, a
pose — the app says its name and keeps the rest working, instead of
quietly deleting it or crashing.
Parameters:
  - `missing: list` — each `{ kind, id_or_name, where_used }`
Applies to: every loader in this catalogue.

### P-X4 — No dead stubs (a button that does nothing does not ship)
Plain words: if a control is on screen, it works, and there is a
screenshot or video proving it. Otherwise it is not on screen yet.
Applies to: every pattern in this catalogue. This is the standing
Physique Lab build rule, restated as a pattern so other workers can
check against it.

---

## Pattern index (quick reference)

| ID | Pattern | Physique Lab home | Status in this doc |
|---|---|---|---|
| P-M1 | Boot → Menu → Character Select | main-menu lab | Has (confirm Continue) |
| P-M2 | Settings, grouped | main-menu lab | Has screen; grouped layout missing |
| P-M3 | Pause, exact resume | main-menu lab | Has screen; exact-resume proof missing |
| P-M4 | Save/Load browser | save lab | Has screens; 4 kinds missing |
| P-M5 | Character Select card | main-menu + collection | Has; edit/duplicate proof missing |
| P-H1 | Minimal HUD | main-menu + studio | Has HUD; per-context sets missing |
| P-H2 | Gizmo mode switch | studio + rig | Missing (phone switch) |
| P-H3 | Context readout | studio | Missing |
| P-H4 | Undo / Redo | studio + maker | Missing |
| P-C1 | Orbit camera | studio + showcase | Has viewing; saveable state missing |
| P-C2 | Frame-selected | studio | Missing |
| P-C3 | Saved camera slots | studio | Missing |
| P-C4 | Object camera | studio + rig | Missing |
| P-C5 | Camera track + cut | studio + mocap | Missing |
| P-L1 | Personality as data | new personality module | Missing |
| P-L2 | Affinity meter | future life-sim | Pattern only |
| P-L3 | Schedule / location | future life-sim | Pattern only |
| P-L4 | Gift / favour | future life-sim + collection | Pattern only |
| P-F1 | Pose-vs-pose staging | studio + timeline | Pattern only |
| P-F2 | Hit reaction | studio | Pattern only |
| P-F3 | Action timeline | studio + timeline | Pattern only |
| P-S1 | Workspace scene graph | studio | Missing |
| P-S2 | Pose library | rig + save | Missing library UI |
| P-S3 | FK then IK | rig | Missing IK + safe switch |
| P-S4 | Face channel | face + save | Missing Studio side |
| P-S5 | Three-light rig | studio | Missing |
| P-S6 | Stage + prop + attach | studio | Missing |
| P-S7 | Timeline | studio + mocap | Missing UI/curves/bake |
| P-S8 | Replace character | studio | Missing |
| P-S9 | Capture | showcase | Missing proof |
| P-X1 | Recipe, not blob | all saves | Rule for rebuild |
| P-X2 | Copy, don't share | all editors | Rule for rebuild |
| P-X3 | Named gap, never silent drop | all loaders | Rule for rebuild |
| P-X4 | No dead stubs | everything | Standing build rule |

---

## What could NOT be verified

- Exact Koikatsu slider names/ranges, the full 30-personality list,
  and Studio internal save details: pattern-level only, per the
  companion teardown §8. No pattern above depends on those details.
- Physique Lab "Has" entries are taken from the task brief (PWA,
  24 labs, main-menu lab, favourites list), not independently
  re-verified in this session. Anything marked "Has" still needs its
  stated acceptance check before it counts as done.
- Life-sim (P-L2–P-L4) and fight (P-F1–P-F3) patterns are reusable
  patterns for future work, not claims that Physique Lab has those
  systems today.
