# All models to 100% — working checklist (2026-11-03)

Logged at Jay's order 2026-11-03 ~12:03: same for all other models and anything they're missing, 100%, logged here and in the repo so it is not forgotten.

## Standing rules for every model
- Own rig only if the file has one; never substitute another character's rig or a generic fit claimed as its own. No-rig files recorded plainly.
- Everything else the file came with attached: textures, shape keys/morphs, hair, eyes, lashes, brows, accessories, clothing, included props, actions.
- Motion must be realistic and seductive, never a zombie/Frankenstein walk unless it is a Halloween/zombie character. Arms must move naturally, relaxed, opposite legs, never stuck up in T-pose in motion. T-pose is first-showcase still only.
- Jiggle baked in, research-based, per-character tuning, reported as numbers only.
- Bright, well-lit, plain background renders/videos. NO dark lighting unless Jay explicitly asks for that specific render.
- Originals untouched; working copies only. Model files never into a public repo (text/docs only in repo pushes).

## Adri — zombie walk reclassified
- [ ] Old AUTHORED_LIFE demo saved/renamed as zombie walk / Frankenstein mummy walk (keep file, rename library entry, do NOT count as normal walk)
- [ ] New realistic seductive walk + animation set, real mocap retarget preferred, jiggle baked, bright lighting

## Jessy 2.0 — arms fix (Jay, 12:03, replying to Jessy motion)
- [ ] Fix arms stuck up in T-pose in motion — use original blend for posing (phone GLB was REJECTED for posing, Rigify FK does not move mesh, torso rotation tore clothing), fix arm bones/IK so arms move naturally
- [ ] Full realistic seductive animation set, jiggle baked, bright lighting

## Lae'zel female — motion fix (Jay, 12:05, replying to Lae'zel clay motion)
- [ ] Motion too still, no jiggle, arms locked in world space and stiff/inactive — fix: textured MOTION from full clip 1–501 (not 1–151 clay excerpt), arms moving naturally not world-locked, jiggle baked, full-body active, bright lighting

## Kiriko original — inhuman walk reclassified (Jay, 12:05, replying to Kiriko motion)
- [ ] Old AUTHORED_LIFE demo saved/renamed as inhuman walk (keep file, rename library entry, do NOT count as normal walk)
- [ ] New sexier realistic walk, real mocap retarget preferred, natural arms, hip sway, jiggle baked, bright lighting
- [ ] Any REAL animations that would fit her attached, licence/source recorded per clip

## All other models — same treatment, 100% each
- [ ] Adri, Jessy, original Kiriko, Qhala, Lae'zel female + FUTA, Daldri, Conduit, Melanie Hazelton, Kasumi, Chun-li Summer
- [ ] Astra, GoldenThumbs, Build-A-Bod Female, Studio Female, Wolf werewolf, Wolf women's, Ann, Rahkasa, Scarlett, Madelyn, Pond, Ryusan, Tobi, Menajerii, Megami, Chatur
- [ ] Each: textured Pass 1, motion Pass 2 (real/retargeted where possible, AUTHORED labelled where not), phone GLB, bone map, live mini, measurements in bio, anything missing attached
- [ ] Animation library: full sets per model (idle, walk, sit, lean, dance, lie, interaction), not just root-bob idles or demos

## Props, toys, environments, systems — 100%
- [ ] SmutBase toys: Toybox 14 files, 1 downloaded (AnalHook_V1.0.0.blend), remaining 13 one at a time, exact match only
- [ ] Environments to 100%, C4D conversion included
- [ ] Physics rugged test: Kiriko + AnalHook, contact, deformation, fluid, physiological/expression model, system-level only
- [ ] Menus v4, bare-base variants, measurements, games research catalog — all to 100%, see todo list in chat

## Blocked
- Deploy / live phone test: blocked on Vercel GitHub app authorization screen (user to approve personally). No live URL claimed until verified loading.

## Progress 2026-11-05 (file evidence; no box above is ticked because none is fully met)
- Real idle (UAL `Idle_Loop`, world rest-delta retarget onto each file's OWN rig, `tools/roster/retarget_inject.py`) added as the first clip, measured HAS_REAL_MOTION with 17 moving skin joints each (`docs/roster-truth-2026-11-05.json`, fields `previous_verdict`, `all_skin_joints`): Adri, Kiriko, Kiriko_full, Daldri, Conduit, Kasumi, ChunliSummer, Jessy (jessy_phone), Rahkasa, Essi, Poppy, Orn, BioFemale, Succubus, MrSmith, KirillVolkov, Wolf werewolf, Scarlett, Megami, Menajerii, Chatur. Idle only: walks, sets, jiggle and renders still open.
- Blocked: Spooki (custom rig, 0/20 body bones map); Wolf women's (no skin); Baigo and Madelyn (Auto-Rig Pro: maps 20/20 but Blender proof shows arms still in T-pose, so not shipped); Qhala (no invented clip; select uses Qhala_complete.glb, which crashes the Blender 5.2 importer); Lestya/Tobi (broken clip times).
- Toybox: 14 toy GLBs in examples/toys are cataloged in content/models.json (the SmutBase download box stays open; no downloads started).
