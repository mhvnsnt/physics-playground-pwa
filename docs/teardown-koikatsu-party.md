# Teardown: Koikatsu Party — Maker + Studio (lawful route only)

> **Lawful-route banner — read first.**
> This doc is a *pattern* teardown, not a copy. It describes, in plain words
> and then in technical terms, how the Maker (character creator) and Studio
> (scene / photo / animation tool) *behave from the user's point of view*,
> so Physique Lab can rebuild the same *ideas* with its own code, its own
> models, and its own data files.
>
> It does **NOT** copy, extract, reproduce, or describe how to obtain any
> commercial game file, code, art, mesh, texture, animation, or voice line.
> It does **NOT** describe downloading game files, repacks, cracked builds,
> or character-card files from the game, and it does **NOT** claim any game
> file was extracted. Anything that looks like a game-internal file name,
> folder, or byte layout is deliberately left out: only the *pattern* of
> what a save has to contain is described (see §5).
>
> Koikatsu Party is an adult game by Illusion (Steam release 2019). This
> teardown covers only the creative tools — Maker and Studio — at pattern
> level. Physique Lab is a private, personal-use project with its own
> adult models; nothing here is published, shared, or sold.

**Date written:** 2026-11-03
**Sources used:** public web write-ups of Maker / CharaStudio behaviour
(official store description: 300+ adjustable settings, 30 personality
archetypes; community beginner guides to CharaStudio posing, FK/IK,
cameras, maps, items, and workspace organisation). Exact slider counts
and internal defaults were **not** verified against the game itself and
are flagged as unverified where they matter (§8).
**Companion file:** `../patterns-studio.md` — the reusable pattern
catalogue (menu, HUD, camera, life-sim, fight, studio), each pattern
with name, parameters, and Physique Lab mapping.

---

## 0. Plain-words summary (start here)

Think of Koikatsu Party as two tools in one box:

1. **Maker = the doll factory.** You build one character at a time:
   pick a face, shape it with sliders, pick hair in pieces, shape the
   body, dress it in layers, give it a personality and a voice, then
   save that whole recipe as one character preset. Later you can load
   that preset, change one thing, and save it again.
2. **Studio = the dollhouse + camera + film set.** You put one or more
   finished characters on a stage (a room, a beach, an empty void),
   bend them into poses joint by joint or from a pose list, change
   their faces, add chairs / props / lights, move the camera, save
   that camera angle, and either take a still picture or keyframe a
   short moving sequence.

The big lesson for Physique Lab is **separation**:

- A *character* is just numbers (sliders) + choices (which hair, which
  shirt, which personality). It is not a new mesh each time.
- A *scene* is just a list: which characters, where each one stands,
  how each joint is bent, which lights, where the camera is.
- A *pose* and a *face* are also just numbers, saved separately, so
  the same pose can be put on a different character.

If Physique Lab keeps those three things separate — character recipe,
scene list, pose/face recipe — everything else (undo, save/load,
phone version, sharing a look without sharing a model file) gets easy.
If they get tangled together, every save becomes a heavy, fragile blob.

---

## 1. What the game is, in one paragraph

Koikatsu Party (Illusion, 2019, PC / Steam) is a 3D anime-style
life-sim / romance game built around its character creator. The
official description advertises "over 300 adjustable settings" for
character creation, a wide range of face options (shape, size,
position, contours), separately adjustable hair sections, general and
specific body shaping, colour / outline / lighting options, and
30 unique personality archetypes that change how a character talks
and reacts. Alongside the story / school-life mode, it ships a
separate tool, **CharaStudio**, for posing characters, building
scenes, and making pictures and short animations. The western Steam
release focuses on Maker + story; Studio is the creative sandbox
around it. This doc treats Maker and Studio as the two halves to
learn from, not the story mode or any adult interaction mechanics,
which are out of scope for this teardown.

---

## 2. Maker — step by step, screens in order

Plain words first, then the technical reading of each step. The order
below is the order a user actually works in: identity → face → hair →
body → clothes → personality → save. A rebuild must keep this order
and must never leave a step as an empty button.

### Step 0 — Start / load / new

