# Life-Sim Core — Research Note (Group 1, 2026-11-04)

## Best-in-class reference: The Sims (Maxis) — needs / smart objects / utility AI

How it actually works (observed, from GMTK "How The Sims Think", the Sims design
paper, and published guides — no Sims code used):

- **8 motives, 0..100, sum = happiness.** Sims 1/2: Hunger, Hygiene, Fun, Energy,
  Bladder, Social, Comfort, Room. A full bar is green; it declines unless the Sim
  does something that feeds it; empty Hunger can kill, empty Energy makes the Sim
  collapse and sleep on the floor.
- **Decay is tuned to a believable human day, and differs per need.** Published
  guide timings (Bustin' Out / Sims 2 guides): Hunger empties in ~8 h, Bladder ~7 h,
  Energy ~14 h, Hygiene ~16 h, Social ~18 h, Fun ~12 h, Comfort ~8 h, Room ~24 h.
  Rates are contextual: Bladder decays faster while eating; Energy does not drop
  while sleeping. These are the exact rates wired into `src/needs.mjs`.
- **Smart objects (the key insight): the Sim does not know what objects do —
  objects advertise.** A bed broadcasts "+Energy if you sleep on me", a toilet
  "+Bladder", another Sim "+Social". The Sim scores every advertisement in range
  and picks the best. That is why needs AI works in any house with no hand-scripted
  rules: the smarts live in the scoring, not in the agent.
- **Motive curves are the biggest tuning lever.** Physiological needs (Hunger,
  Bladder, Energy) spike hard when low and flatten to ~zero when full, so a starving
  Sim outranks everything. Social/Fun curves stay useful even when high (Maslovian:
  you can never have too much fun). Later Sims replaced raw needs with moodlets,
  but the 8-motive model is the clean, proven base.
- **Choice is deliberately imperfect.** The Sim picks among the top ~4 options, not
  always the single best; later designs weight by a Boltzmann distribution with a
  per-activity temperature based on Maslow's hierarchy. Our engine picks the best
  advertisement; the imperfection knob is a documented next step, not faked as done.
- **Relationships are a pair score with status bands** (enemy / acquaintance /
  friend / ...), and the band gates which interactions are available. Our
  `relationshipStatus()` rebuilds that banding with our own thresholds.

## What we took, what we did not take
- Took: 8-motive structure, decay hours, smart-object advertisements, urgency
  curves, pair-score relationships, daily events by hour/area.
- Did not take: any Sims code, art, text, or names. Island additions are our own:
  a 9th need (Lust, 48 h to empty, slower alone) and the lust-stage meter, which
  the Sims never had. Stage changes are visible in motion/face per Jay's order —
  that surfacing is Group 2's animation job; the meter math is here.

## Sources
- GMTK, "How The Sims Think" (Mark Brown) — motives, advertisements, curves.
- Sims AI design paper (archive.org, "sims-rapport") — HDA* pathfinding, decision
  making, social score bands, Boltzmann selection.
- Sims 2 needs guides (linegames.org; GameSpy Sims guide) — the 8 needs, what
  fills each, decay behaviour, collapse on empty Hunger/Energy.
- Sims Bustin' Out guide (Neoseeker) — per-need hours-to-empty used in our rates.
