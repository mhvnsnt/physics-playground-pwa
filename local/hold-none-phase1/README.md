# Chimera Phase 1 milestone — first-run flow

Private, consensual, adults-only M-rated sandbox. Adults only.
No model files, no Lyra files, and no commercial game files are in
this folder. Nothing here is pushed to GitHub by this task — these
files are for the parent to push.

## What Phase 1 is, in plain words

Chimera's own first run, in order — not Lyra's shooter-only flow:

Boot screen → Main menu (Play, Character Select, Studio / Maker,
Settings) → Character Select (live preview, tap / rotate) →
Tutorial sandbox (move, tap / poke, jiggle / physics react, camera,
save pose) → First start / first sandbox goal (pick model, pick
animation, test physics, save).

## Files in this folder

- `pwa/index.html`, `pwa/app.js`, `pwa/styles.css` — the PWA lane:
  a self-contained, loadable first-run flow, original code, built on
  the already-delivered `../lyra/pwa-equivalent-ui/` pattern. Open
  `pwa/index.html` in a browser. See `pwa/README.md`.
- `verify-pwa.js` — static checks for the PWA lane (run:
  `node verify-pwa.js` from this folder). Not a live browser test.
- `unreal-phase1-flow-map.md` — the Unreal lane: which Lyra screens
  S1–S15 are reused, which are replaced by Chimera's own flow, and
  the exact Game Feature / Common UI wiring order for boot → menu →
  select → tutorial → first start. Plan / skeleton only — no Editor
  on this VM, so Editor verification is still owed.
- `docs/chimera-vs-lyra-divergence.md` — divergence research: Lyra
  100% (boot, menu, Expanse deathmatch, Convolution control points,
  Manny / Quinn, weapons, abilities, EOS, Common UI, Game Features),
  what Chimera keeps, what Chimera diverges on, and Chimera start vs
  Lyra start. Summary below.
- `verification-checklist.md` — every Phase 1 check, marked verified
  (with evidence) or NOT verified (with reason).
- `test-log.md` — the actual check outputs from this VM.

## Divergence summary (full research in docs/chimera-vs-lyra-divergence.md)

Lyra is a Halo-style team shooter sample: boot → menu → pick a
shooter Experience → Expanse deathmatch or Convolution control
points, with Manny / Quinn demo pawns, weapons as the main verb,
Gameplay Abilities serving shooting, EOS / Steam online, Common UI
menus, and Game Features as plug-in modes.

Chimera keeps: the Lyra base (fresh 5.8, Path A), Common UI's stack
and input routing, the UIExtension HUD idea, Experiences + Game
Features structure, Enhanced Input, the Pocket Worlds preview
pattern, Manny / Quinn as test pawns only, and shooter mechanics /
guns in part — see next paragraph.

Chimera diverges: core loop is sandbox + life-sim, not deathmatch;
adult M-rated, private, single-player first; phone-first tap /
rotate (Lyra 5.3 had touch set to None); a real character-select
wheel (vanilla Lyra has none); a Studio / Maker that saves setups;
physics-first (poke, jiggle, pose, save) instead of weapons-first;
no online lobby promised in Phase 1.

Guns and shooter mechanics, in a different style and play style:
kept as an option in later fight / world modes — slower,
sandbox-first, character-led, a prop / tool or a fight move rather
than a ranked deathmatch grind — never as the first thing a new
player meets, and never as the only way to play. Phase 1 wires no
gun at all; it wires the sandbox and maker that a later gun mode
would reuse. If a gun ever becomes the only fun in Chimera, that is
a design bug.

Chimera start vs Lyra start: Lyra goes boot → menu → deathmatch
match. Chimera goes boot → menu → character select → tutorial
sandbox → first sandbox goal. Lyra asks "can you win a shooter
match?" first. Chimera asks "can you pick a character, play with
them, and save something you made?" first.

## Verification status — read this before reporting

- PWA code + static checks: PASS (see test-log.md).
- PWA live-browser sequence: NOT YET VERIFIED — a subagent cannot
  operate a live browser; the parent must run checklist B1–B8.
- Unreal lane: PLAN / SKELETON ONLY — NOT verified; needs an Editor
  machine (checklist U1–U7).
- So: Phase 1 files are complete and ready for the parent to report
  as a milestone, but Phase 1 is NOT yet called fully "done" until
  the live-browser sequence passes. Say both sentences, not just
  the first one.
