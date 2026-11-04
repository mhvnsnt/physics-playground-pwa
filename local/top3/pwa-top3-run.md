# Physique Lab PWA lane — top-3 wiring run

Date: 2026-11-02. Scope: `~/workspace/` ONLY. No GitHub push, no model files
copied, no rendered scene claimed as tested (this Linux VM has no browser
binary / phone / headset).

## Deliverables (local, unserved — open by serving this folder, not file:// alone for the Three.js import)

- [physique-lab-top3-lab.html](sandbox://workspace/physique-lab-top3-lab.html) — ONE merged lab page (a)–(f)
- [pwa-top3-core.js](sandbox://workspace/pwa-top3-core.js) — Node-testable merged core the page loads (`<script src="pwa-top3-core.js">`, same folder)
- [pwa-top3.test.js](sandbox://workspace/pwa-top3.test.js) — Node round-trip + visual-test tests
- This file: [pwa-top3-run.md](sandbox://workspace/pwa-top3-run.md)

## Verdicts

### DONE

- **(a) Real Western Heart GLB by path, default Chatur.** Page §1: model
  buttons for all 8 repo characters (Pond, Ryusan, Tobi, Menajerii, Megami,
  Chatur, Scarlett, Madelyn), editable repo-path box, GLTFLoader +
  OrbitControls (Three.js 0.160 via CDN importmap), plus a local-GLB file
  fallback (device only, never uploaded). On load, the page runs a
  WH-Canonical-22 rig check (15 required bones, `mixamorig:` prefix
  stripped, Mixamo map from `pullin-1to6/wh-canonical-map.json`) and reports
  found/missing bones. Scarlett/Madelyn are flagged ⚠ (broken skin textures
  per the stub audit) — they are listed, not hidden.
- **(b) lab-touch.js gestures → jiggle chains.** Page §2 + core:
  TouchGestures verbatim logic (tap after 320 ms double-tap window,
  double-tap, press-hold 500 ms, pinch, swipe; drag/pinch/pan2 deliberately
  left to OrbitControls per the lab claim model). Tap = poke selected chain,
  double-tap = poke all, press-hold = grab tip, release = fling with trail
  velocity, swipe left/right = next/previous chain. Deviation, labelled on
  the page: the original jiggle lab used swipe for next/previous *lab*;
  on this one-page lab swipe cycles chains instead. Three headless chains
  (soft/medium/firm, stiff-base → loose-tip gradient) drawn on canvas.
- **(c) Funnel/rod phone controls.** Page §3 + core: FunnelRodSim with
  repo defaults verbatim (bounce −0.4, stiffness 0.15, damping 0.85).
  Buttons (spawn rod / soft sphere / rigid ball / reset) + sliders
  (gravity, rod radius, rod softness, funnel stiffness) + aperture readout
  from the headless sim. Rendered Three.js funnel scene NOT claimed — the
  numbers here are the headless sim, labelled as such on the page.
- **(d) Video-viewer section.** Page §4, ported from
  `finish-everything/video-viewer/video-viewer-lab.html`: local file only,
  `requestVideoFrameCallback` (rAF fallback labelled as such), 64×36 motion
  signal per presented frame, graph, export to `physique-lab.physics-notes/1`
  JSON. Pose/body-part tracking explicitly NOT DONE (needs MediaPipe, extra-3 lane C).
- **(e) Save/load skeleton.** Page §5 + core: schema
  `physique-lab.top3-save/1`, version 1 — model path, selected chain, chain
  profiles, funnel parameters, video note count, saved time. Save to
  localStorage + JSON download; load from stored copy or a picked JSON
  file; invalid files rejected with the reason shown. Node round-trip test
  passes (see Evidence).
- **(f) 5-visual-tests skeleton.** Page §6 + core, tolerances from
  `physique-lab-visual-tests.md` §2–§3: frequency ±20%, amplitude ±25%,
  settling ±30%; hard fails: explosion/NaN, oscillation >5% of peak after
  5 s, clipping past collider margin, volume loss at rest >10%. Tests:
  pendulum, bounce, stretch 120%, contact, multi-frequency. All 5 PASS in
  Node (see Evidence). Test 1's targets are the plan's *starter* targets,
  labelled on the page — replace with video-derived targets once a
  reference trajectory is measured.

### PARTIAL

- **GLB bone jiggle.** Gestures drive headless chains only. Mapping chain
  motion onto a loaded model's bones is NOT wired — it waits on a phone
  load test confirming a model path (see BLOCKED).
- **Rendered-scene verification.** Nothing in this run renders a GLB, a
  funnel scene, or a video frame in a browser. Node PASS ≠ rendered PASS;
  the page says this in its top banner.
- **Life-sim clock/needs.** `finish-everything/life-sim/clock-needs.js` was
  reviewed and its upstream test still passes, but it is NOT merged into
  this page: the (a)–(f) list does not include it, and it belongs to the
  life-sim lane (Yarn dialogue + Smart Objects, extra-3 lane B).

### BLOCKED / NOT VERIFIED (needs a phone/browser, not this VM)

1. **Exact `.glb` filename inside `examples/chatur/`.** Workspace sources
   confirm only the directory + 2.36 MB size + audit verdict OK — no source
   here names the file inside it. The page pre-fills
   `examples/chatur/chatur.glb` and says so in its warning banner; if Load
   404s, the loader prints the exact URL tried and the path box corrects
   it in one edit. The local-file fallback unblocks a phone test regardless.
   Do NOT present the pre-filled filename as confirmed.
2. **Rendered model / funnel / video test on a phone.** Needs the parent
   to serve this folder and open the page on a phone, load Chatur, tap /
   double-tap / press-hold, run the 5 tests, and play a local clip.
3. **Three.js CDN import.** The page uses a jsDelivr importmap for
   three@0.160.0. If the phone is offline, the 3D view fails while the
   rest of the page (core script) still works. At repo landing, consider
   the repo's own `vendor/three/` instead — check its version first.

## Evidence (all run 2026-11-02 in this VM)

- `node --check pwa-top3-core.js` → PASS; `node --check pwa-top3.test.js` → PASS.
- Page inline scripts extracted and `node --check`ed → PASS (both classic
  + module scripts; the importmap block validated as JSON, not JS).
- `node pwa-top3.test.js` → ALL PASS:
  - save/load round-trip, schema `physique-lab.top3-save/1`, 3 chains, funnel gravity −9.8; invalid save (bad schema, bad JSON) rejected;
  - merged-core touch: tap → poke (320 ms window);
  - merged-core funnel: rod settles, bounces=3;
  - jiggle chains settle after poke, tip disp −0.002;
  - visual tests: pendulum PASS (f=2.013 Hz, amp=0.956, zeta=0.120, settle=1.77 s),
    bounce PASS, stretch PASS, contact PASS, multi-frequency PASS
    (fA=0.38 Hz, fB=0.78 Hz, phase=38.7°);
  - under-damped pendulum (damping 0.3) hard-fails on >5 s oscillation, as specified;
  - rig check: full Mixamo set OK, partial set flags missing bones.
- Upstream tests re-run, still passing: `pullin-1to6/lab-touch.test.js`,
  `pullin-1to6/funnel-rod-sim.test.js` (rod bounces=3, funnel vertex
  1.0 → 0.677 over 100 s at repo defaults — very slow/heavily damped,
  the repo's own tuning), `pullin-1to6/wh-canonical-map.test.js`,
  `finish-everything/life-sim/clock-needs.test.mjs`.
- Two real bugs found and fixed during this run (not hidden):
  1. First pendulum draft (JiggleChain, kTip 8, damping 1.2) honestly FAILED
     the plan's own >5 s hard fail (settling ~5+ s). Fixed by tuning the
     skeleton's demo spring to the starter target (k≈158, c≈3.0) and
     recording the original failure here.
  2. Peak finder used |x| maxima, doubling measured frequency (peaks every
     half-period). Fixed to signed maxima + amplitude = max |x|; pendulum
     then measures f=2.013 Hz as intended.

## Landing list — proposed repo paths, LOCAL FIRST for untested code

Nothing in this run was pushed or landed in the repo (task scope:
`~/workspace/` only). Land only after the phone load test + filename
confirmation above. Proposed paths when that passes:

- `lab/top3-lab.html` ← `physique-lab-top3-lab.html` (rename the core
  script src to `top3-core.js` at the same time)
- `lab/top3-core.js` ← `pwa-top3-core.js`
- `tests/top3.test.js` ← `pwa-top3.test.js` (run: `node tests/top3.test.js`)
- `docs/pwa-top3-run.md` ← this file (trimmed to the landing verdicts)

Landing checks at that step (do not skip): (1) confirm the exact `.glb`
filename inside each `examples/<name>/` folder and correct the page's
default path; (2) confirm how lab pages are served — model paths in this
page are repo-root-relative (`examples/...`); if the page is served from
`/lab/`, prefix them with `../`; (3) decide CDN three@0.160.0 vs repo
`vendor/three/`; (4) re-run all Node tests from the landed paths.

## Next steps for the parent (in order)

1. Serve `~/workspace/` and open `physique-lab-top3-lab.html` on a phone;
   load Chatur (correct the filename if 404), confirm the rig-check line.
2. Tap / double-tap / press-hold on the view; confirm poke / poke-all / grab-fling on the chains.
3. Run the 5 visual tests in-page; play a local clip in §4 and export notes.
4. Only then land the files at the paths above, with the filename + serving-path fixes.
