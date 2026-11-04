# Physique Lab — Stub status, 2026-11-03 (after real-systems push)

Base: main HEAD `35cbabe148fc0bb005fa7b5b4d2c116fe03ac93a` at first read, rebased onto `cf056f5e0e96c525421ac3823f4b8516e78f5380` (sibling models-entries push, which already used cache name v49 — hence v50 here). Source audit:
`docs/physique-lab-stub-audit.md` (28 items, audit base `074a91e7`).
Each item below is either WIRED (a real system in the repo does the
job), PARTIAL (part of it is real, part is not — the missing part is
named), or NOT WIRED YET (with its exact blocker). Nothing here is
presented as done on the strength of a placeholder, a demo card, or
a label. Items marked "carried" were not re-read file-by-file in
this job; their blocker is carried from the audit unchanged, and
that is stated instead of inventing a fresh check.

New in this push (real, code-tested, headed re-check still owed):
- World save slots (localStorage, 3 slots): WIRED — see
  `lab/lab-world-save.js`, main-menu Save / Load, and in-world
  Pause Save + Saves window.
- In-world character switch (v6 Pick loads the served file and
  swaps the controlled body): WIRED, with a plain no-served-file
  refusal instead of a capsule swap.
- Play-to-world bridge (one-tap success, verified Lab model,
  readable failure card): WIRED.
- D-pad hold + arrow keys + live HUD player position: WIRED in
  code; headed re-check owed.
- 3D poke on the loaded model + Relationships poke changing
  Affection/Trust/poke count: WIRED in code; headed re-check owed.
- About GitHub link to `mhvnsnt/physics-playground-pwa`: WIRED.
- Player position preserved on re-entry for the same world id:
  WIRED in code (session storage + restore on enter).

## The 28 audit items

1. No front door / root README — WIRED. `README.md` exists at HEAD
   (fetched: Physique Lab, open `index.html`, models, labs,
   gesture-demo note, Unreal-lane note).
2. Gesture + almost-VR demo not wired into the app — NOT WIRED YET.
   Blocker: `lab/gesture-vr-demo.html` exists but `index.html` at
   HEAD has no link to it (only the About Gestures list). Needs a
   visible entry point + sw entry, with its stand-in banner kept.
3. Gesture engine not merged into the real Three.js lab — NOT WIRED
   YET. Blocker: the demo is a 2D canvas stand-in; the real lab
   still uses OrbitControls with the claim rule (`lab/lab.js`
   pointer routing). Port is lab-by-lab work, jiggle first, then
   a phone re-test (sensors/headset not available on this VM).
4. No demo with a real new model and real animations — PARTIAL.
   Real models ARE now served (Qhala, Essi, Poppy, O'rn, Lestya,
   BioFemale, Succubus, Piranha Plant in `content/models-data.js`
   at HEAD), but no repo demo page was found in this job showing
   a new model performing a moveset. Blocker: a recorded moving
   demo, not a model landing.
