# HEADED GAMEPLAY PROOF — procedure (NOT-PROVEN-LIVE)

Why this is a procedure, not a claim: this subagent has no live browser
(it may search the web and fetch page text only). A headed check must be
run by the parent agent's browser task. Until then every item below is
STAGED, not proven live. Desktop-width screenshots alone are NOT phone
proof — the checklist below requires a phone viewport and a fresh
service-worker state, honestly recorded.

## Preconditions (record before starting)
- Live cache version from sw.js (expect v55 after the Pond landing;
  v54 at the time this stage was written). Record the served value.
- Phone viewport: Pixel 7 (412x915) or iPhone 14 (390x844); fresh tab;
  site data cleared OR a service-worker unregister + reload, recorded.
- Models count from content/models-data.js (52 at v54).

## Checklist (each item: screenshot or short video + pass/fail)
1. World rendering: bright menu -> character -> Play -> Live World v6
   renders town, roads, lots, neighbours (not a stub canvas).
2. Neighbour switch: tap a neighbour, switch bar shows
   "Playing as X · Switch to Y", tap Switch -> the player character
   changes with a ~0.9 s camera blend, Near/Player state changes.
   (Gap-fill staged code: lab-menus-v6-world.js switch bar +
   switchToCharacter; tests 20/20 in code, NOT proven live.)
3. Building push-out: walk the player into House 1, Cafe, Concert
   Stage, Boxing Ring in turn; each time the player ends OUTSIDE
   the named building (record the building name + final position).
   Boundary clamp alone does NOT pass this item.
4. Poke + haptic: tap the character in 3D -> poke counter and
   Affection/Trust change AND the haptics log shows a poke event
   (on a phone with vibration on; on desktop the log must show
   'unsupported', never a fake buzz). Haptic off switch silences it.
5. Idle alive: select Adri, Kiriko, Qhala, Daldri, Pond, Jessy in
   turn; each must show arms, upper body, breathing, and face
   motion (blink/gaze) in a short video — NOT a T-pose still.
   Honest current state: Qhala complete is alive; Adri is root-bob
   only; Kiriko/Daldri have no live clip; Pond's PondStep is staged
   pending landing; Jessy has prop actions only. Items failing this
   are recorded as failures, not passed on a still.
6. Character select preview: one persistent preview scene; tap =
   poke, drag = orbit, pinch = zoom, double-tap = frame; Play keeps
   the same model with a 0.25–0.5 s camera blend.
7. Save/load: save to slot 1, reload, character/position/relationship
   values restore exactly; corrupt a test slot and confirm it is
   quarantined, not loaded and not silently deleted.
8. World life: NPCs walk between lots, dwell on Smart-Object slots
   (cafe counter, park bench, stage spot), then release and move
   on; interactable prompts appear within radius and OnInteract
   fires on use; a held prop follows the hand and falls on release.
9. Senses: haptic off switch silences buzz; orientation parallax
   stays within +/-8 deg and is silent without permission.
10. Cache: after landing, sw.js serves the new version and the
    Models list count matches the push report (no stale-count claim).

## Automated script (parent browser task)
`stage/headed/gameplay-headline-check.mjs` is a Playwright-style
skeleton (phone viewport, cache check first, then the checklist
above as named steps with JSON output). It is NOT run in this job
(no live browser here); the parent runs it and attaches its JSON +
screenshots as evidence. A non-zero exit on any failed step is
required — a partial pass is not a pass.