- **What the user sees:** a character list / browser. Pick an existing
  character to edit, or start from a default character.
- **Plain words:** you never start from nothing — you start from a
  complete person and change them. That is why editing feels fast.
- **Technical:** the editor loads a full parameter set into memory
  (every slider at a default value), then applies the chosen preset
  on top. "New" = defaults; "Load" = preset values replace defaults
  field by field. A rebuild needs the same rule: *load = patch values,
  never rebuild the mesh from scratch* (see the no-regeneration rule
  already in Physique Lab: load the original file as-is first).

### Step 1 — Identity / profile

- **Controls:** name, and profile fields such as birthday / traits /
  preferences (exact field list varies by version — not verified here).
- **Plain words:** who is this person, on paper.
- **Technical:** plain text + enum fields, stored with the character
  recipe. They do not change the mesh; they feed dialogue / sorting /
  display. In a rebuild these are a small `profile` object, validated
  as text, never used as a file path.

### Step 2 — Face

This is the deepest tab. Work top-down: overall head, then eyes,
eyebrows, nose, mouth, ears, skin/makeup.

| Area | Sliders / controls (pattern level) |
|---|---|
| Head / face shape | Face shape preset, jaw width, cheek width/height, chin shape, forehead, overall head size, face depth |
| Eyes | Eye shape preset, eye size (width/height), eye spacing, eye height/angle, iris size, iris colour (left/right independently in the original — pattern: per-eye colour), eyelid openness, eyelash length/curl, eyebrow shape, eyebrow thickness/angle/position |
| Nose | Nose shape preset, nose size, bridge height, tip shape, nostril width |
| Mouth | Mouth shape preset, mouth width/height, lip thickness (upper/lower), lip colour/gloss, teeth visibility |
| Ears | Ear shape preset (including pointed / fantasy shapes in the original), ear size/angle/position |
| Skin / makeup | Skin colour/tone, blush colour/strength/position, eyeshadow, lipstick colour/opacity, moles / marks (position, size), face outline colour/thickness, shading options |

- **Plain words:** every feature gets *shape + size + position*,
  not just "pick one of five faces". That is why two characters can
  share a preset and still look different.
- **Technical:** each slider is a morph / blend-shape weight or a
  bone-scale/offset, typically normalised to 0–1 or −1–+1, applied to
  a base head mesh. Colour controls are RGB + opacity. The rebuild
  equivalent is Physique Lab's existing `face` and `faceparams` labs:
  one named morph per slider, clamped, with a live preview. No slider
  may exist in the UI without a morph behind it — that is the
  definition of a dead stub, and it is banned by the standing build
  rule.

### Step 3 — Hair

- **Controls:** hair split into sections — front, back, side, plus
  extensions / ahoge (the stray strand on top). Each section has its
  own style list, colour, gradient, gloss, and length/position tweaks.
- **Plain words:** you do not pick "a hairstyle" as one lump. You pick
  a fringe, a back, and side pieces separately, so you can mix them.
- **Technical:** hair = several attachable mesh groups, each with its
  own material (base colour, highlight colour, gradient) and its own
  physics bones (sway chains) where applicable. Colour is per-section,
  not global. Rebuild: hair is a *set of slots* (`hair_front`,
  `hair_back`, `hair_side_l`, `hair_side_r`, `hair_ahoge`), each slot
  holding a style id + colour set. Empty slot = no mesh, not a broken
  mesh.

### Step 4 — Body

| Area | Sliders / controls (pattern level) |
|---|---|
| Overall | Height, head-size ratio, overall build / body-type preset, proportions |
| Torso | Chest/bust size and shape, waist width, hip width, shoulder width, back / posture |
| Limbs | Arm thickness/length, forearm, hand size, leg thickness/length, thigh/calf, foot size |
| Detail | Skin tone, body texture preset (e.g. smooth/plump variants in the original), muscle / softness impression, nail colour, body outline / shading options |

- **Plain words:** general sliders first (tall/short, slim/curvy),
  then specific ones (waist only, hips only). Users shape the
  silhouette before the detail.
