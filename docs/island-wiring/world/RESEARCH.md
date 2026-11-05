# Open-World Island — Research Note (Group 1, 2026-11-04)

## Best-in-class reference: Monster Girl Island: Prologue (Redamz, 2019)

How it actually works (observed from RAWG/Steam descriptions, reviews, and the
linuxreviews.org playthrough — no MGI code, art, or text used):

- **Premise and structure.** You wake up on an island after a shipwreck; the
  residents are monster girls (nekomata, mermaid, elves, slime, dragon, kitsune,
  arachne...) who arrived from another world the same way. Prologue is ~1/3 of the
  main story, free, Windows-only, single developer funded on Patreon.
- **Exploration is the game.** Fully 3D over-world map; you walk the island, talk
  to residents, do quests, and get close to the girls. Areas observed: the town /
  village, forests, beaches, caves. First-person or third-person; mouse + keyboard.
- **Quests are resident fetch/help jobs.** Chapter 1: Faranne lost the crabs she was
  supposed to serve for dinner — you run around the village finding them. Ophelia
  (an android) builds you a phone app, "Crabdar 9000", that points to the crabs.
  Pattern: a resident's problem + a helper tool that tracks the objective + running
  around the area to collect. Our quest triggers rebuild exactly that shape with
  our own quests, givers, and text.
- **Movement: walk, Shift to run.** The review notes running while holding Shift;
  our speeds are walk 1.4 m/s, run 2.8 m/s (2x, Shift pattern).
- **Dialogue is choices + branching events.** Multiple dialogue choices, branching
  events, and getting-close scenes unlock through talking and quest help. Reviews
  agree the loop is simple ("not that many interactions", "gameplay is not that
  compelling") — the island, the girls, and the getting-close arc carry it. Our
  island keeps the simple loop but adds the Sims life-sim underneath so residents
  have schedules and needs instead of standing still.
- **What MGI does NOT have** (our additions, not MGI's): no day schedule for NPCs,
  no needs, no fast travel, no shops with hours. Those come from the Sims/Stardew
  side and are labelled as ours.

## Coordination with the staged integrated-rebuild world
- `~/workspace/integrated-rebuild/world.html` + `modules/select-world.js` +
  `modules/world-content.js` + `modules/idle-life.js` already stage a live world:
  fixed full-screen canvas, orbit camera, bright lighting, live characters with
  idle/life clips + a measured blink driver (300 tracked closures), 14 real Toybox
  prop GLBs on the ground at authored scale, NPC walk lines x=8 / x=-8 / x=0 /
  z=8 / z=-6, prop rows at z=+3.5 / -3.5.
- **Houses and trees are OWED there** (no real environment files on disk) — this
  island module does NOT invent block houses or block trees to fill the gap. It
  reuses the exact village-square coordinates (walk lines, prop rows) so the two
  staged worlds agree, and records the environment gap as BLOCKED in WIRED.md.
- Our map is data (areas, graph, wander, triggers), not a second renderer: it is
  designed to drive the integrated-rebuild world, not duplicate it.

## Sources
- RAWG / Steam store text for Monster Girl Island: Prologue (story, features).
- linuxreviews.org playthrough (Crabdar 9000, Faranne's crabs, Shift-run, chapters).
- xiaohei/gameloop store pages (3D adventure, dialogue choices, branching events).
