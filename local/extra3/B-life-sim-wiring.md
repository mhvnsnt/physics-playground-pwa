# Extra-3 B — Yarn dialogue + Smart Object chair, wired to clock/needs

Plain version: people talk (Yarn), then they do things (Smart Objects),
and both feed the same day-clock and needs that already exist. Nothing
here replaces clock-needs — it plugs into it.

## What already existed (not rewritten)

`~/workspace/finish-everything/life-sim/clock-needs.js` — tested, web-lab
only, not the Unreal town. Its rules, reused exactly:

- Needs are `hunger, energy, hygiene, fun, social`, each 0..100, clamped
  by `restore()`. Nothing in B edits a need except through `restore()`.
- `tick(person, hours)` decays needs per game-hour (hunger 3, energy 2,
  hygiene 1, fun 2, social 2) and advances `person.hour`.
- `blockFor(hour)` gives the schedule: morning 6–12 kitchen/eat,
  midday 12–18 work/work, evening 18–22 lounge/play, night 22–6
  bedroom/sleep.
- `chooseAction(person)`: the schedule block wins, EXCEPT a need under
  25 (critical) wins over the schedule. Critical fixes: hunger->eat,
  energy->sleep, hygiene->wash, fun->play, social->talk.

## Files in this folder (B)

| File | What it is |
|------|-----------|
| `B-dialogue.yarn` | One short Yarn script: Start -> Talk / EatTogether / RestTogether -> End. Yarn ONLY. No Ink anywhere in Extra-3. |
| `B-dialogue-runner.js` | Runner STUB for the subset listed in its header (lines, options, `<<set>>`, `<<jump>>`, `<<if>>/<<else>>/<<endif>>`). Not a full Yarn Spinner. |
| `B-smart-object-chair.js` | Chair Smart Object: find -> claim -> sit -> release, release always via `finally`. |
| `B-dialogue-chair.test.mjs` | Node test for both. Run it; do not trust this doc without it. |

## How dialogue wires to needs (host mapping — the important rule)

The runner NEVER calls `restore()` itself. It reports variable changes
through `onVariable(name, value)`, and the host decides what that means
for needs. Example host mapping, as used in the test:

- Dialogue sets `$social` (Talk) -> host calls
  `restore(person, 'social', 15)`.
- Dialogue sets `$hunger` (EatTogether) -> host calls
  `restore(person, 'hunger', 20)` — or, better, starts the chair
  eat-sit below, which restores hunger itself. Do NOT do both, or
  hunger is restored twice for one meal.
- Dialogue sets `$fun` (RestTogether) -> host calls
  `restore(person, 'fun', 10)`-ish once a value is measured.

Why this split: Yarn variables are story state ("did we talk?"), needs
are simulation state (0..100, clamped). Mixing them in one file is how
a chat choice ends up pushing a need to 140. The clamp lives in
clock-needs, and only the host crosses the boundary, once per event.

Dialogue -> animation link: a Talk choice should play a P0
`standing_talk` or `sit_and_talk` clip from A while the lines show.
A RestTogether choice should play `idle_sitting` on a claimed chair.
Those clips are types in A, not files here — the link is named here so
it is not lost, not claimed as working.

## How the chair wires to needs and to the schedule

Flow, in order:

1. `chooseAction(person)` says what is needed. Example: evening block
   says `play`, or a critical `social < 25` says `talk`.
2. If the action needs sitting (eat, talk, rest, play-at-table), call
   `sitOnChair(person, chairs, activity)` — it finds a free chair,
   claims it, sits, restores the matching need (`eat->hunger +20`,
   `rest->energy +15`, `talk->social +15`, `play->fun +15`; skeleton
   values, not measured results), then releases.
3. `tick(person, hours)` keeps running around it, so sitting still
   costs time and other needs still decay. Sitting is not a pause
   button for the day.

The chair pattern generalises to other Smart Objects later (bed: find
-> claim -> sleep -> release; table, work desk, TV seat) by copying
this file's shape: one object, one claim, release in `finally`, needs
only through `restore()`. Do not build a second claim system per
object — copy this one.

## Failure rules (tested, not just written)

- No free chair -> clear error (`no free chair`), nothing claimed.
- Chair just taken between find and claim -> clear error, nothing stolen.
- Sit animation / activity throws -> error reaches the caller AND the
  chair is released (test proves both).
- Unknown activity -> error AND release.
- Release by someone who did not claim -> no-op, original claim stands.
- Double release -> safe no-op.

## What is NOT done here

- No real Yarn Spinner runtime, editor, or Unity/Unreal plugin is
  wired in. The stub proves the script shape and the needs mapping;
  swapping in real Yarn Spinner later means replacing the runner, not
  rewriting the script's story or the needs rules.
- No Unreal Smart Object / Smart Object subsystem is wired in. This
  is the web-lab pattern with the same find/claim/release shape, so
  the Unreal version can mirror it (Unreal Smart Objects use claim
  handles; the "always release" rule is the same).
- No save/load. A claimed chair is in-memory only; reloading the page
  frees every chair. That is acceptable for a skeleton and must be
  fixed before chairs matter across saves.
- No second Smart Object. Bed, desk, and TV seat are future copies of
  this pattern, not present here.