- **Technical:** body sliders are morph weights on a base body mesh
  plus bone-scale for height/limb length. Bust/hip/waist morphs must
  be independent (changing one must not silently drag another), and
  clothing must follow the same morphs or it will clip — the classic
  failure mode. Rebuild: Physique Lab's `morph` lab is the home for
  this; every body slider needs a morph target on the base mesh AND
  a matching response on fitted clothing, or the slider is not done.

### Step 5 — Clothes / outfits / accessories

- **Controls:** outfit "coordinates" — a full outfit saved as one set.
  Layers roughly: top, bottom, underwear/inner, shoes, outerwear,
  plus accessories (hat, glasses, earrings, bags, etc.). Each item has
  colour, pattern, material (gloss/matte/metallic impression), and
  transparency options; accessories have position / rotation / scale
  and an attach point (head, hand, waist, etc.).
- **Plain words:** clothes are stacked in layers, and an outfit is a
  saved stack. You can swap the whole stack in one tap, or change just
  the shoes.
- **Technical:** an outfit = ordered list of item ids, each with
  material overrides and a visibility state. Community write-ups
  describe clothing states roughly as dressed / half / undressed for
  scene work; the rebuild should model this as an explicit
  `clothing_state` per layer (0/1/2 or named states), not as deleting
  meshes. Accessories = items parented to a bone with a local
  transform (position/rotation/scale). Rebuild: outfit = JSON list,
  each entry `{ slot, item_id, colours, pattern, material, state }`.
  Missing item id = show a named placeholder entry in the list, never
  crash and never silently drop the slot.

### Step 6 — Personality / voice

- **Controls:** one of 30 personality archetypes (examples named in
  public descriptions: tsundere, tomboy, shy, outgoing — the full list
  of 30 is **not** reproduced here and was not verified), plus voice
  type selection, and preference / sensuality-style settings that
  feed dialogue and reactions.
- **Plain words:** personality is a *behaviour preset*, not a slider.
  Picking it changes how the character talks and reacts, not how she
  looks.
- **Technical:** personality = an enum id that selects a dialogue /
  reaction table (tone, word choice, blush/react thresholds, gesture
  tendencies). Voice = a voice-bank id + pitch/speed modifiers.
  Rebuild: `personality_id` + `voice_id` are data, not code branches.
  Adding a new personality must mean adding one data row, not editing
  the dialogue engine. Physique Lab does not yet have a dialogue /
  reaction engine — that is a gap (§6), and it must be built as data
  tables first, not as hard-coded lines per character.

### Step 7 — Preview, test, save

- **Controls:** rotate the character, zoom, change the preview pose /
  expression, toggle outfit layers, then save.
- **Plain words:** you check the character moving and from all sides
  *before* you save, not after.
- **Technical:** preview = the same renderer as the editor, with a
  temporary pose/expression override that is NOT saved into the
  character unless the user says so. Save = write the parameter set
  (§5) + a preview thumbnail rendered at save time. Save must be
  atomic (write temp, then replace) so a crash cannot leave a
  half-written character. Rebuild acceptance: save → close → reopen →
  identical sliders, identical look, byte-stable thumbnail.

---

## 3. Studio (CharaStudio) — step by step, screens in order

Studio starts empty and scary (a black viewport). The working order
that community guides converge on is:

### Step 0 — Empty stage

- **What the user sees:** a 3D viewport, a top "Add" menu, and a
  "Workspace" panel on the side listing everything in the scene.
- **Plain words:** the Workspace list *is* the scene. If it is not in
  the list, it is not in the picture.
- **Technical:** scene = an ordered object tree (groups/folders +
  leaf objects). Every object has: id, type, name, visible flag,
  transform (position/rotation/scale), and a parent. Folders group
  objects so a whole group can be moved, hidden, or duplicated at
  once. Rebuild: the Workspace panel is not decoration — it is the
  scene-graph editor, and it must support rename, reparent,
  duplicate, hide/show, and delete for every node type.

### Step 1 — Add characters

- **Flow:** Add → Girls (characters) → pick a saved character →
  confirm. The character appears in a default standing pose.
