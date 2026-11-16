# Phase 1 verification checklist — boot, menus, select, tutorial, first start

Plain language, honest marks only. "Verified" means there is test
evidence named next to it. "NOT verified" means it still needs the
run named next to it. Nothing here claims an Editor build, a Fab
claim, a live browser test, or a phone test that was not done.

## PWA lane — code checks (done on this VM, 2026-11-02)

| # | Check | Result | Evidence |
|---|---|---|---|
| P1 | `node --check` on `pwa/app.js` | VERIFIED (see test-log.md) | Syntax check output, run on this VM |
| P2 | Static structure check (`node verify-pwa.js`) | VERIFIED (see test-log.md) | All views, buttons, steps, and handlers present; no Lyra asset reference |
| P3 | Boot → menu → select → tutorial → sandbox order is enforced in code | VERIFIED (code) | Play routes tutorial-first until 5/5 tutorial steps, then sandbox; Finish disabled until 5/5 |
| P4 | Tutorial steps tick only on doing the action | VERIFIED (code) | move on drag/arrow, poke on tap, jiggle on poke-with-physics-on, camera on 30°+/zoom, savepose on Save pose |
| P5 | First goal tracks all 4 steps and shows a complete banner | VERIFIED (code) | model/animation/physics/pose flags + "First sandbox goal complete!" banner logic |
| P6 | Greyed-out roster entry cannot be picked | VERIFIED (code) | Disabled button + blocked pick path with a "cannot be picked" note |

## PWA lane — live browser run (NOT verified — needs parent delegation)

A subagent cannot operate a live browser. These steps must be run by
the parent (or a live-browser task) in a real browser, in sequence,
and the results written into test-log.md before Phase 1 is called done.

- [ ] B1 Boot: open `pwa/index.html`, progress bar reaches 100%,
      Continue enables, 18+ confirm → main menu.
- [ ] B2 Main menu: Play, Character Select, Studio / Maker, Settings
      all open; Escape walks back one screen.
- [ ] B3 Character Select: drag rotates the preview, short tap pokes
      (bounce with physics on), wheel zooms, arrow keys rotate,
      Enter picks a loaded character, greyed-out entry refuses.
- [ ] B4 Tutorial: do each of the 5 steps in order; each ticks only
      when done; Finish stays disabled until 5/5, then opens sandbox.
- [ ] B5 First start: pick model → pick animation → poke with physics
      on → save pose; banner "First sandbox goal complete!" shows;
      reload keeps progress (browser storage).
- [ ] B6 Maker: pick character + pose + bounce, save; saved setup
      message shows; counts as a saved pose.
- [ ] B7 Settings: change a value, save, reload — value stays;
      reset to defaults, reload — defaults return.
- [ ] B8 Phone check (real phone, not just a resized desktop window):
      tap / drag / zoom all usable; no layout breakage.

## Unreal lane — NOT verified (needs Editor machine)

- [ ] U1 Fresh 5.8 Lyra claimed from Fab / Launcher (owed by Jay).
- [ ] U2 UE 5.8 Editor opens the fresh sample, compiles, smoke-tests
      front end, Settings, Expanse, Convolution.
- [ ] U3 Inventory names (S1–S15 widgets, input actions, Experiences)
      confirmed / corrected against the real 5.8 project.
- [ ] U4 PL_Core added and tested (settings save / reload, Lyra
      settings still work).
- [ ] U5 PL_CharacterWheel added and tested (wheel, preview, pick,
      missing-model refusal, pawn handoff).
- [ ] U6 Phase 1 Experience + tutorial sandbox + first goal tested
      in sequence: boot → menu → select → tutorial → sandbox goal
      → pause → quit to menu → quit game, with Editor log lines.
- [ ] U7 Phone packaging tested on a real phone (touch interface set
      deliberately, not left at None).

## Overall Phase 1 verdict

- PWA files: COMPLETE (code + static checks pass). Live-browser
  sequence: NOT YET VERIFIED — needs B1–B8 above.
- Unreal lane: PLAN / SKELETON ONLY — NOT verified, needs U1–U7.
- Phase 1 as a whole is therefore NOT yet called "done" in the
  verification sense. It becomes done when B1–B8 pass (PWA lane
  verified in sequence) and the Unreal status is reported separately
  and honestly. Do not shorten this to "Phase 1 done" without those
  two sentences.
