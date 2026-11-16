# Templates — build on top of these, do not chase game animation files

Plain simple language. These templates are original. They were written fresh for Physique Lab.
They are NOT copied from any game, NOT extracted from Steam, NOT leaked material, and NOT
teardown files. They are starting shapes Jay can build on top of, in keys and parts.

## What is in this folder

| File | What it is | How Jay builds on it |
|---|---|---|
| `animation-key-templates.json` | 6 short animation templates in keys: idle breath, walk, jab, hip sway, bounce/jiggle test, sit-to-stand | Change the numbers, add keys, change timing — the shape stays, the motion becomes Jay's |
| `animation-key-templates.md` | Plain-words guide to those 6 templates: timing, key poses, joint chains, loop structure | Read this first, then edit the JSON |
| `life-sim-template.json` | Needs, mood, daily clock, town schedule, relationship flags | Add Jay's own rooms, jobs, characters, lines |
| `dialogue-template.json` | Dialogue tree: greet, talk, gift, mood change, flag set | Write Jay's own lines in the `text` fields |
| `combat-moveset-template.json` | Moveset as data: move, startup, active, recover, effect, ragdoll flag | Add Jay's own moves; timing numbers are starting points |
| `system-templates.md` | System designs: touch/poke, jiggle/softbody, funnel, customiser, town, phone-as-tool | Copy the structure, write Jay's own code from it |
| `lab-template-touch-jiggle.js` | Small starter code file for a PWA lab: tap-to-poke + jiggle-dot spring, in original code | Drop into a new lab, rename it, wire it to a real model |

## How the animation templates work (the short version)

- Every clip is a list of **keys**. A key is: a time (0 to 1, where 1 = the end of the clip),
  a pose (joint rotations in degrees), and a note in plain words.
- The game/app fills in the gaps between keys. That is all animation is: keys + gaps.
- **Joint chains** used everywhere, so every template fits the same body:
  `hips → spine → chest → neck → head`, `chest → shoulder → elbow → wrist` (left and right),
  `hips → thigh → knee → ankle` (left and right).
- **Jiggle parts** are separate from the bone pose: `chest`, `belly`, `hips`. Each has
  `stiffness` (how hard it springs back), `damping` (how fast it settles), and `delay`
  (how far behind the body it lags). Change those three numbers to change the jiggle feel.
  No jiggle number here came from a game file.
- **Loop structure**: a loop clip must end where it started, or it will jump. Every loop
  template below starts and ends on the same pose. A one-shot clip (jab, sit-to-stand)
  does not loop — it plays once and returns to idle.
- **Timing is in seconds**, plus a 0-to-1 time inside each clip, so Jay can speed a clip up
  or slow it down without rewriting the poses.

## Rules for building on top

1. Keep Jay's own work in Jay's own files. Do not paste a game file into a template.
2. If a template pose looks like a famous character's signature move, change it — timing,
   pose, or both — until it is Jay's own move.
3. Keep adult content consensual and adults-only, as always in Physique Lab.
4. Keep model binaries out of any public repo. Templates are text (JSON/Markdown/JS) —
   they are safe to push. Model files are not in this folder.

## What changed from the earlier chase

- Before: the job chased full game animation files. That is stopped.
- Now: templates only. Slight animations, in keys and parts, that Jay builds on top of.
- Steam games are still patterns only (see `../audit.md` Steam section). No Steam file
  was used to write these templates, and no Steam Guard code was needed or used.
