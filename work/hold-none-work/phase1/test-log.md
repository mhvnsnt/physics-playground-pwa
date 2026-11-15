# Phase 1 test log — what was actually run on this VM, 2026-11-02

No Editor, no live browser, and no phone test were run here — a
subagent on this VM cannot do those. What follows is exactly what
was run, with its output summarized. The live-browser checklist
(B1–B8) and Unreal checklist (U1–U7) in verification-checklist.md
are still open.

## Run 1 — node --check (syntax)

Command: `node --check pwa/app.js` (from `phase1/`)
Result: PASS — no output means no syntax error; the wrapper echoed
"node --check: PASS". Node version on this VM: v24.22.1.

## Run 2 — static structure check (first run)

Command: `node verify-pwa.js`
Result: 34 PASS, 1 FAIL. The failure was in the CHECK SCRIPT, not in
the app: it looked for the literal string "Physics: On" in app.js,
but app.js builds that label as `"Physics: " + (physicsOn ? "On" :
"Off")`. The app's spring-jiggle code (jiggleVel, physicsOn) was
present all along. The check was corrected to test for `jiggleVel`
+ `physicsOn`, and the app was not changed to satisfy a test.

## Run 3 — static structure check (after check-script fix)

Command: `node verify-pwa.js`
Result: ALL 35 CHECKS PASSED, exit 0. Checks covered: all 7 views
(boot, menu, select, tutorial, sandbox, maker, settings); all key
buttons and stages; Play's tutorial-first routing; all 5 tutorial
steps; all 4 first-goal steps; goal-complete banner logic; tap-vs-
drag split (short tap = poke, drag = rotate); spring jiggle demo;
save-pose writing goal + browser storage key `chimera-phase1-v1`;
greyed-out roster entry blocked; main-menu buttons; no Lyra asset
reference (no LyraGame / B_Lyra / ShooterCore / Manny / Quinn /
.uasset / .umap strings) in the PWA code; CSS non-empty; spot-set of
HTML ids referenced by JS all present in the HTML.

## What these runs do NOT prove

- That the page looks or behaves correctly in a real browser
  (layout, canvas drawing, pointer events, storage on reload).
  That needs B1–B8, run by the parent in a live browser.
- Anything about Unreal, Lyra 5.8, or a phone build. That needs
  U1–U7 on an Editor machine with UE 5.8.
- That a real character model loads, or that real soft-body physics
  runs at any speed. The PWA preview is a drawn canvas figure with a
  spring bounce — a flow demo, not a model or physics proof. That
  limit is stated in `pwa/README.md` and in the verification
  checklist, and must stay stated when reporting this milestone.
