# Sims / Tamagotchi design — Chimera, plain simple language

Private, adults only, consensual. Friendships and care only — bonds
come from talking, sharing meals, and spending time together, never
from forcing anything. Nothing here was pushed to GitHub by this job;
the parent pushes.

## The idea in one sentence

A person lives a day (clock, schedule, needs, friends), and a small
companion creature grows up if you look after it well — both on the
same day-clock, both saved the same way.

## The loop, in order (do not skip a step)

This is the existing life-sim pattern, kept whole:

```
clock -> schedule -> needs -> Smart Objects -> relationships -> save
```

1. **Clock.** The day moves in hours. Midnight rolls the day over.
2. **Schedule.** Morning 6–12 kitchen/eat, midday 12–18 work/work,
   evening 18–22 lounge/play, night 22–6 bedroom/sleep. The block
   says where a sim should be and what they should be doing.
3. **Needs.** Hunger, energy, hygiene, fun, social, each 0–100.
   Every game-hour they fall: hunger 3, energy 2, hygiene 1,
   fun 2, social 2. A need under 25 is critical and beats the
   schedule: hunger->eat, energy->sleep, hygiene->wash,
   fun->play, social->talk.
4. **Smart Objects.** If an action needs a seat or a bed, the sim
   asks the world for the nearest free slot with that tag, claims
   it, uses it, and always releases it afterwards — even if
   something goes wrong. No free slot means a clear error, not a
   stolen seat. If no world is given, care still works; the slot
   step is skipped, never faked.
5. **Relationships.** Talking and shared meals give bond points.
   10 points = 1 rank, up to rank 10. Either side can end a bond
   any time.
6. **Save.** A sim saves as plain JSON (`saveSim` / `loadSim`,
   version 1) and loads back with needs and bonds intact.

## The Tamagotchi half

A companion is a pet, not a person. It has the same five needs and
a mood, which is just the average of its needs — no hidden math.

- **A day of care:** needs fall over the day, then the care actions
  you gave (eat, play, talk, wash, sleep) bring them back up.
- **Care score:** a day ending with mood 50 or more adds 10. A day
  ending under 30 takes 5 away (never below 0).
- **Growth:** baby -> child at 30 care, child -> teen at 70,
  teen -> adult at 120. Only one stage per day, so a big score
  jump cannot skip childhood in a single day.
- **Neglect is honest:** a neglected companion stays small longer
  and its mood shows it. Nothing is punished beyond that, and
  care can always bring the score back up.

## Talking: Yarn Spinner, and only Yarn Spinner

Dialogue uses Yarn Spinner. Ink is NOT used anywhere in this system
— that was the plan choice, and this file keeps it.

The small runner in `sims-tamagotchi.js` handles the Yarn subset
used here: lines, choices, `<<set>>`, `<<jump>>`, `<<if>>` /
`<<else>>` / `<<endif>>`. A real Yarn Spinner runtime replaces the
runner later; the script shape stays the same.

The important rule, kept from the Extra-3 wiring: **the runner
never touches needs directly.** It reports variable changes
(`$talked`, `$sharedMeal`, `$playedTogether`, `$restedTogether`),
and the host — `applyYarnToSim` — turns each one into a single
need change, once per event. That way a chat choice can never push
a need past 100, and the same meal is never counted twice.

## Rules that never bend

- A person sim must declare `adultsOnly: true` or it is rejected.
- Needs are always clamped 0–100, only through the care/host step.
- A claimed Smart Object slot is always released, even on error.
- Bonds are friendship and consensual social time only, and either
  side can end one.
- The companion is a creature to care for. It never stands in for
  a human character.

## What is NOT here yet

- A real Yarn Spinner runtime, editor, or Unreal plugin (the runner
  proves the script shape and the host mapping; swapping in the
  real runtime means replacing the runner, not rewriting stories).
- Unreal Smart Objects / StateTree (the web-lab find/claim/release
  shape mirrors them, so the Editor version can follow it).
- A phone screen, animations for care actions, or a real-time
  Tamagotchi clock (days here are game days you step through,
  not wall-clock days that punish you for sleeping).
- Any commercial game's sim code, creature, or art copied in. This
  is original code shaped by the patterns in `repo-directions.md`.