5. Projects save/load missing (ROADMAP #4) — PARTIAL. World save
   slots are now real (this push), but ROADMAP #4 as written —
   scene → IndexedDB, JSON/zip export + import, asset library
   browser — is NOT WIRED YET. Blocker: that scene/export/browser
   build, separate from world slots. The older roster lab
   (`lab/lab-save.js`, IndexedDB roster shape) is untouched and
   is not the world save.
6. Editor-grade UI missing (ROADMAP #3) — NOT WIRED YET. Blocker:
   no outliner, properties panel, or Object/Pose/Physics/Animate
   mode switcher in the app at HEAD; picker + bottom-sheet
   controls only. Do not describe the app as editor-grade.
7. Secure hosting not enabled — NOT WIRED YET (carried). Blocker:
   Cloudflare Access not enabled + repo secrets
   `CLOUDFLARE_API_TOKEN` / `CLOUDFLARE_ACCOUNT_ID` missing per
   HANDOFF; private Western Heart assets must not land first.
8. Western Heart originals / creation suite / practice mode —
   NOT WIRED YET (carried, gated on item 7). Only the six
   pre-fix fighters are in; originals, creation suite, wider
   moveset library, and practice mode are not in this repo.
9. Scarlett and Madelyn skin textures broken — WIRED, per HEAD
   notes. `content/models.json` at HEAD: Scarlett 16 embedded
   textures with a fixed deform-only rig; Madelyn re-exported
   with 16 embedded textures and 153 morphs, validator 0 errors.
   (Headed texture look on a phone is still the parent's check,
   not claimed from notes alone.)
10. Scarlett and Madelyn have no physics profiles — WIRED.
    `content/profiles/scarlett.json` and `content/profiles/madelyn.json`
    exist at HEAD (fetched) and are referenced in models-data.
11. Five Western Heart fighters need a defect refresh — NOT WIRED
    YET. `content/models.json` at HEAD still says, for Pond,
    Ryusan, Tobi, Menajerii, and Megami: refresh pending
    (pre-fix import / 0-texture / seam / incomplete-clothing
    flags). Blocker: the Western Heart fix lane refresh for
    each of the five, then re-verify texture/tri/rig counts.
12. Morph targets stripped from shipped GLBs — PARTIAL. Scarlett
    (17 morphs) and Madelyn (153 morphs) now carry morphs per
    HEAD notes, so bone-fallback is no longer the whole story
    for them; per-model ARKit-52 coverage for every shipped GLB
    is still not recorded. Blocker: that coverage record.
13. Softbody applied to a loaded character not verified — NOT
    WIRED YET (carried). The softbody lab simulates a standalone
    blob; the proxy-cage path on a real character is unmeasured
    (volume-change target ±10% unproven).
14. Cloth physics on clothing meshes — NOT WIRED YET (carried).
    No XPBD cloth on any clothing mesh; ROADMAP #5 work, with
    the stretch/recover test (≤5% permanent elongation) unrun.
15. Hair-strand physics — NOT WIRED YET (carried). Jiggle hair is
    a verlet rope on hair bones where they exist; no XPBD strand
    system, pendulum/free-decay test unrun.
16. Active-ragdoll motors — NOT WIRED YET (carried). Ragdoll lab
    has verlet/Rapier particles and re-posing, no joint motors
    to stand/walk/recover; BalancePolish + FootPlantIK not ported.
17. Video watcher — NOT WIRED YET (carried, 0% in-repo). No
    watcher/downloader code in the repo; the design is workspace-
    only. No motion data from any Facebook reel is claimed.
18. Real video viewer (continuous 60 Hz+) — NOT WIRED YET
    (carried). No viewer lab, no `requestVideoFrameCallback`
    code, no video lab in `Lab.order`. The capture bar records
    the lab canvas; it is not a video viewer.
19. Photo-to-model / photo-to-fighter import — NOT WIRED YET
    (carried). No photo import code or UI in the app; the Face
    lab works on a loaded model's morphs/bones only and must not
    be presented as a photo importer.
20. Blender lane scripts-only and unrun — NOT WIRED YET (carried).
    `tools/blender5/` holds scripts only; Blender is not in the
    repo or on this VM, and the glTF validator binary is not in
    the repo. Blocker: pull Blender per its README, run
    funnel → bake/export → validate on a real file, record it.
21. Offline asset optimizer tool — NOT WIRED YET. Verified at
    HEAD: `tools/optimize.mjs` does not exist (fetch failed).
    Blocker: add it (glTF-Transform + meshoptimizer, per ROADMAP)
    and record one before/after size + tri count.
22. Top-50 pull-ins: 42 documented-only, 3 purchase-gated —
    NOT WIRED YET (carried). STUDY/DOCUMENTED means written down,
    not wired; purchase-gated items (Auto-Rig Pro, FACEIT, FLIP
    Fluids) need Jay's separate purchase decision each.
23. `sw.js` cache stale / demo not precached — PARTIAL. The cache
    is no longer v18: this push is v50, and the app shell list is
    shell-only (no .glb precached). The gesture demo is still
    NOT in the shell list, so item 2's offline part is still open.
24. `docs/ASSET_SOURCES.md` missing — NOT WIRED YET. Verified at
    HEAD: the file does not exist (fetch failed). Blocker: create
    it from `content/models.json` notes + intake records, one row
    per model, then keep it updated on every landing.
25. No root `.gitignore` — WIRED. `.gitignore` exists at HEAD
    (fetched: local-models, private, blend/fbx/glb/rar/zip,
    videos, cookies, keys, credentials).
26. Quaternius practice models auto-added — NOT WIRED YET, as a
    decision. `lab/lab.js` at HEAD still pushes `Warrior` and
    `Rogue` into the lab model list for every user. Blocker:
    Jay's decision — remove the auto-adds, or keep them explicitly
    labelled "practice bodies only, not collection characters".
    Files are CC0 practice assets; the label is the open question.
27. Unreal Engine + Aura AI: zero presence in the repo — NOT
    WIRED YET. Verified via the HEAD README itself: "NO Unreal
    files are in this repo yet, and Aura AI has no Linux installer
    (Windows/macOS only)". The separate `mhvnsnt/UnrealEngine`
    fork does not change this repo's status.
28. Physics profiles unmeasured + key labs untested — PARTIAL.
    Profiles now exist per model (items 10, 11 notes), but the
    audit's measurement claim (build-derived defaults, visual
    tests workspace-only, no unit tests for jiggle/softbody/
    fluid/funnel/autonomic) was not re-proven in this job.
    Blocker: run the 5 visual tests on one real character and
    add the missing lab unit tests.

## Honest labels that remain in the app (not stubs, not demos)

- "No model yet" on a v6 character card: a true empty state
  (no file loaded for that name), not a placeholder figure.
- "No saves yet": shown only when all three world-save slots
  are actually empty.
- "VR (future lane)": explicitly not working, never faked.
- "Load from this device" for device-only characters: the file
  is not served, and the app says so instead of fetching a
  missing repo path.
- Debug detail in v6 lives in ONE collapsed section, closed by
  default, never as the main view.
