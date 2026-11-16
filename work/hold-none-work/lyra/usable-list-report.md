# New usable list — per-item report (Lyra / PWA patterns only)

**Plain-language rule first: nothing was downloaded, extracted, copied,
or bought for this report.** No game file, character, animation, or texture
from any title below is in this folder, and none was opened here. What is
pulled in is a *pattern* — a description, in our own words, of how a system
works — rebuilt as an original template Jay can build on. That is the whole
point of the template-first priority: systems and mechanics to build on top
of, not files to chase.

**How to read the verdicts:**
- **Pulled in, pattern-only** = the system idea is described here and rebuilt
  as an original template in `templates/`. No title's files, names, characters,
  or art are used.
- **Skipped, with reason** = the idea is not usable as a pattern here, or it
  needs a fact we do not have yet. Skipped does not mean "try harder to get
  the file" — it means stop at the pattern, or wait for the missing fact.

## Per-item report

### 1. Honey Select 2 — character creation system
- **Verdict: Pulled in, pattern-only.**
- **What is usable as a pattern:** a slider-based character creator:
  body proportions as separate sliders (height, build, proportions per body
  region), face as separate sliders (eyes, nose, mouth, jaw, ears), hair as
  style + colour + length choices, outfit as separate slots (top, bottom,
  shoes, accessories), and a save/load preset as a small list of numbers.
  That slider + preset structure is a common creator pattern, and it is
  rebuilt originally in `templates/character-creation-template.json`.
- **What was NOT pulled in:** no character files, no models, no textures,
  no animation files, no game code, no proprietary slider names or values.
  Nothing was downloaded or extracted, and nothing here will reproduce
  that game's characters.
- **Where it lands:** Unreal `PL_CharacterWheel` / `PL_Lab` creator screen
  (our own sliders, our own models); PWA model menu + lab (preset numbers
  only, no model file on the pattern page).

### 2. Honey Select 2 — skin shader approach
- **Verdict: Pulled in, pattern-only.**
- **What is usable as a pattern:** skin as layered material maps, not one
  flat colour: a base colour map, a roughness map (how shiny / matte each
  area is), a subsurface layer (light passing a little way into skin, so
  ears and thin areas glow slightly in strong light), a normal / bump map
  (fine surface detail without extra geometry), and a separate wetness /
  gloss control that can be turned up or down. That layer list is a
  standard real-time skin-shading pattern, rebuilt originally in
  `templates/skin-shader-template.md`.
- **What was NOT pulled in:** no shader code, no texture files, no skin
  maps from the title. The template names the layers and their controls
  only; Jay's own shader is written from those controls.

### 3. Honey Select 2 — physics mod approach
- **Verdict: Pulled in, pattern-only.**
- **What is usable as a pattern:** soft-body motion as spring chains:
  a chain of points, each pulled back toward its rest position by a spring
  (stiffness) and slowed by damping, with limits so it cannot stretch too
  far, and collision as simple capsules / spheres so the motion does not
  pass through the body. Per-character profiles (stiffness, damping, limit)
  with a safe default fallback. Rebuilt originally in
  `templates/physics-mod-patterns.md` (generic spring-chain pattern).
- **What was NOT pulled in:** no mod files, no mod code, no character
  physics data. The pattern is the spring / damping / limit idea only.

### 4. Koikatsu — character creation system
- **Verdict: Pulled in, pattern-only.**
- **What is usable as a pattern:** the same slider + preset structure as
  item 1, plus two extra pattern ideas: (a) face and body sliders kept
  separate, so a face preset and a body preset can be mixed; (b) accessory
  placement as position / rotation / scale numbers attached to a named
  body point (for example, "attach to head, a little forward"). Both are
  in `templates/character-creation-template.json` as `face_preset`,
  `body_preset`, and `accessories[]` with an `attach_point`.
- **What was NOT pulled in:** no character cards, no models, no textures,
  no studio files, no game code. Nothing was downloaded or extracted.

### 5. Koikatsu — skin shader / physics mod approaches
- **Verdict: Pulled in, pattern-only (same templates as items 2–3).**
- **Reason for sharing templates:** the layer list (colour, roughness,
  subsurface, normal, gloss control) and the spring-chain pattern are the
  same industry-standard ideas in both titles, so one original template
  each covers both. Writing a second, near-identical template would add
  words, not value — and would risk copying a title-specific detail by
  accident. If Jay later wants a Koikatsu-specific difference, it is added
  as a named variation in the same template, from his own testing, not
  from a file.