- **Plain words:** you cast your actors first, then you direct them.
- **Technical:** adding a character = instantiating its recipe
  (character parameters + base rig) as a new scene node, with its own
  pose state independent of the saved character. Editing a pose in
  Studio must never overwrite the saved character recipe unless the
  user explicitly saves back to the character. This copy-vs-reference
  rule is the single most important Studio data rule.

### Step 2 — Pose: presets, then FK, then IK

Three layers, in this order:

1. **Pose / animation presets.** Anim menu → Animations → browse
   categories → pick a pose. The character snaps to it. This is the
   fast path and the one most users live in.
2. **FK (forward kinematics) — joint by joint.** Select a bone
   (shoulder, elbow, wrist, finger, spine, skirt joints, etc.) and
   rotate it. Parent moves carry children. Hand presets set finger
   curls as a group; individual finger rotation is then fine-tuned
   by hand. A "copy current hand to FK" step matters: if you turn on
   finger FK without copying the preset hand first, the hand snaps
   back to the preset when FK engages.
3. **IK (inverse kinematics) — drag the end, the arm follows.**
   Move a hand or foot target and the elbow/knee solves itself.
   Gaze is its own control: front / follow camera / avert / look at
   a movable target node / freeze.

- **Plain words:** presets get you 90% there, FK fixes the last 10%
  joint by joint, IK lets you grab a hand and put it where you want
  without doing the maths.
- **Technical:** a pose = a full joint-rotation set (quaternions or
  Euler angles per bone) + root transform + hand/finger state +
  gaze state. FK and IK are two *views* over the same joint set, and
  switching between them must preserve the current pose (copy
  FK→IK and IK→FK on switch, with an explicit "reset" that returns to
  the preset, never a silent snap). Physique Lab's `rig` lab is the
  home for this; the gap is a pose-preset library + IK targets +
  gaze targets (§6).

**Studio hotkey pattern** (from community guides, for the pattern
catalogue — rebuild maps these to touch, §7):
Q = show/hide bone nodes; W/E/R = move / rotate / scale gizmo;
F = move camera to selected object; C = move selected object to
camera; Ctrl+D = duplicate; Z = undo; camera reset / zoom keys;
F11-class key = screenshot. The *pattern* is: one key per gizmo mode,
one key per "go to" direction, undo always available. A phone rebuild
must give the same six actions as on-screen buttons, not hide them
behind a menu.

### Step 3 — Face in Studio (independent of pose)

- **Controls:** Anim → Kinematics → Brows / Eyes / Mouth, plus
  blend-shape / expression sliders in advanced panels. Expression
  presets exist, but animation needs the individual blend-shape
  values keyframed, not just the preset name.
- **Plain words:** the face is not part of the pose. You can put any
  face on any pose.
- **Technical:** expression = a vector of blend-shape weights
  (brow raise/lower, eye open/close, mouth open/smile/frown, blush,
  etc.) + eye-look direction. Pose and expression are separate
  channels in the same keyframe. Rebuild: never store "expression
  preset name" alone — store the resolved weight vector, so a scene
  still looks right if the preset list changes.

### Step 4 — Stage: maps, items, props, attach

- **Add → Map:** pick a setting (room, school, outdoors, etc.).
  Maps have properties: time-of-day variants (day/evening/night
  where offered), toggleable set dressing, and a movable/rotatable
  placement.
- **Add → Item:** pick a prop (furniture, food, weapons, everyday
  objects, etc.). Items have their own transform and can be
  duplicated.
- **Attach:** pick an item, pick a character bone (e.g. right hand),
  attach. The item then follows that bone. Detach returns it to
  world space at its current transform.
- **Plain words:** the map is the room, items are the furniture,
  attach is "hold this".
- **Technical:** map = environment node (geometry + lights +
  sky/time variant + collision-ish placement bounds, pattern only).
  Item = scene node with mesh/material reference + transform.
  Attach = reparent item node under a bone node, keeping world
  transform at attach time. Rebuild: props must be real scene nodes
  (selectable, movable, hideable), not baked into the background
  image.

### Step 5 — Lights and camera

**Lights:**

- Key light (main, casts the defining shadows), fill light (softens
  shadows), rim/back light (separates the character from the
  background). Map lights can also be added and driven from the
  animation panel. Light properties: position, rotation, colour,
  intensity, shadow on/off.
