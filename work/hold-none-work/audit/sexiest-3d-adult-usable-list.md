# Sexiest 3D adult list — per-item report: pulled in, pattern-only, or skipped

Plain simple language. Private, adults-only, consensual Physique Lab only.
This report was written, not downloaded. Nothing in it was bought, downloaded, extracted,
or copied by this audit. No game file, character, animation, or texture from any commercial
title below was pulled in.

## The rule for this whole list

- **Pulled in** = Jay's own work, or a free/open library whose licence was actually read.
- **Pattern-only** = take the idea, rebuild it in original Physique Lab code/templates.
  Never the game's files.
- **Skipped** = do not pull files from it at all, for the reason given.
- **Conditional** = usable ONLY if a condition is proven first. Until then, treat it as skipped.

## Per-item table

| Item | Verdict | Usable part (100% of the usable part) | Pattern / template to build on | Skipped, with reason |
|---|---|---|---|---|
| SmutBase / Diffeomorphic models | PULLED IN — already in progress (not re-downloaded here) | SmutBase models Jay already approved / in progress, in Blender, with Diffeomorphic-based rigs where the model page says so. This audit did not download any new SmutBase file, so no new model is claimed here. | Use the existing Physique Lab wiring: rig measurement → phone GLB → profile → menu entry, per model, as already done for the approved set. Jiggle via the templates in `templates/` (stiffness/damping/delay), not via a copied mod. | Do not re-upload model files to a public repo. Do not claim a SmutBase model is in Physique Lab until its file is actually measured and wired. |
| Honey Select 2 | PATTERN ONLY — files SKIPPED | Nothing from the game itself. | Character-creator pattern: many sliders, presets, body-shape morphs, pose studio, outfit layers. Physics-mod pattern: soft parts driven by springs (see below). Rebuild all of it in original code/templates. | Do NOT download, extract, or copy Honey Select 2 game files, characters, animations, textures, or mods that need the game. Commercial game — files stay out. |
| Koikatsu (Koikatsu Party / Sunshine) | PATTERN ONLY — files SKIPPED | Nothing from the game itself. | Character-creator pattern: deep slider creator, studio posing with key poses, accessory layering, lighting/room presets. Pose-studio pattern: save a pose as keys (see `templates/animation-key-templates.json` — same idea, original numbers). | Do NOT download, extract, or copy Koikatsu game files, characters, cards, animations, or textures. Commercial game — files stay out. |
| VR Kanojo | PATTERN ONLY — files SKIPPED | Nothing from the game itself. | VR interaction pattern: gaze + hand-controller touch, proximity response, room-scale presence, eye/head tracking response. Rebuild as phone-first touch patterns + (later) VR patterns in original code. | Do NOT download, extract, or copy VR Kanojo files, characters, animations, or textures. Commercial VR title — files stay out. |
| VR Paradise | PATTERN ONLY — files SKIPPED | Nothing from the game itself. | VR interaction pattern: same as VR Kanojo above — hand presence, touch zones, seated/standing play, voice/gaze cues. Rebuild in original code. | Do NOT download, extract, or copy VR Paradise files, characters, animations, or textures. Commercial VR title — files stay out. |
| Honey Select physics mods | PATTERN ONLY — files SKIPPED until a licence is proven | Nothing downloaded here. A mod is usable ONLY if (a) its own licence page is read, (b) it is openly licensed, and (c) it does not require copying base-game files. None of those three was proven in this audit. | Physics-mod approach, rebuilt original: soft-part springs (stiffness/damping/delay), collision with the body so parts do not clip, per-part toggles, preset physics profiles (soft / firm / bouncy) as numbers in a JSON preset — not as mod code. See `templates/adult-3d-pattern-templates.md`. | Do NOT download or copy any Honey Select physics mod in this audit. Many mods need the base game, and a mod file is not automatically free to reuse. Skipped until a specific mod's licence is proven. |
| Steam VR titles (general) | PATTERN ONLY — files SKIPPED | Nothing from any Steam VR title. No specific Steam VR title ownership was verified in this audit, and none is claimed. | VR patterns: controller grip/trigger touch, haptic pulse on touch, room-scale movement, seated mode, mirror/preview room, photo mode. All rebuilt in original code. See the Steam patterns section in `audit.md` — same rule: patterns only, never extracted files. | Do NOT download, extract, or copy any Steam VR title's files, characters, animations, or textures. Do NOT buy anything in this audit. |
| Daz Genesis via Diffeomorphic (Blender) | CONDITIONAL — SKIPPED until ownership is proven | The Diffeomorphic pipeline itself (Blender add-on workflow: import, rig, morphs) is a tool pattern. Daz Genesis CONTENT (characters, morphs, textures) is usable ONLY if Jay legally owns that specific Genesis content. | If ownership is proven for a specific item: import that owned item via Diffeomorphic, rig it in Blender, measure it, make a phone GLB, and wire it like any other model. If ownership is not proven: use the look/shader pattern only (see below), not the content. | Ownership is NOT assumed and was NOT verified in this audit. Do NOT download Daz Genesis content, and do NOT assume Jay owns any Genesis item, until Jay confirms ownership item by item. |
| Daz Genesis Blender renders (images) | PATTERN ONLY | Render images as look reference only (lighting, skin shading feel, pose framing). A render is a picture, not a rigged model. | Skin-shader approach in general terms: subsurface-style soft light falloff, roughness maps for skin vs lips vs eyes, normal detail for pores/freckles, rim light for shape. All as original Blender shader node setups, not copied Daz shaders or textures. See `templates/adult-3d-pattern-templates.md`. | Do NOT copy Daz textures, shaders, morphs, or characters from a render or a render project. A picture does not give a licence to the model behind it. |
| Free physics / animation libraries | PULLED IN — only after licence check | Free/open libraries whose licence page is actually read at download time. Examples already inside Jay's own repos (no new download here): `blend-physics-playground/addons/wiggle2-rewrite`, `addons/ragdoll-kitten`, `scripts/setup_jiggle_bones.py`; plus Mixamo/CC0 clips and Jay's own clips, as in `audit.md`. | Spring/jiggle libraries as code patterns; CC0/Mixamo clips as motion templates (retarget to Jay's rig, then tune). | Do NOT pull a library whose licence was not read. Do NOT assume a clip found online is CC0 because it looks free. Filename alone proves nothing. |

## What "100% of the usable part" means here

- For commercial titles (Honey Select 2, Koikatsu, VR Kanojo, VR Paradise, Steam VR):
  100% of the usable part = the patterns/templates. 0% of the files. That is the whole usable part.
- For SmutBase/Diffeomorphic: 100% of the usable part = the already-approved models, wired
  one by one with measurement + phone GLB + profile + menu entry. This audit adds no new
  SmutBase download, so it does not claim that wiring is done for any new model.
- For Daz Genesis: 100% of the usable part right now = the pipeline pattern + the shader
  approach. The content part stays at 0% until ownership is proven item by item.
- For Honey Select physics mods: 100% of the usable part right now = the spring/collision/
  preset approach, rebuilt original. The mod files stay at 0% until a specific mod's
  licence is proven.

## What the parent needs from Jay (do not guess these)

1. Daz Genesis ownership, item by item: which Genesis characters/morphs does Jay legally
   own? Names or receipts — not "probably owns". Until then, Daz content stays skipped.
2. Honey Select physics mods: is there a specific mod Jay wants, with an open licence?
   Name + licence link. Until then, mods stay pattern-only.
3. Steam VR titles: is there a specific title Jay owns and wants patterns from? Name it.
   Until then, only general VR patterns apply.
4. SmutBase: which models beyond the already-approved set, if any? Names + project links.
   This audit downloaded none.

## What was NOT done

- No purchase. No download of Honey Select, Koikatsu, VR Kanojo, VR Paradise, Steam VR,
  Daz, or mod files. No extraction. No copying of characters, animations, or textures.
- No Steam sign-in, no Steam Guard code used or chased (same rule as the main audit).
- No assumption of Daz ownership. No assumption that a mod is free to reuse.
- No model binary was added to this folder. Templates are text only and are safe to push.
