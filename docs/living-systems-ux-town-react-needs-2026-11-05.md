# Living systems — UX + full town + reactions + parallel needs (2026-11-05)

Patterns only. No commercial assets, animations, dialogue, meshes, or code copied from Bethesda, Rockstar, Illusion, or anyone else.

## UX (t20/t21) — never a fullscreen text dump
- People list folded into the **left glass rail** (12px left, min 260 / max 320).
- Portrait cards from `content/menu-portraits/*.png` (real model pixels).
- Digest = small bottom-right card with portrait rows.
- `statusLine` / `digestSentence` dedupe "at the cafe at Cafe".
- Main window hidden while People is open so one column owns the rail.

## Full town + personalities + friendships (t22)
- `WORLD_LOTS` city-scale districts (downtown / residential / recreation), houses 1–6.
- `TOWN`: interactRadius 8, sandboxRadius 6, groundSize 560, god camera Y/Z 220/280.
- `PERSON_HOMES` + `PERSON_TRAITS` (social / friendly / reserved / antisocial / independent).
- `relatePair` + `stageFor` ranks: rival / stranger / friend / close / partner / obsessed.
- Skyrim-style packages: travel → sandbox in radius; drop seeks home.

## Living reactions (t23)
- Bethesda: package interrupt on interact, then resume travel.
- Rockstar: ambient social redirect by personality; bonds grow/sour via relate.
- Adult/NSFW as **our** preference + reaction tables (HS2/Koikatsu/HuniePop/House Party patterns).
- Reaction ids: satisfied, joyful, curious, shy, into-it, over-attracted, obsessed, not-into-it, stop.
- Consent off → kink intensity cannot rise; Stop zeroes intensity.
- Unexpected likes (e.g. reserved Kiriko → kink) under consent.
- Player-facing: card chip + body pose/jiggle/look-at — not a psychology log.
- Owed reaction clips recorded on `world.owedClips` (react_*).

## Parallel-lives needs (t24) — not a Sims babysitting loop
- Per-person `needs`: energy, hunger, hygiene, fun, social, comfort (v4-life keys).
- They decay and **they** fulfill (or skip) via personality + schedule + lot.
- Player optional: `bringFood`, `takeOutToEat`, `suggestShower`, `takeSwimming`.
- Tone ordinary | romantic | nsfw; nsfw requires consentOn; Stop cancels.
- Needs at 0 never set `dead` / `unplayable`. Mood chip only ("hungry", "headed to the cafe").

## Refs studied (systems only)
Bethesda AI packages + disposition; GTA/RDR2 ambient + bonds; Tomodachi/AC autonomy; House Party walk-up; HuniePop meters→relate; HS2/Koikatsu personality sliders as our data; Fortnite/Genshin/Sims/Persona/SF6/inZOI for UI density (cards in rail, majority viewport live).

## Neural minds (t25) — Generative Agents + PIANO
- `lab/lab-living-mind.js`: memory stream, retrieve(recency×importance×relevance), reflect (~threshold 150), hierarchical plan.
- PIANO-style parallel proposals (needs / plan / social / react) + aggregator in `think()`.
- Deterministic local scorer — CI needs no paid LLM. `Mind.complete(prompt)` no-op hook for a future local model.
- Dark spiral: skip-care / neglect → withdrawn → messy → obsessive → hostile → broken-down. Player verbs can ease; ignoring can deepen. Never dead/unplayable. No graphic self-harm.
- Player-facing: mood/spiral chip on the card only — memory stream is data, not a text dump.
- Refs: Park et al. arXiv 2304.03442; Altera Project Sid arXiv 2411.00114; Inworld/Convai/NVIDIA ACE as adapter patterns only (no paid API).