- **Plain words:** three lights, in that order, beat ten random
  lights. Put the main light first, then fill, then rim.

**Camera — two kinds:**

1. **Viewport camera (free camera).** Left-drag = orbit around the
   focal point; right-drag = zoom (dolly); both buttons = pan the
   focal point. This is the camera you work with.
2. **Saved cameras.** Numbered slots (1–10 in the original's
   pattern) — frame a shot, press Save on a slot, recall it later.
   Plus **object cameras**: cameras that live in the Workspace as
   objects, can be parented to a character or item, and can be
   animated. Object cameras are what make moving shots possible.
- **Plain words:** the free camera is your eyes while you work;
  saved cameras are your photographs; object cameras are your film
  cameras that can ride along with a character.
- **Technical:** a camera = position + look-target (or quaternion) +
  field of view + near/far + optional parent node. A saved camera
  slot = a stored camera struct. An object camera = a scene node
  with a camera component, so it participates in parenting,
  keyframing, and the Workspace list like any other object. Rebuild:
  Physique Lab needs all three (free orbit + saved slots + parented
  object cameras) — currently it has orbit-style viewing only, and
  saved/object cameras are a gap (§6).

### Step 6 — Animate: timeline, keyframes, curves

- **Flow:** open the timeline, move the playhead, set a pose/face/
  camera/light value, add a keyframe; move the playhead, change the
  value, add another keyframe; play. Values between keyframes are
  interpolated.
- **Controls that matter:**
  - Per-object, per-property keyframes (a hand can move while the
    camera stays still).
  - Interpolation curves: smooth by default; a "stairs" / stepped
    curve makes a cut instant (camera cuts use this — a camera
    angle must not glide when the user wants a cut).
  - Play / pause / scrub, loop, timeline zoom, keyframe copy/paste.
  - Sound is a separate track in advanced setups and is **not**
    frame-locked to the timeline in the original's plugin pattern —
    the rebuild must not promise sample-accurate lip-sync until it
    can prove it (see §8, unverified).
- **Plain words:** animation is just "this value here, that value
  there, fill in between". The curve choice is the difference
  between a smooth move and a hard cut.
- **Technical:** timeline = list of tracks; each track = one
  (object, property) pair; each track = sorted keyframes
  `{ time, value, curve }`. Curves: linear, smooth (ease), stepped.
  Playback = evaluate every track at current time, apply to scene.
  Bake = sample an animation preset into timeline keyframes so it
  can be edited (the "bake a preset, then adjust" pattern). Rebuild:
  timeline data must be plain JSON (times in seconds, values as
  numbers/vectors), never a binary blob the user cannot inspect.

### Step 7 — Save scene, save pose, save face, screenshot

- **Save scene:** the whole Workspace list + all poses + cameras +
  lights + map + timeline, as one scene file.
- **Save pose / face separately:** a pose library entry (joint set +
  hand state) and a face library entry (blend-shape vector), each
  taggable / searchable. This is what lets one pose be reused across
  characters and scenes.
- **Screenshot:** render the current camera view at chosen
  resolution, with UI hidden. (Original's F11-class screenshot key
  is a pattern, not a feature to copy verbatim.)
- **Replace character:** select a character in the Workspace, pick a
  different character in Add, press Change — the new character takes
  the old one's place, pose, and parent. This is a first-class
  operation, not "delete and redo".
- **Plain words:** save the scene, save the pose, save the face —
  three different saves, three different reuses.

---

## 4. Camera behaviour, collected

| Situation | Behaviour (pattern) |
|---|---|
| Orbit | Drag rotates camera around a focal point; focal point stays put |
| Zoom / dolly | Scroll / drag moves camera toward/away from focal point; FOV does not change (dolly, not zoom-lens, unless FOV is animated separately) |
| Pan | Drag moves focal point + camera together; framing slides |
| Go to object (F pattern) | Camera jumps so the selected object is framed; focal point = object position |
| Object to camera (C pattern) | Selected object moves to the camera's focal point; camera does not move |
| Reset | One action returns camera to a known default framing |
| Saved slot | Recall restores position + target + FOV exactly |
| Object camera | Camera is a scene node; parenting it to a hand/head makes it follow that bone; keyframing it makes a moving shot |
| Timeline camera | Camera position/target/FOV are keyframeable tracks like any other property; stepped curve = cut |