### 6. VR Kanojo / VR Paradise — VR interaction patterns
- **Verdict: Pulled in, pattern-only.**
- **What is usable as a pattern:** room-scale VR interaction in general
  terms: point with a controller ray, grab with a grip button, move by
  teleport or smooth walk (player's choice, with a comfort toggle),
  look by head tracking, and interact by touching a highlighted object
  with a hand. Plus a comfort layer: vignette on movement, snap-turn
  option, seated mode, and a clear "stop / pause" gesture. Rebuilt
  originally in `templates/vr-interaction-template.md`. No adult-specific
  interaction detail is included — the pattern is the controller / gaze /
  grab / teleport system only.
- **What was NOT pulled in:** no game files, scenes, characters, animations,
  textures, or scripts from either title. Nothing was downloaded, extracted,
  or bought. VR is an optional lab tool in Physique Lab, never a requirement
  to play (see on-top wiring order, Layer 7).

### 7. Steam VR titles (general category, no single title named)
- **Verdict: Pulled in, pattern-only, as a general category only.**
- **What is usable as a pattern:** the same VR interaction pattern as
  item 6, plus two SteamVR-standard ideas: (a) controller bindings as a
  remappable list (each action = one button / trigger / grip, changeable
  in settings), and (b) room setup as a play-area rectangle with a
  boundary warning when the player nears its edge. Both are in
  `templates/vr-interaction-template.md`.
- **What was NOT pulled in:** no specific SteamVR title's files, scenes,
  characters, or code. Because Jay named a category, not a title, no
  title-specific pattern is claimed here. If he names a title later, it
  gets its own per-item row in this report before anything is pulled in
  from it — and still pattern-only, never files.
- **Skipped, with reason:** any title-specific VR content (a named game's
  rooms, characters, or scripted scenes) is skipped. A category name is
  not a licence to copy a specific game's content.

### 8. Daz Genesis via Diffeomorphic — ONLY if Jay legally owns it
- **Verdict: SKIPPED — ownership not assumed, not proven in this delivery.**
- **Reason, plainly:** Jay's legal ownership of Daz Genesis content has
  not been shown to this subagent. The task itself says "ONLY if Jay
  legally owns it — do not assume ownership." So this item is **not**
  pulled in, not even as a pattern built from Daz-specific morph names,
  until Jay (or the parent, with evidence) confirms ownership.
- **What happens if ownership is confirmed:** then, and only then, the
  usable pattern is: Diffeomorphic import as a Blender bridge (import a
  Genesis figure Jay owns into Blender, with its morphs as shape keys and
  its rig as a Blender rig), then the same slider + preset structure as
  item 1, driven by those shape keys, in Blender and in our own Unreal
  import. That future pattern would be added as a new row here, with the
  ownership evidence noted — not backdated as if it had been assumed.
- **What happens if ownership is not confirmed:** this item stays skipped.
  Physique Lab continues with the models already approved (SmutBase /
  Blender base meshes, with their creator licences recorded), and no
  Daz content is used, described from files, or imported.
- **What was NOT done:** no Daz file was downloaded, imported, or opened;
  no Daz morph name list was copied; no purchase was made or suggested.

## Summary table (for the parent to copy into the final report)

| Item | Verdict |
|---|---|
| Honey Select 2 — character creation | Pulled in, pattern-only |
| Honey Select 2 — skin shader | Pulled in, pattern-only |
| Honey Select 2 — physics mod | Pulled in, pattern-only |
| Koikatsu — character creation | Pulled in, pattern-only |
| Koikatsu — skin shader / physics | Pulled in, pattern-only (shared templates) |
| VR Kanojo / VR Paradise — VR interaction | Pulled in, pattern-only |
| Steam VR titles (category) | Pulled in, pattern-only (general patterns only) |
| Steam VR titles (any specific game's content) | Skipped — category name is not a title licence |
| Daz Genesis via Diffeomorphic | Skipped — ownership not assumed, not proven here |

## Where the pulled-in patterns live
- `templates/character-creation-template.json` — sliders, face/body
  presets, accessories by attach point, preset save/load shape.
- `templates/skin-shader-template.md` — material layers + controls, in
  plain words, with a control list Jay can build a shader from.
- `templates/vr-interaction-template.md` — point, grab, teleport / walk,
  comfort toggles, bindings list, play-area boundary.
- `templates/physics-mod-patterns.md` — spring chains, stiffness /
  damping / limits, collision capsules, per-character profiles, safe fallback.
- All four are original. None contains a title's file, character,
  animation, texture, shader code, or mod code.

## What was NOT bought, downloaded, or extracted — stated once, clearly
No purchase was made. No title was downloaded. No game archive was
extracted. No character, animation, texture, shader, or mod file from
Honey Select 2, Koikatsu, VR Kanojo, VR Paradise, any SteamVR title, or
Daz was copied into this workspace. If a later delivery claims otherwise,
it is not this delivery, and it should be checked before it is pushed.
