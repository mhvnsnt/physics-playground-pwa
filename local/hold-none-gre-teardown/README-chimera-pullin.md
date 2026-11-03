# Chimera pull-in — plain-language report

## What GRE is

GRE = **game reverse engineering**. The repo is **mhvnsnt/game-reverse-engineering**.
It is NOT a repo literally named GRE. That was checked three ways: a repo
search for GRE under mhvnsnt returned 0 out of 154 repos, the 154-repo list
contains no GRE name, and a code search for GRE returned 918 hits that are
all substring noise (Greptile, green, progress, aggression, greeting,
aggregate). No folder or file named GRE was found in Bannon,
Physics-sandbox-playground-, blend-physics-playground,
physics-playground-pwa, or game-reverse-engineering.

## What Chimera is, in this job

Jay's final scope: his own private hobby project on Lyra, NOT a rebuild of
any one game in full. Chimera mixes worlds together — bits and pieces,
systems, mechanics, templates, research-built material, prototypes, tools,
models, animations — wired up, landed in the private repo, to a deployable
build, with a test link.

What this job can honestly deliver toward that scope, and what it cannot:

- **Delivered here:** original Chimera system templates and a plain demo,
  built from research patterns only, staged in this folder for the parent
  to push. No commercial game file is in them.
- **NOT delivered here:** a pushed commit, a deployable build, or a test
  link. Those need the parent to push and deploy, and the parent must
  verify the commit. Do not claim them until that happens.
- **NOT delivered here, by design:** any commercial model, animation,
  texture, audio, code, ISO, ROM, pak, or leaked file. Those were skipped
  and are listed per file in `per-file-map.md`. A Chimera "model" or
  "animation" from a commercial game is not wired in by renaming it or by
  calling it research-built. Only original models and animations made for
  Physique Lab, or openly licensed ones with their licence checked, can
  ever fill those slots — and none were made or checked in this job.

## What helped, in plain words

From the ten teardown docs, plus the GRE repo's research docs:

1. **Fighting as data rows.** Every move is a row: what button press,
   what height, how much damage, how many frames to start, hit, and
   recover, and what happens on block, on hit, and on counter-hit. That
   row is the fighting core. See `chimera-systems.json` (move_row) and
   `chimera-templates.js` (frame verdict).
2. **Wrestling by position.** A grapple is picked by where you stand,
   how strong it is, and which way you face — not by a copied move list.
3. **Looks in layers.** Body shape, face, hair, clothes, and pads are
   separate choices, so one layer can change without rebuilding the rest.
4. **Computer fighters by ratings.** Power, speed, stamina, grapple,
   strike, defence, and spirit score each legal move. Damage falls as
   stamina falls. The computer never reads the player's input.
5. **A town that lives.** Characters follow a daily plan (morning,
   afternoon, evening, night), so the town feels alive.
6. **A calendar and bonds.** Days are split into slots. Spending a slot
   with someone grows a bond rank, and each rank unlocks something.
   Deadlines still arrive on their date.
7. **Rivals that remember.** A rival moves up a rank when they beat you,
   and gains a weakness or fear when they lose to you. Nothing changes
   without a recorded fight.
8. **Standing in two piles.** Favour and bad standing never cancel each
   other out. Each faction reads its own table to decide its band.
9. **Small quests from templates.** Fill in giver, place, target, action,
   and reward, instead of writing every quest by hand.
10. **Creatures from parts.** A spine plus parts (mouth, limbs, tail,
    wings, eyes). Each part adds a plain ability, and stats come from
    the parts chosen.
11. **Short scenes on triggers.** A scene fires when place, chapter, and
    flags all match.
12. **Animation as key parts.** A clip is described by body parts and
    frames, then retargeted onto Physique Lab's own skeleton. No clip
    from a commercial game is in this job, and no retarget test was done.

## What was pattern-only (ideas taken, files not taken)

- The GRE repo's chimera shape: modern fighting base + retro legacy mode
  + living world + wrestling systems + arena travel. Taken as a shape
  only, with own characters only.
- The GRE playbook's method: inventory first, document everything, map
  each finding to your own game.
- The teardown repos' transfer maps and wiring plans: read to confirm
  the pattern, not copied. They target other projects, not Chimera.
- Format research notes (for example, wrestling-game bone and assembly
  notes, and DOA4 carving reports): used only for the generic shape
  "a clip is key parts on a skeleton". No format, offset, or data from
  them is in the templates.

## What was skipped, and why (short version; full list in per-file-map.md)

- Every extracted commercial file in GRE's `teardown/` lane (Tekken 7
  packages and move/animation tables, Fire Pro data and decompiled code,
  Yakuza unpacked data, and the same kind of data in the other teardown
  folders). Skipped because they are the game's own files.
- Every commercial model, texture, animation, and audio file in
  game-reverse-engineering, wwe-wrestler-models, wrestling-game,
  wrestlemania-xix-mod, and doa4 (including carved models and ISO pieces).
- Every ROM, ISO, pak, and gigaleak repo (about 30 gigaleak repos, plus
  Def Jam, chimera-roms, and the No Mercy ROM repo). Not opened for
  content, not pulled.
- Decompiled code (Pokémon decomp study archives, Fire Pro decompiled
  folder, Tekken 3 recompiled code). A rebuild of a commercial game is
  not a Chimera system.
- Third-party tools staged in teardown-reference-library: listed only,
  not wired, because no licence check was done for them here.
- Steam games: no Steam check was done by this subagent, so no Steam
  game is claimed, verified, or wired in.

## Files in this folder

- `per-file-map.md` — the per-file map (repo, path, (a)/(b), reason).
- `chimera-systems.json` — original schemas + invented examples.
- `chimera-templates.js` — original code for those schemas.
- `chimera-lab.html` — plain demo page (open it locally; it needs no
  server and no game file).
- `README-chimera-pullin.md` — this file.

## Checks done in this job

- `chimera-systems.json` — parsed as valid JSON.
- `chimera-templates.js` — syntax-checked with Node, and its example
  move, reputation band, Nemesis update, calendar booking, quest, and
  creature functions were run against invented example data (see the
  verification note below).
- `chimera-lab.html` — plain HTML + the same JS file; no server test
  was run, and no phone test was run. The parent should open it locally
  and, after pushing, test it on a phone before calling it done.

## What the parent still needs to do

1. Verify branches and releases (this subagent could not, because the
   branch-listing tool is not in its reviewed read-only set).
2. Push these files to the private repo and report the verified commit.
3. Deploy, and only then report a test link.
4. If a Steam library check is wanted, delegate it as a separate
  live-browser task — it was not done here.
5. Fill the model and animation slots with original or openly licensed
   material only. Nothing in this job fills them with commercial files.

## Verification note (run in this job)

Node run, invented example data only: example jab totals 23 frames
(8 startup + 3 active + 12 recovery) and is unsafe on block by 3 frames;
favour 35 with bad standing 2 reads as "trusted" on the example table;
a rival who beats the player moves from rank 1 to rank 2; a calendar
slot books once and refuses a double booking; a quest fills its blanks;
creature parts mouth + limbs + tail give eat, walk, balance.