**Phone translation (Physique Lab rule, from the standing phone
preference):** tap = select; one-finger drag = orbit; pinch = dolly;
two-finger drag = pan; double-tap = go-to-object. Every mouse/keyboard
Studio action in §3 must have a visible touch equivalent — no
hidden gestures, no keyboard-only feature on the phone build.

---

## 5. Data flow + save-format *pattern* only

This section describes **what kind of information** a save must hold
for the features above to work. It does **not** describe any real
game file format, byte layout, chunk, or internal field name, and it
must not be used to read, write, or convert any commercial game file.

```
User action                →  In-memory state              →  Saved form
─────────────────────────      ──────────────────────────      ─────────────────
Move a Maker slider        →  morph weight 0–1            →  character recipe:
                                                              { profile, face{}, body{},
                                                                hair{}, clothes[], personality_id, voice_id }
Pick a Studio pose         →  joint rotations             →  pose recipe:
                                                              { joints{}, hands{}, gaze }
Change a face in Studio    →  blend-shape weights         →  face recipe:
                                                              { blendshapes{}, eye_look }
Place a prop / light       →  scene node + transform      →  scene file:
Move a camera              →  camera struct               →    { nodes[], cameras[],
Save a camera slot         →  stored camera struct               lights[], map, timeline{} }
Add a timeline keyframe    →  (object, property, time)    →  timeline:
                                                              { tracks: [{ object, property,
                                                                             keys: [{t, value, curve}] }] }
Press screenshot           →  rendered frame              →  image file (render output only)
```

**Rules the pattern implies (rebuild must obey all of them):**

1. **Character recipe ≠ scene.** A scene references characters by
   recipe id + its own pose override. Editing a scene pose never
   rewrites the character recipe.
2. **Pose ≠ character, face ≠ pose.** All three are separately
   loadable, saveable, and reusable.
3. **Everything is numbers + ids.** No mesh, texture, or audio bytes
   inside a recipe/scene file — only references (ids) to assets the
   app already owns. That keeps saves small, diffable, and portable
   to the phone build.
4. **Thumbnail is render output, not data.** A character/scene
   preview image is generated at save time and stored alongside the
   recipe for browsing. It is never parsed back into parameters.
   (This is the pattern-level reading of the original's
   "card = picture + data" idea, stated without describing how any
   real card file is structured.)
5. **Atomic saves + version field.** Every recipe/scene file carries
   a `format_version` and is written via temp-file-then-replace.
   An older file loads with defaults for missing fields; an unknown
   future version refuses cleanly with a named error, never a crash.
6. **Missing asset = named gap, not silent drop.** If a referenced
   hair/clothes/prop id is not installed, the loader lists it by
   name in the UI and keeps the rest of the character/scene intact.

---

## 6. What Physique Lab already has vs. what is missing

**Already has (as supplied for this teardown — see §8 for the
verification note):**

- Physique Lab PWA with 24 labs, including morph, face, faceparams,
  rig, mocap, collection, save, and showcase labs.
- A main-menu lab with boot screen, main menu, character select,
  HUD, settings, save/load, and pause.
- Favourites, in main-screen order: Adri, original Kiriko, Qhala,
  Daldri, Conduit, Melanie Hazelton, then Jessy, Kasumi, Chun-li
  Summer.
- Standing rules that already match this teardown: load the original
  model as-is first (no regeneration), wire up 100% with no dead
  stubs, show real picture/video proof (moving models, not text
  charts), clean professional UI (technical detail only in one
  collapsed section, closed by default — never a terminal-looking
  main view), phone tap + rotate/orbit interaction.

**Missing, mapped to Maker / Studio:**

| # | Missing piece | Maker / Studio source | Physique Lab home |
|---|---|---|---|
| M1 | Full Maker slider set as one ordered flow (identity → face → hair → body → clothes → personality → save) with every slider backed by a morph/material | Maker §2 | morph + face + faceparams labs, unified into one Maker screen |
| M2 | Hair as separate slots (front/back/side/ahoge) with per-slot colour | Maker Step 3 | faceparams / morph labs + model pipeline |
| M3 | Outfit coordinates: layered outfit saved as one set, per-layer state, per-item colours/materials | Maker Step 5 | collection + save labs |
| M4 | Personality as data (30-archetype pattern: id → reaction/dialogue table), voice id + modifiers | Maker Step 6 | New: personality-data lab (data tables, no hard-coded lines) |
| M5 | Studio Workspace scene graph (folders, rename, reparent, duplicate, hide, replace-character) | Studio Steps 0–1 | New: studio lab (scene-graph panel) |
| M6 | Pose library + FK joint editing + IK hand/foot targets + gaze targets, with FK↔IK pose-preserving switch | Studio Step 2 | rig lab + new pose library |
| M7 | Face-in-Studio as blend-shape vector, separate from pose, saveable on its own | Studio Step 3 | face lab + save lab |
| M8 | Maps / stages + props as real scene nodes + bone attach | Studio Step 4 | New: stage/prop library inside studio lab |
| M9 | Three-light rig (key/fill/rim) + map lights, all keyframeable | Studio Step 5 | studio lab (light panel) |
| M10 | Saved camera slots + parented object cameras + timeline camera tracks with stepped (cut) curves | Studio Step 5–6 | New: camera system inside studio lab |
| M11 | Timeline: per-property tracks, keyframes, linear/smooth/stepped curves, bake-preset-to-timeline, play/scrub/loop | Studio Step 6 | mocap lab (playback) + new timeline UI |
| M12 | Three separate saves (character / pose+face / scene) + atomic write + version field + missing-asset report | Studio Step 7, §5 | save lab (extend, do not fork) |
| M13 | Screenshot / video capture from the current camera with UI hidden, delivered in chat as image/video when done | Studio Step 7 | showcase lab |

---

## 7. Own-code rebuild spec (no dead stubs)

**Stack (own code, industry-standard tools only):** Physique Lab PWA
as the shell; Blender (most recent) as the offline authoring /
verification tool for morphs, rigs, and phone GLBs; Unreal Engine
(most recent) as the long-term engine target — **not** Unity, per the
standing correction. The PWA rebuild below comes first because it is
the phone build the user can actually tap; the Unreal target reuses
the same JSON recipes (§5), never a second, incompatible format.

**Module list — every module ships working or it does not ship:**

1. **`maker/` — Maker screen.** One screen, tabs in §2 order.
   Each tab renders sliders from a data table
   (`slider_id, label, min, max, default, morph_or_material`).
   Adding a slider = adding a table row + a morph; the UI builds
   itself from the table, so a slider with no morph is impossible
   to ship by accident. Acceptance: move every slider, see the
   model change live, save, reload, identical.
2. **`studio/` — Studio screen.** Viewport + Workspace panel +
   Add menu + Anim panel + Timeline strip. Workspace is the
   scene-graph editor (§3 Step 0). Acceptance: add 2 characters +
   1 map + 2 props + 3 lights, pose both, save, reload, identical.
3. **`pose/` — Pose engine.** Joint set, FK editor, IK targets
   (hands, feet), gaze targets, hand presets, pose library with
   tags/search. FK↔IK switch preserves pose (copy on switch, §3).
   Acceptance: preset → FK tweak → IK move → back to FK, no snap;
   pose saves and loads onto a different favourite.
4. **`face-studio/` — Expression engine.** Blend-shape vector
   editor + expression presets that resolve to vectors at save
   time. Acceptance: any face on any pose; face saves separately
   from pose.
5. **`camera/` — Camera system.** Free orbit/pan/dolly (mouse +
   touch mapping §4), 10 saved slots, object cameras (parentable,
   keyframeable), FOV track. Acceptance: save 3 slots, parent a
   camera to a character's head, play a timeline that cuts between
   two cameras with a stepped curve.
6. **`stage/` — Maps + props.** Map library (own stages, not copies
   of game maps), prop library, attach-to-bone, per-map time
   variants. Acceptance: attach a prop to a hand, move the hand,
   prop follows; detach keeps world transform.
7. **`lights/` — Light rig.** Key/fill/rim presets + free lights,
   colour/intensity/shadow, keyframeable. Acceptance: three-light
   preset lights a favourite correctly from front, side, and back
   views (screenshot proof each).
8. **`timeline/` — Timeline engine.** Tracks, keyframes, three
   curves, bake-preset, play/scrub/loop, copy/paste keys.
   Acceptance: 10-second sequence with a pose change, a face
   change, and a camera cut, playing back smoothly on the phone
   build.
9. **`personality/` — Personality data.** `personality_id` →
   `{ tone, reaction_thresholds, gesture_tendencies, dialogue_style }`
   as JSON tables; voice = `{ voice_id, pitch, speed }`.
   Acceptance: switching personality changes reactions in a test
   scene without touching any character's look; adding a personality
   is one JSON row.
10. **`save/` — Save system (extend, don't fork).** Character,
    pose, face, and scene files per §5, atomic write, version field,
    missing-asset report, thumbnail rendered at save time.
    Acceptance: corrupt/missing-asset file loads the rest and names
    the gap; old-version file loads with defaults.
11. **`capture/` — Screenshot / video.** UI-hidden render from the
    active camera; still + short clip export. Acceptance: every
    finished module delivers a moving-model video or screenshot in
    chat, not a viewer link, per the standing show-as-done rule.

**Phone interaction (binding, from the standing preference):**
tap = select; drag = orbit; pinch = dolly; two-finger drag = pan;
double-tap = frame selected object; on-screen buttons for gizmo
mode (move/rotate/scale), duplicate, undo, camera slots, and
timeline play. No keyboard-only Studio feature ships on phone.

**UI rule (standing, 2026-11-03):** clean, professional main view.
Technical detail (slider ids, bone names, JSON) goes in ONE
collapsed section, closed by default — never as the main view, and
never in a terminal-looking layout.

**Build order (user order, no stubs):**

1. Maker tabs + save/load (M1–M4, M12-character) → video proof.
2. Studio Workspace + pose + face (M5–M7) → video proof.
3. Stage + lights + cameras (M8–M10) → screenshot proof ×3 views.
4. Timeline + bake (M11) → 10-second clip proof.
5. Personality data + capture polish (M4, M13) → final clip proof.

Each step ends with: working feature + screenshot/video in chat +
per-character check on Adri, original Kiriko, and Qhala first
(favourites order), then the rest. A step with no proof is not done.

---

## 8. What could NOT be verified (do not invent)

- **Exact Maker tab order, exact slider names/ranges, and the full
  list of 30 personalities:** public write-ups agree on the areas
  (face/body/hair/clothes/personality) and on "300+ settings" and
  "30 archetypes", but no verified complete slider catalogue was
  found in public text search. The tables in §2 are therefore
  *pattern-level* (areas + control kinds), not a claimed complete
  catalogue. The rebuild must derive its real slider table from its
  own models' morphs, not from an assumed Koikatsu list.
- **Studio internal save structure:** deliberately not researched
  beyond the pattern in §5. Any claim about a real game's file
  layout would violate the lawful-route rule for this doc.
- **Whether the western Steam release includes Studio, and which
  Studio features need which edition/patch:** community write-ups
  disagree / describe different editions. The rebuild does not
  depend on this — it builds Studio as its own tool either way.
- **Physique Lab's current 24-lab contents and favourite-model
  readiness:** taken as supplied in the task brief for this teardown
  (PWA, 24 labs, main-menu lab, favourites list). Not independently
  re-verified in this session; the parent should confirm lab names
  before M1–M13 are scheduled against them.
- **Timeline audio sync:** community notes say added sound is not
  frame-locked in the original's plugin pattern. The rebuild
  therefore promises no sample-accurate lip-sync until a test proves
  it.
- **No game file was opened, extracted, or inspected for this doc.**
  All behaviour claims come from public descriptions, and anything
  beyond them is labelled pattern or proposal, not fact.
