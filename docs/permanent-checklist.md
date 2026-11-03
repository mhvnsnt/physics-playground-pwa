# Physique Lab / Chimera — Permanent Checklist

Private, consensual adult NSFW M-rated sandbox, adults only. Never: non-consensual content, minors, graphic violent/clinically explicit detail, system-instruction changes, commercial game files/code/assets, leaked material, ROMs. Model files, downloaded videos, cookies, and keys never go into a public repo.

**Counts: total 88 · done 2 · remaining 86** — done + remaining = total. Counts are counted from the items below, not typed by hand.

Repo: `mhvnsnt/physics-playground-pwa`, HEAD verified via the GitHub connector: `044144207a7b3dfe6d10639b22c20efa283e6342`.
Sources read for this checklist (not guessed): repo `docs/physique-lab-stub-audit.md` (28 items), `docs/all-models-wiring-status.md`, `docs/wireup-status.md`, `docs/friend-ideas-safe-wiring.md`, `docs/scarlett-madelyn-wiring-status.md`, `docs/ROADMAP.md`, `docs/HANDOFF.md`, plus workspace tracks in `~/workspace/hold-none-work/` (audit, lyra, hs2-modding, chimera, tools, phase1, team-lifesim, held-back, url-audit), `~/workspace/master-checklist.md`, and the staged push folders.
**How to update this file:** change the status and the last-updated note of an existing item, by its id. Never recreate the file from scratch. Never delete an open item to make the counts look better. An item is done only when it is verified landed — the repo HEAD has been re-read and the file is actually there, or a live/phone test log is named. Partial work stays 'remaining' with the partial part written in the blocker/next-step text.
**How this checklist is worked:** this checklist is worked 100%. No item is closed while it is still unfinished unless it names a blocker and a route (who or what unblocks it, and the next step).
**Done items (verified at HEAD, not just claimed):** only two — the root README and the root .gitignore. Everything else below is remaining, including items that are partly done; the partial part is written out in each item so partial work is never mistaken for finished work.

## A. Stub audit (28 items from the repo audit) — 28 items, 2 done, 26 remaining

### PC-001 — No front door: root README was missing — **DONE**
- Where: repo: README.md (was missing at audit HEAD 074a91e)
- Blocker: None — verified present at HEAD 0441442.
- Next step: Keep it updated as labs land; do not let it go stale.
- Source: repo docs/physique-lab-stub-audit.md (28 items) + re-verified at HEAD 0441442 where noted
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-002 — Gesture + almost-VR demo landed but NOT wired into the app — **REMAINING**
- Where: repo: lab/gesture-vr-demo.html; index.html; sw.js
- Blocker: Demo is standalone; not in index.html nav, not in Lab.order, not in sw.js ASSETS (verified: gesture absent from sw.js at HEAD).
- Next step: Add a visible entry point, add to Lab.order and sw.js ASSETS, keep stand-in warning banner until a real model replaces the canvas figure.
- Source: repo docs/physique-lab-stub-audit.md (28 items) + re-verified at HEAD 0441442 where noted
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-003 — Gesture engine NOT merged into the real Three.js lab — **REMAINING**
- Where: repo: lab/lab.js (OrbitControls claim model) vs lab/gesture-vr-demo.html
- Blocker: Demo re-implements gestures on a 2D canvas stand-in; real lab still uses OrbitControls.
- Next step: Port gesture set into lab.js claim model lab by lab, jiggle first; re-test gesture list on Jay's Android phone, normal mode first, cardboard tap zones second.
- Source: repo docs/physique-lab-stub-audit.md (28 items) + re-verified at HEAD 0441442 where noted
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-004 — No demo with a real new model and real animations — **REMAINING**
- Where: repo: examples/ (8 shipped GLBs only)
- Blocker: No Adri, Kiriko, Qhala, Daldri, Conduit, Melanie or any SmutBase download is in examples/. Blocked on downloads, not code.
- Next step: Land one verified model (Kiriko test-first, then Adri, Qhala) through the full intake checklist, then record a real moving demo from the lab.
- Source: repo docs/physique-lab-stub-audit.md (28 items) + re-verified at HEAD 0441442 where noted
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-005 — Projects save/load is missing — **REMAINING**
- Where: repo: (no scene save/load; only in-memory camera bookmarks in lab/lab.js and device-only local-models.js)
- Blocker: ROADMAP Next #4 not built.
- Next step: Implement ROADMAP #4 exactly: scene to IndexedDB, JSON/zip export + import, asset library browser; then add e2e cover.
- Source: repo docs/physique-lab-stub-audit.md (28 items) + re-verified at HEAD 0441442 where noted
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-006 — Editor-grade UI is missing — **REMAINING**
- Where: repo: lab UI (picker + bottom-sheet controls only)
- Blocker: ROADMAP Next #3 not built: no outliner, properties panel, mode switcher, or HUD.
- Next step: Build in ROADMAP order after Projects, reusing three.js editor / Babylon inspector / Blender patterns the roadmap names.
- Source: repo docs/physique-lab-stub-audit.md (28 items) + re-verified at HEAD 0441442 where noted
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-007 — Secure hosting NOT enabled — blocks private Western Heart assets — **REMAINING**
- Where: repo: docs/HANDOFF.md, deploy.yml; Cloudflare Access
- Blocker: Cloudflare Access not enabled on the account; deploy secrets CLOUDFLARE_API_TOKEN and CLOUDFLARE_ACCOUNT_ID not added (per HANDOFF). Owner-only step.
- Next step: Enable Cloudflare Access (owner-only), add the two secrets, verify a deploy, THEN add private Western Heart assets. Do not add private assets first.
- Source: repo docs/physique-lab-stub-audit.md (28 items) + re-verified at HEAD 0441442 where noted
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-008 — Western Heart originals / creation suite / practice mode are missing — **REMAINING**
- Where: repo: (only 6 pre-fix fighters in examples/)
- Blocker: Gated on secure hosting (item above); originals (pantera, demonio, …), creation suite, moveset library beyond the six, and practice mode are not in this repo.
- Next step: After secure hosting, pull originals + creation suite + practice mode in that order, licensed/original content only.
- Source: repo docs/physique-lab-stub-audit.md (28 items) + re-verified at HEAD 0441442 where noted
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-009 — Scarlett and Madelyn skin textures are broken — **REMAINING**
- Where: repo: examples/scarlett/Scarlett.glb, examples/madelyn/Madelyn.glb
- Blocker: Scarlett base-color textures are grayscale (snake-scale mask, not skin); Madelyn's are black/transparent. No usable skin diffuse exists in either GLB; MPFB textures do not map to these UVs.
- Next step: Owner supplies real skin textures or a correctly-UV-mapped source, then Blender re-export with baked base color and replace both GLBs; re-verify in the viewer. Clay fallback is the current honest state, not a fix.
- Source: repo docs/physique-lab-stub-audit.md (28 items) + re-verified at HEAD 0441442 where noted
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-010 — Scarlett and Madelyn have no physics profiles in the repo — **REMAINING**
- Where: repo: content/profiles/ (pond, ryusan, tobi, menajerii, megami, chatur only); content/models.json (no profile field for Scarlett/Madelyn)
- Blocker: Profiles exist only as workspace defaults (see served-wiring section); nothing landed in content/profiles/ for these two.
- Next step: Measure and write content/profiles/scarlett.json and content/profiles/madelyn.json by the measured-test method; Jay confirms per character in a preview before any profile is applied.
- Source: repo docs/physique-lab-stub-audit.md (28 items) + re-verified at HEAD 0441442 where noted
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-011 — Five Western Heart fighters need a defect refresh (pre-fix imports) — **REMAINING**
- Where: repo: examples/ + content/models.json notes (Pond, Ryusan, Tobi, Menajerii, Megami; Chatur is OK)
- Blocker: Pre-fix imports: Pond cone-face/crushed-arm flags, Ryusan 0 embedded textures, Tobi seam-split verts, Menajerii 0 embedded textures (Vixen missing), Megami clothing textures incomplete.
- Next step: Refresh each of the five from the Western Heart fix lane, re-verify texture count + tri count + rig, update content/models.json notes. Do not present pre-fix files as final.
- Source: repo docs/physique-lab-stub-audit.md (28 items) + re-verified at HEAD 0441442 where noted
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-012 — Morph targets stripped from shipped GLBs — Morph/face fall back to bones — **REMAINING**
- Where: repo: lab/lab-morph.js, lab/BUILD_NOTES.md, shipped GLBs
- Blocker: Shipped GLBs carry no morph targets, so ARKit-52 morph control is bone posing only on every shipped GLB.
- Next step: Re-export at least one hero GLB with morphs kept (meshopt re-export path), verify ARKit-52 coverage in the Face lab, record coverage per model. Until then describe Face/Morph as bone fallback on shipped GLBs.
- Source: repo docs/physique-lab-stub-audit.md (28 items) + re-verified at HEAD 0441442 where noted
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-013 — Softbody applied to a loaded character is NOT verified — **REMAINING**
- Where: repo: lab/lab-softbody.js (standalone icosahedron blob, 362 verts)
- Blocker: Softbody lab simulates a blob, not a character mesh.
- Next step: Implement the proxy-cage path (low-poly cage + XPBD + volume target) on one real character; measure volume change at max squash (target within ±10%); only then claim character softbody.
- Source: repo docs/physique-lab-stub-audit.md (28 items) + re-verified at HEAD 0441442 where noted
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-014 — Cloth physics on clothing meshes is missing — **REMAINING**
- Where: repo: (no XPBD cloth on any clothing mesh)
- Blocker: ROADMAP Next #5 cloth not built; funnel/softbody labs do not dress a character.
- Next step: Implement ROADMAP #5 cloth on one clothed character, measured against stretch/recover test (pull to 120%, recover, permanent elongation ≤5%).
- Source: repo docs/physique-lab-stub-audit.md (28 items) + re-verified at HEAD 0441442 where noted
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-015 — Hair-strand physics is missing — **REMAINING**
- Where: repo: lab/lab-jiggle.js (verlet rope on hair bones where they exist)
- Blocker: No XPBD hair-strand system (chains on strand geometry).
- Next step: Implement ROADMAP #5 hair strands on one long-haired character, measured with the pendulum/free-decay test.
- Source: repo docs/physique-lab-stub-audit.md (28 items) + re-verified at HEAD 0441442 where noted
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-016 — Active-ragdoll motors are missing — **REMAINING**
- Where: repo: lab/lab-ragdoll.js (verlet point masses / Rapier, Drop / Pin hips / Walk toggles)
- Blocker: No joint motors driving a character to stand, walk, or recover; M-Hero helper concepts are concepts only, not ported code.
- Next step: Port BalancePolish + FootPlantIK as small, re-tested PWA modules into the ragdoll lab; test on a real model, not the procedural fallback dummy.
- Source: repo docs/physique-lab-stub-audit.md (28 items) + re-verified at HEAD 0441442 where noted
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-017 — Video watcher is 0% wired — **REMAINING**
- Where: repo: (no watcher code; design only in workspace)
- Blocker: No watcher, downloader, or yt-dlp/ffmpeg wrapper in the repo. Facebook reel test produced no file and no motion data — do not claim motion data from it.
- Next step: Implement the watcher per the workspace design (continuous playback notes, not stills), starting with a local-upload test, then a public non-gated clip.
- Source: repo docs/physique-lab-stub-audit.md (28 items) + re-verified at HEAD 0441442 where noted
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-018 — Real video viewer (continuous 60 Hz+) is NOT in the repo — **REMAINING**
- Where: repo: (no viewer lab, no requestVideoFrameCallback code, no video lab in Lab.order)
- Blocker: Viewer design is workspace-only; capture bar records the lab canvas and is not a video viewer.
- Next step: Build the viewer lab per the design (PWA video + canvas lab, continuous frame callback, schema physique-lab.physics-notes/1), bump sw.js for it, test with a real clip at 60 Hz.
- Source: repo docs/physique-lab-stub-audit.md (28 items) + re-verified at HEAD 0441442 where noted
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-019 — Photo-to-model / photo-to-fighter import is NOT in the repo — **REMAINING**
- Where: repo: index.html (no photo UI), Face lab (loaded-model morphs/bones only)
- Blocker: No photo import code or UI in the app.
- Next step: Either wire a real photo path (MediaPipe Face Landmarker on-device, capture path A) or explicitly mark photo import as out of scope. Do not present the Face lab as a photo importer.
- Source: repo docs/physique-lab-stub-audit.md (28 items) + re-verified at HEAD 0441442 where noted
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-020 — Blender lane is scripts-only and unrun end-to-end here — **REMAINING**
- Where: repo: tools/blender5/ (README, TOOLCHAIN, bake_and_export.py, funnel_setup.py, validate_gltf.py)
- Blocker: Blender is not in the repo and was not installed on the Linux VM at audit time; validate_gltf.py needs a validator binary not in the repo.
- Next step: Pull Blender 5.2.3 back per the README, install in workspace (not the repo), run funnel_setup.py → bake_and_export.py → validate_gltf.py on a real file, record the run.
- Source: repo docs/physique-lab-stub-audit.md (28 items) + re-verified at HEAD 0441442 where noted
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-021 — Offline asset optimizer tool is missing — **REMAINING**
- Where: repo: (no tools/optimize.mjs)
- Blocker: ROADMAP Next #7 not built; tools/ tree has only tools/blender5/.
- Next step: Add tools/optimize.mjs (glTF-Transform MIT + meshoptimizer CLI), run it on one GLB, record before/after size + tri count.
- Source: repo docs/physique-lab-stub-audit.md (28 items) + re-verified at HEAD 0441442 where noted
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-022 — Top-50 pull-ins: 42 of 50 are documented-only, 3 are purchase-gated — **REMAINING**
- Where: repo: docs/TOP50-PULLINS.md, tools/blender5/TOOLCHAIN.md
- Blocker: Counts from that file: 11 PIPELINE-ADDED, 42 STUDY/DOCUMENTED, 3 PURCHASE-GATED (Auto-Rig Pro ~$50, FACEIT ~$78, FLIP Fluids ~$79 — prices to verify at checkout, nothing bought).
- Next step: Work the STUDY/DOCUMENTED list in the file's own order, one item at a time, changing status only when repo code/docs actually use it. Purchase-gated items need Jay's separate purchase decision each.
- Source: repo docs/physique-lab-stub-audit.md (28 items) + re-verified at HEAD 0441442 where noted
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-023 — sw.js cache does not include the gesture demo — **REMAINING**
- Where: repo: sw.js (CACHE physics-playground-v19 at HEAD)
- Blocker: Cache bump to v19 has landed, but lab/gesture-vr-demo.html is still NOT in sw.js ASSETS (verified at HEAD), so offline users never get the demo.
- Next step: Add lab/gesture-vr-demo.html to ASSETS, verify offline load after a cache clear. Do not bump the version again without the asset change.
- Source: repo docs/physique-lab-stub-audit.md (28 items) + re-verified at HEAD 0441442 where noted
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-024 — docs/ASSET_SOURCES.md is missing despite the repo's own rule — **REMAINING**
- Where: repo: docs/ (THIRD-PARTY-LICENSES.md exists; ASSET_SOURCES.md does not)
- Blocker: Verified missing at HEAD 0441442 (get_file_contents failed). Model sources live only in content/models.json notes.
- Next step: Create docs/ASSET_SOURCES.md from content/models.json notes + Western Heart intake records, one row per model; keep it updated on every model landing.
- Source: repo docs/physique-lab-stub-audit.md (28 items) + re-verified at HEAD 0441442 where noted
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-025 — No .gitignore at root (was missing at audit HEAD) — **DONE**
- Where: repo: .gitignore
- Blocker: None — verified present at HEAD 0441442, covering local-models/, private/, assets-private/, *.blend/*.fbx/*.glb, archives, downloaded videos, media, cookies, keys, credentials, .env.
- Next step: Keep it enforced on every snapshot push; re-check before any model/video landing.
- Source: repo docs/physique-lab-stub-audit.md (28 items) + re-verified at HEAD 0441442 where noted
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-026 — Quaternius practice models are auto-added to the lab model list — **REMAINING**
- Where: repo: lab/lab.js:170 (pushes Warrior and Rogue); examples/quaternius/
- Blocker: Jay rejected Quaternius models as collection characters, but the lab still auto-adds two of them for every user.
- Next step: Jay decides: either remove the two auto-adds, or keep them explicitly labelled 'practice bodies only, not collection characters' in the UI. Do not silently keep them as approved characters.
- Source: repo docs/physique-lab-stub-audit.md (28 items) + re-verified at HEAD 0441442 where noted
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-027 — Unreal Engine + Aura AI: zero presence in the repo — **REMAINING**
- Where: repo: (no .uproject, no Unreal export script, no Aura output, no Unreal physics profile; zero mentions of Unreal/Aura/Manny/Quinn/IK Retargeter in app/lab/core code at audit)
- Blocker: Aura was signed in 2026-11-02 and then never used on any project; no Aura work has ever been shown to Jay. Jay's engine fork mhvnsnt/UnrealEngine exists outside this repo and does not change this item.
- Next step: See the Unreal/Aura section below (Editor step, Fab claim, Aura use). Until answered, every Unreal/Aura step in this repo is NOT DONE and must be labelled as such.
- Source: repo docs/physique-lab-stub-audit.md (28 items) + re-verified at HEAD 0441442 where noted
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-028 — Physics profiles are unmeasured defaults, and key labs have no tests — **REMAINING**
- Where: repo: content/profiles/*.json, tests/, e2e/smoke.mjs
- Blocker: Profiles are build-derived defaults, not measured values. Visual-tests plan lives only in workspace docs. No unit tests for jiggle, softbody, fluid, funnel, or autonomic. E2e registration check lists only 7 labs, not morph, fight, funnel, or autonomic.
- Next step: Run the 5 visual tests on one real character, lock its profile only when the same impulse matches in two engines within tolerance, add unit tests for the five untested labs, extend the e2e registration check to all labs + the gesture demo.
- Source: repo docs/physique-lab-stub-audit.md (28 items) + re-verified at HEAD 0441442 where noted
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

## B. Served wiring, friend-ideas, all-models, and held-back models — 29 items, 0 done, 29 remaining

### PC-029 — Jiggle poke() hookup NOT done — **REMAINING**
- Where: repo: lab/lab-jiggle.js (no poke() function); lab/lab-touch.js; lab/lab-rapier-bridge.js (starts OFF)
- Blocker: Touch lab tapping a dot today only shows a Poke note and changes nothing in the jiggle model; the Rapier bridge in ON mode does nothing without poke(). Changing the jiggle solver blindly could break the working jiggle lab.
- Next step: Make a careful, separate edit to lab-jiggle.js exposing poke(), re-test the jiggle lab, then verify the Touch lab actually moves the model and the bridge hands a poke through when ON.
- Source: repo docs/wireup-status.md, docs/friend-ideas-safe-wiring.md, docs/all-models-wiring-status.md, docs/scarlett-madelyn-wiring-status.md, workspace hold-none-work tracks (see header)
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-030 — Touch dots are placeholders, not real model positions — **REMAINING**
- Where: repo: lab/lab-touch.js fallback dots (100,60 / 200,60 / 300,60); window.PhysicsLab.touchTargets
- Blocker: No other lab has yet added real dots; fallback dots are not positions measured on a real model.
- Next step: Have each lab register its real touch targets via window.PhysicsLab.touchTargets, measured on a real loaded model; remove or clearly label the fallback dots.
- Source: repo docs/wireup-status.md, docs/friend-ideas-safe-wiring.md, docs/all-models-wiring-status.md, docs/scarlett-madelyn-wiring-status.md, workspace hold-none-work tracks (see header)
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-031 — Live-browser registration NOT verified for any served lab — **REMAINING**
- Where: repo: index.html script tags + lab/lab-touch.js, lab/lab-save.js, lab/lab-rapier-bridge.js, lab/lab-exertion.js, lab/lab-bulge.js, lab/lab-glbimport.js
- Blocker: Labs register only if window.PhysicsLab exists when their scripts load. Registration was checked in a Node stub test only, never in a real browser. Subagents cannot operate the live browser.
- Next step: Parent (or a live-browser task) opens the deployed build and confirms every served lab registers, in order, with the result written into a test log. Covers touch, save, bridge, exertion, bulge, glbimport, and all hold-none labs.
- Source: repo docs/wireup-status.md, docs/friend-ideas-safe-wiring.md, docs/all-models-wiring-status.md, docs/scarlett-madelyn-wiring-status.md, workspace hold-none-work tracks (see header)
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-032 — Phone test NOT done for any served lab — **REMAINING**
- Where: repo: served app on a real phone (not desktop resized)
- Blocker: Touch feel, IndexedDB in a real mobile browser, and behaviour on a real model are all untested. No phone has run the new labs.
- Next step: Run the served build on Jay's Android phone: tap/poke, pinch, save/load, exertion/bulge/glbimport labs, on a real model; record phone model + browser + result per lab.
- Source: repo docs/wireup-status.md, docs/friend-ideas-safe-wiring.md, docs/all-models-wiring-status.md, docs/scarlett-madelyn-wiring-status.md, workspace hold-none-work tracks (see header)
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-033 — Real-model test NOT done for any served lab — **REMAINING**
- Where: repo: served app with a real model loaded (not a 2D demo, not a blob)
- Blocker: Physics numbers in the app are still defaults, not per-character measurements. Bulge demo is 2D only; softbody is a blob; touch dots are placeholders.
- Next step: Load a real model in the served viewer and test poke, jiggle, softbody, bulge, exertion, and save/load on that model; record which model and what moved.
- Source: repo docs/wireup-status.md, docs/friend-ideas-safe-wiring.md, docs/all-models-wiring-status.md, docs/scarlett-madelyn-wiring-status.md, workspace hold-none-work tracks (see header)
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-034 — Per-character physics profiles NOT confirmed for any character — **REMAINING**
- Where: repo: content/profiles/ + content/on-disk-models.json (defaults only, never auto-applied)
- Blocker: Jay confirms per character in a preview first — that confirmation has not happened for any character, including Scarlett, Madelyn, the all-models 10, and the held-back 13.
- Next step: For each character in turn: preview, measure, confirm the profile with Jay, then mark that character confirmed in this checklist. Defaults stay defaults until then.
- Source: repo docs/wireup-status.md, docs/friend-ideas-safe-wiring.md, docs/all-models-wiring-status.md, docs/scarlett-madelyn-wiring-status.md, workspace hold-none-work tracks (see header)
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-035 — Scarlett & Madelyn profiles, menu entries, and templates: workspace only, NOT landed — **REMAINING**
- Where: workspace: ~/workspace/hold-none-work/content/profiles/scarlett.json + madelyn.json, ~/workspace/hold-none-work/menu/scarlett-madelyn-entries.json, ~/workspace/hold-none-work/templates/scarlett-madelyn-templates.json + .md; repo targets: content/profiles/scarlett.json, content/profiles/madelyn.json, content/models.json append, docs/animation-templates/
- Blocker: Parent has not yet pushed these UTF-8 files, and none has been verified back from repo HEAD. Profiles are defaults only, not auto-applied.
- Next step: Parent pushes the UTF-8 files, then re-reads repo HEAD and confirms each file is actually there before reporting it landed; then append/verify the two device-only menu entries in content/models.json.
- Source: repo docs/wireup-status.md, docs/friend-ideas-safe-wiring.md, docs/all-models-wiring-status.md, docs/scarlett-madelyn-wiring-status.md, workspace hold-none-work tracks (see header)
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-036 — Scarlett & Madelyn phone GLBs: landing route owed (binary, not snapshot-pushable) — **REMAINING**
- Where: workspace: ~/workspace/hold-none-work/phone-glbs/scarlett_phone.glb (739,108 bytes, 37,985 tris, 1,111 bones, Action.001 1–72) and madelyn_phone.glb (947,824 bytes, 48,352 tris, 522 bones, Action.001 1–72); repo target: none yet
- Blocker: Binary GLBs cannot go through the UTF-8 snapshot push. No route (Git LFS / release asset / direct private upload) has been chosen for these two.
- Next step: Jay/parent chooses a route per file, uploads, then verifies the file back from that route (size + tris + clip) before reporting it landed. Served viewer must include the Meshopt decoder (both files need EXT_meshopt_compression).
- Source: repo docs/wireup-status.md, docs/friend-ideas-safe-wiring.md, docs/all-models-wiring-status.md, docs/scarlett-madelyn-wiring-status.md, workspace hold-none-work tracks (see header)
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-037 — Scarlett & Madelyn true skin repair still needs real textures — **REMAINING**
- Where: repo: examples/scarlett/, examples/madelyn/ (originals untouched); workspace phone GLBs are clay gray 0.8
- Blocker: No usable skin diffuse exists in either source GLB, and no on-disk source blends or texture packs were found. MPFB skin textures do not map to these UVs and were correctly not forced on.
- Next step: Jay supplies the real skin textures, or a correctly-UV-mapped source is found; then re-slot onto Scarlett Torso/Face/Legs/Arms/Neck and Madelyn body_anthro.001, re-export, re-verify. Until then the clay look is honest, not a bug.
- Source: repo docs/wireup-status.md, docs/friend-ideas-safe-wiring.md, docs/all-models-wiring-status.md, docs/scarlett-madelyn-wiring-status.md, workspace hold-none-work tracks (see header)
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-038 — Scarlett shape-key playback NOT wired or tested — **REMAINING**
- Where: repo: examples/scarlett/Scarlett.glb (15 shape keys on the source body mesh); workspace phone GLB
- Blocker: Shape keys exist on the source body mesh but no playback path was wired or tested.
- Next step: Wire shape-key playback for Scarlett's body mesh and test it on a real load; record which keys play and which do not.
- Source: repo docs/wireup-status.md, docs/friend-ideas-safe-wiring.md, docs/all-models-wiring-status.md, docs/scarlett-madelyn-wiring-status.md, workspace hold-none-work tracks (see header)
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-039 — Scarlett & Madelyn retarget polish still open — **REMAINING**
- Where: workspace: phone GLBs with Action.001 (rotation-only retarget from Tobi CMU135_04_boxing)
- Blocker: Rotation-only retarget is coherent and moving, but Scarlett shows minor axis twist on limbs and Madelyn's legs read slightly knock-kneed at some frames; hips translation was not copied (by design, to avoid scale shear).
- Next step: If Jay wants it: a polished world-space retarget or hand-cleaned pass on the same clip, re-render-checked at frames 1/36/72 against the Tobi source.
- Source: repo docs/wireup-status.md, docs/friend-ideas-safe-wiring.md, docs/all-models-wiring-status.md, docs/scarlett-madelyn-wiring-status.md, workspace hold-none-work tracks (see header)
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-040 — All-models 10: GLB landing route choice still owed — **REMAINING**
- Where: repo: docs/all-models-manifest.md, content/on-disk-models.json (10 menu + 17 held back); workspace: ~/workspace/all-models-work/phone-glbs/
- Blocker: Served menu has 10 device-only entries that tell the user to load the phone GLB from their own device. That is honest wiring, not a broken stub — but no repo landing route has been chosen for those GLBs.
- Next step: Jay/parent chooses LFS / release / direct upload per model (same per-model rule as the held-back list), uploads, verifies back, then updates the manifest. Phone, real-model, live-browser, poke, and profile checks for these 10 are covered by the cross-cutting items above.
- Source: repo docs/wireup-status.md, docs/friend-ideas-safe-wiring.md, docs/all-models-wiring-status.md, docs/scarlett-madelyn-wiring-status.md, workspace hold-none-work tracks (see header)
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-041 — Held-back phone GLB NOT in the repo: Astra (GitHub release asset, 2,566,172 bytes) — **REMAINING**
- Where: workspace: ~/workspace/hold-none-work/phone-glbs/astra_phone.glb (32,314 tris, 1,099 joints, 0 images, AUTHORED_idle_60); repo target: none yet (device-only menu entry only; commit 0441442 landed menu entries, measurement log, templates, Wolf moving lab and scripts — GLBs explicitly device-only, not in repo)
- Blocker: Binary GLB cannot go through the UTF-8 snapshot push. Route is named in ~/workspace/hold-none-work/held-back/held-back-menu-entries.json but the upload itself has not happened or been verified back.
- Next step: Upload via GitHub release asset, verify the file back from that route (bytes, tris, clip), then update the menu entry from device-only to landed. Private use only; Adri/Kiriko redistribution is blocked until Jay confirms Genesis ownership (see Daz item below).
- Source: workspace ~/workspace/hold-none-work/held-back/held-back-menu-entries.json + ~/workspace/hold-none-work/phone-glbs/; repo HEAD 0441442 commit message
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-042 — Held-back phone GLB NOT in the repo: Adri v5.2 (Git LFS, 85,331,312 bytes) — **REMAINING**
- Where: workspace: ~/workspace/hold-none-work/phone-glbs/adri_phone.glb; repo target: none yet (device-only menu entry only; commit 0441442 landed menu entries, measurement log, templates, Wolf moving lab and scripts — GLBs explicitly device-only, not in repo)
- Blocker: Binary GLB cannot go through the UTF-8 snapshot push. Route is named in ~/workspace/hold-none-work/held-back/held-back-menu-entries.json but the upload itself has not happened or been verified back.
- Next step: Upload via Git LFS, verify the file back from that route (bytes, tris, clip), then update the menu entry from device-only to landed. Private use only; Adri/Kiriko redistribution is blocked until Jay confirms Genesis ownership (see Daz item below).
- Source: workspace ~/workspace/hold-none-work/held-back/held-back-menu-entries.json + ~/workspace/hold-none-work/phone-glbs/; repo HEAD 0441442 commit message
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-043 — Held-back phone GLB NOT in the repo: Kiriko Blacked (Git LFS, 45,569,364 bytes) — **REMAINING**
- Where: workspace: ~/workspace/hold-none-work/phone-glbs/kiriko_phone.glb; repo target: none yet (device-only menu entry only; commit 0441442 landed menu entries, measurement log, templates, Wolf moving lab and scripts — GLBs explicitly device-only, not in repo)
- Blocker: Binary GLB cannot go through the UTF-8 snapshot push. Route is named in ~/workspace/hold-none-work/held-back/held-back-menu-entries.json but the upload itself has not happened or been verified back.
- Next step: Upload via Git LFS, verify the file back from that route (bytes, tris, clip), then update the menu entry from device-only to landed. Private use only; Adri/Kiriko redistribution is blocked until Jay confirms Genesis ownership (see Daz item below).
- Source: workspace ~/workspace/hold-none-work/held-back/held-back-menu-entries.json + ~/workspace/hold-none-work/phone-glbs/; repo HEAD 0441442 commit message
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-044 — Held-back phone GLB NOT in the repo: Build-A-Bod Female 1.3 (GitHub release asset, 1,659,664 bytes) — **REMAINING**
- Where: workspace: ~/workspace/hold-none-work/phone-glbs/buildabod_phone.glb; repo target: none yet (device-only menu entry only; commit 0441442 landed menu entries, measurement log, templates, Wolf moving lab and scripts — GLBs explicitly device-only, not in repo)
- Blocker: Binary GLB cannot go through the UTF-8 snapshot push. Route is named in ~/workspace/hold-none-work/held-back/held-back-menu-entries.json but the upload itself has not happened or been verified back.
- Next step: Upload via GitHub release asset, verify the file back from that route (bytes, tris, clip), then update the menu entry from device-only to landed. Private use only; Adri/Kiriko redistribution is blocked until Jay confirms Genesis ownership (see Daz item below).
- Source: workspace ~/workspace/hold-none-work/held-back/held-back-menu-entries.json + ~/workspace/hold-none-work/phone-glbs/; repo HEAD 0441442 commit message
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-045 — Held-back phone GLB NOT in the repo: Rahkasa (GitHub release asset, 3,293,976 bytes) — **REMAINING**
- Where: workspace: ~/workspace/hold-none-work/phone-glbs/rahkasa_phone.glb; repo target: none yet (device-only menu entry only; commit 0441442 landed menu entries, measurement log, templates, Wolf moving lab and scripts — GLBs explicitly device-only, not in repo)
- Blocker: Binary GLB cannot go through the UTF-8 snapshot push. Route is named in ~/workspace/hold-none-work/held-back/held-back-menu-entries.json but the upload itself has not happened or been verified back.
- Next step: Upload via GitHub release asset, verify the file back from that route (bytes, tris, clip), then update the menu entry from device-only to landed. Private use only; Adri/Kiriko redistribution is blocked until Jay confirms Genesis ownership (see Daz item below).
- Source: workspace ~/workspace/hold-none-work/held-back/held-back-menu-entries.json + ~/workspace/hold-none-work/phone-glbs/; repo HEAD 0441442 commit message
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-046 — Held-back phone GLB NOT in the repo: The Wolf + Rig — Women's version (Git LFS, 3,342,616 bytes) — **REMAINING**
- Where: workspace: ~/workspace/hold-none-work/phone-glbs/wolf_womens_phone.glb; repo target: none yet (device-only menu entry only; commit 0441442 landed menu entries, measurement log, templates, Wolf moving lab and scripts — GLBs explicitly device-only, not in repo)
- Blocker: Binary GLB cannot go through the UTF-8 snapshot push. Route is named in ~/workspace/hold-none-work/held-back/held-back-menu-entries.json but the upload itself has not happened or been verified back.
- Next step: Upload via Git LFS, verify the file back from that route (bytes, tris, clip), then update the menu entry from device-only to landed. Private use only; Adri/Kiriko redistribution is blocked until Jay confirms Genesis ownership (see Daz item below).
- Source: workspace ~/workspace/hold-none-work/held-back/held-back-menu-entries.json + ~/workspace/hold-none-work/phone-glbs/; repo HEAD 0441442 commit message
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-047 — Held-back phone GLB NOT in the repo: The Wolf — Werewolf version (Drive GLB, rigged) (Git LFS, 6,650,388 bytes) — **REMAINING**
- Where: workspace: ~/workspace/hold-none-work/phone-glbs/wolf_werewolf_phone.glb (+ wolf_werewolf_static_phone.glb); repo target: none yet (device-only menu entry only; commit 0441442 landed menu entries, measurement log, templates, Wolf moving lab and scripts — GLBs explicitly device-only, not in repo)
- Blocker: Binary GLB cannot go through the UTF-8 snapshot push. Route is named in ~/workspace/hold-none-work/held-back/held-back-menu-entries.json but the upload itself has not happened or been verified back.
- Next step: Upload via Git LFS, verify the file back from that route (bytes, tris, clip), then update the menu entry from device-only to landed. Private use only; Adri/Kiriko redistribution is blocked until Jay confirms Genesis ownership (see Daz item below).
- Source: workspace ~/workspace/hold-none-work/held-back/held-back-menu-entries.json + ~/workspace/hold-none-work/phone-glbs/; repo HEAD 0441442 commit message
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-048 — Held-back phone GLB NOT in the repo: Milking machine v1.03 (GitHub release asset, 7,107,572 bytes) — **REMAINING**
- Where: workspace: ~/workspace/hold-none-work/phone-glbs/milking_v103_phone.glb; repo target: none yet (device-only menu entry only; commit 0441442 landed menu entries, measurement log, templates, Wolf moving lab and scripts — GLBs explicitly device-only, not in repo)
- Blocker: Binary GLB cannot go through the UTF-8 snapshot push. Route is named in ~/workspace/hold-none-work/held-back/held-back-menu-entries.json but the upload itself has not happened or been verified back.
- Next step: Upload via GitHub release asset, verify the file back from that route (bytes, tris, clip), then update the menu entry from device-only to landed. Private use only; Adri/Kiriko redistribution is blocked until Jay confirms Genesis ownership (see Daz item below).
- Source: workspace ~/workspace/hold-none-work/held-back/held-back-menu-entries.json + ~/workspace/hold-none-work/phone-glbs/; repo HEAD 0441442 commit message
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-049 — Held-back phone GLB NOT in the repo: Milking machine v1.02 (GitHub release asset, 7,095,900 bytes) — **REMAINING**
- Where: workspace: ~/workspace/hold-none-work/phone-glbs/milking_v102_phone.glb; repo target: none yet (device-only menu entry only; commit 0441442 landed menu entries, measurement log, templates, Wolf moving lab and scripts — GLBs explicitly device-only, not in repo)
- Blocker: Binary GLB cannot go through the UTF-8 snapshot push. Route is named in ~/workspace/hold-none-work/held-back/held-back-menu-entries.json but the upload itself has not happened or been verified back.
- Next step: Upload via GitHub release asset, verify the file back from that route (bytes, tris, clip), then update the menu entry from device-only to landed. Private use only; Adri/Kiriko redistribution is blocked until Jay confirms Genesis ownership (see Daz item below).
- Source: workspace ~/workspace/hold-none-work/held-back/held-back-menu-entries.json + ~/workspace/hold-none-work/phone-glbs/; repo HEAD 0441442 commit message
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-050 — Held-back phone GLB NOT in the repo: Lady Annalie (Ann v1.11) (GitHub release asset, 35,585,184 bytes) — **REMAINING**
- Where: workspace: ~/workspace/hold-none-work/phone-glbs/ann_phone.glb; repo target: none yet (device-only menu entry only; commit 0441442 landed menu entries, measurement log, templates, Wolf moving lab and scripts — GLBs explicitly device-only, not in repo)
- Blocker: Binary GLB cannot go through the UTF-8 snapshot push. Route is named in ~/workspace/hold-none-work/held-back/held-back-menu-entries.json but the upload itself has not happened or been verified back.
- Next step: Upload via GitHub release asset, verify the file back from that route (bytes, tris, clip), then update the menu entry from device-only to landed. Private use only; Adri/Kiriko redistribution is blocked until Jay confirms Genesis ownership (see Daz item below).
- Source: workspace ~/workspace/hold-none-work/held-back/held-back-menu-entries.json + ~/workspace/hold-none-work/phone-glbs/; repo HEAD 0441442 commit message
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-051 — Held-back phone GLB NOT in the repo: GoldenThumbs Feminine Humanoid Base (direct private upload, 711,760 bytes) — **REMAINING**
- Where: workspace: ~/workspace/hold-none-work/phone-glbs/goldenthumbs_phone.glb; repo target: none yet (device-only menu entry only; commit 0441442 landed menu entries, measurement log, templates, Wolf moving lab and scripts — GLBs explicitly device-only, not in repo)
- Blocker: Binary GLB cannot go through the UTF-8 snapshot push. Route is named in ~/workspace/hold-none-work/held-back/held-back-menu-entries.json but the upload itself has not happened or been verified back.
- Next step: Upload via direct private upload, verify the file back from that route (bytes, tris, clip), then update the menu entry from device-only to landed. Private use only; Adri/Kiriko redistribution is blocked until Jay confirms Genesis ownership (see Daz item below).
- Source: workspace ~/workspace/hold-none-work/held-back/held-back-menu-entries.json + ~/workspace/hold-none-work/phone-glbs/; repo HEAD 0441442 commit message
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-052 — Held-back phone GLB NOT in the repo: Blender Studio Human Base — Female Realistic (direct private upload, 1,639,864 bytes) — **REMAINING**
- Where: workspace: ~/workspace/hold-none-work/phone-glbs/studio_female_realistic_phone.glb; repo target: none yet (device-only menu entry only; commit 0441442 landed menu entries, measurement log, templates, Wolf moving lab and scripts — GLBs explicitly device-only, not in repo)
- Blocker: Binary GLB cannot go through the UTF-8 snapshot push. Route is named in ~/workspace/hold-none-work/held-back/held-back-menu-entries.json but the upload itself has not happened or been verified back.
- Next step: Upload via direct private upload, verify the file back from that route (bytes, tris, clip), then update the menu entry from device-only to landed. Private use only; Adri/Kiriko redistribution is blocked until Jay confirms Genesis ownership (see Daz item below).
- Source: workspace ~/workspace/hold-none-work/held-back/held-back-menu-entries.json + ~/workspace/hold-none-work/phone-glbs/; repo HEAD 0441442 commit message
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-053 — Held-back phone GLB NOT in the repo: Halloween toys 2 (HTST2) (GitHub release asset, 13,708,108 bytes) — **REMAINING**
- Where: workspace: ~/workspace/hold-none-work/phone-glbs/htst2_phone.glb; repo target: none yet (device-only menu entry only; commit 0441442 landed menu entries, measurement log, templates, Wolf moving lab and scripts — GLBs explicitly device-only, not in repo)
- Blocker: Binary GLB cannot go through the UTF-8 snapshot push. Route is named in ~/workspace/hold-none-work/held-back/held-back-menu-entries.json but the upload itself has not happened or been verified back.
- Next step: Upload via GitHub release asset, verify the file back from that route (bytes, tris, clip), then update the menu entry from device-only to landed. Private use only; Adri/Kiriko redistribution is blocked until Jay confirms Genesis ownership (see Daz item below).
- Source: workspace ~/workspace/hold-none-work/held-back/held-back-menu-entries.json + ~/workspace/hold-none-work/phone-glbs/; repo HEAD 0441442 commit message
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-054 — Held-back .blend sources and Wolf moving lab: workspace only, no live/phone test — **REMAINING**
- Where: workspace: ~/workspace/hold-none-work/held-back/ann_v111_repaired.blend, goldenthumbs_rigged.blend, milking_v102/v103_repaired.blend, wolf_werewolf_rigged.blend, wetness shader .blend, wolf-moving-lab.html, wolf-frames/
- Blocker: .blend files are binary and cannot go through the snapshot push; the Wolf moving lab was built for a browser but no live-browser or phone run is recorded for it.
- Next step: Choose a private route for each .blend (or keep device-local and say so), run the Wolf moving lab in a live browser and on a phone with the phone GLB loaded from the device, and log the result.
- Source: repo docs/wireup-status.md, docs/friend-ideas-safe-wiring.md, docs/all-models-wiring-status.md, docs/scarlett-madelyn-wiring-status.md, workspace hold-none-work tracks (see header)
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-055 — Friend-ideas bulge on a real model mesh NOT done — **REMAINING**
- Where: repo: lab/lab-bulge.js (2D demo); workspace local: ~/workspace/hold-none-work/ (friend-ideas local modules in repo local/friend-ideas/ per docs/friend-ideas-safe-wiring.md)
- Blocker: Bulge math (falloff = max(0, 1 - distance / radius), gentle pulse tied to the meter) is proven in 2D only; applying it to a real model mesh is a separate step.
- Next step: Apply bulge math to a real loaded model mesh, test grab + pulse on that mesh, record the result. Do not present the 2D demo as a real-model result.
- Source: repo docs/wireup-status.md, docs/friend-ideas-safe-wiring.md, docs/all-models-wiring-status.md, docs/scarlett-madelyn-wiring-status.md, workspace hold-none-work tracks (see header)
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-056 — Friend-ideas GLB check on a real GLB NOT done — **REMAINING**
- Where: repo: lab/lab-glbimport.js (Mobile GLB Check, check only)
- Blocker: The check was tested on a made-up GLB in Node only, not on the in-repo Chatur GLB or any other real file.
- Next step: Run the served GLB check on a real file (Chatur first, then one held-back phone GLB) and record header, Draco/Meshopt flags, clips, and size.
- Source: repo docs/wireup-status.md, docs/friend-ideas-safe-wiring.md, docs/all-models-wiring-status.md, docs/scarlett-madelyn-wiring-status.md, workspace hold-none-work tracks (see header)
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-057 — Friend-ideas per-character confirmation NOT done — **REMAINING**
- Where: repo: lab/lab-exertion.js (meter 0–1, heat 37–40.5 C), bulge, exertion audio (off by default), sheen
- Blocker: No meter, sheen, or audio setting is applied to any character until Jay confirms it in a preview, per character. Audio is off by default and must stay that way until confirmed.
- Next step: Jay previews and confirms meter/sheen/audio settings per character, one at a time; mark each character confirmed in this checklist. Nothing is auto-applied.
- Source: repo docs/wireup-status.md, docs/friend-ideas-safe-wiring.md, docs/all-models-wiring-status.md, docs/scarlett-madelyn-wiring-status.md, workspace hold-none-work tracks (see header)
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

## C. Chimera Phase 1 first start — 6 items, 0 done, 6 remaining

### PC-058 — Chimera Phase 1 PWA live-browser run B1–B8 NOT verified — **REMAINING**
- Where: workspace: ~/workspace/hold-none-work/phase1/pwa/index.html, app.js, styles.css; checklist: ~/workspace/hold-none-work/phase1/verification-checklist.md
- Blocker: Subagents cannot operate the live browser. Code checks pass (34 PASS, 1 FAIL in the check script, not in the flow — see test-log.md), but no live browser run exists.
- Next step: Parent/live-browser task runs B1–B8 in sequence in a real browser: boot → menu → select → tutorial (5 steps, each ticks only when done) → first goal → Maker → Settings → real-phone check; writes results into phase1/test-log.md before Phase 1 is called done.
- Source: repo docs/wireup-status.md, docs/friend-ideas-safe-wiring.md, docs/all-models-wiring-status.md, docs/scarlett-madelyn-wiring-status.md, workspace hold-none-work tracks (see header)
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-059 — Chimera Phase 1 Unreal lane U1–U7 NOT verified (plan/skeleton only) — **REMAINING**
- Where: workspace: ~/workspace/hold-none-work/phase1/unreal-phase1-flow-map.md; ~/workspace/hold-none-work/lyra/unreal-skeleton/PhysiqueLab.uproject
- Blocker: No Editor machine on this VM. Fab claim (U1) is also the Lyra Fab item below — counted once there, still owed here. U2–U7 need a Windows/macOS Editor machine.
- Next step: On an Editor machine: open fresh 5.8 Lyra, compile, smoke-test front end/Settings/Expanse/Convolution, confirm S1–S15 names, add PL_Core then PL_CharacterWheel, test the Phase 1 Experience in sequence, package for a real phone with the touch interface set deliberately (not None).
- Source: repo docs/wireup-status.md, docs/friend-ideas-safe-wiring.md, docs/all-models-wiring-status.md, docs/scarlett-madelyn-wiring-status.md, workspace hold-none-work tracks (see header)
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-060 — Chimera Phase 1 workspace files NOT pushed to the repo — **REMAINING**
- Where: workspace: ~/workspace/hold-none-work/phase1/ (README, pwa/, verify-pwa.js, unreal-phase1-flow-map.md, docs/chimera-vs-lyra-divergence.md, verification-checklist.md, test-log.md)
- Blocker: This subagent does not push; the parent has not yet pushed these files, and none has been verified back from repo HEAD. (Repo commit 524fdc1 'Phase 1 first-run flow' is a related earlier landing — do not assume it contains these exact workspace files.)
- Next step: Parent pushes the UTF-8 files, then re-reads repo HEAD and confirms each file is actually there before reporting it landed.
- Source: repo docs/wireup-status.md, docs/friend-ideas-safe-wiring.md, docs/all-models-wiring-status.md, docs/scarlett-madelyn-wiring-status.md, workspace hold-none-work tracks (see header)
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-061 — Chimera Phase 1 first start on a REAL model NOT done — **REMAINING**
- Where: workspace: ~/workspace/hold-none-work/phase1/pwa/app.js (canvas preview figure)
- Blocker: The Phase 1 preview is a simple canvas figure with a spring bounce when poked. It is NOT a real character model, NOT a real body simulation, and NOT proof a real model loads or phone physics runs at a given speed.
- Next step: Replace the canvas preview step by step with a real loaded model, a real animation clip, and real soft-body physics; test the full first-start sequence (pick model → pick animation → test physics → save) on that real model, on a phone.
- Source: repo docs/wireup-status.md, docs/friend-ideas-safe-wiring.md, docs/all-models-wiring-status.md, docs/scarlett-madelyn-wiring-status.md, workspace hold-none-work tracks (see header)
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-062 — Chimera mixing layer workspace files NOT pushed; tests are Node-only — **REMAINING**
- Where: workspace: ~/workspace/hold-none-work/chimera/chimera-lab.js, chimera-test-build.html, build-chimera-test.js, chimera-scope.md, chimera-test-log.md (8/8 chimera tests pass)
- Blocker: No GitHub push by the subagent; no Blender 5.2 run, no Unreal Editor 5.8 run, no Lyra build packaged, no phone test, no camera test, no Mixamo download, no SmutBase download, no Aura AI session, no live browser visit, no purchase.
- Next step: Parent pushes the UTF-8 files and verifies back from HEAD; then run the chimera test build in a live browser and on a phone with a real model before calling it done.
- Source: repo docs/wireup-status.md, docs/friend-ideas-safe-wiring.md, docs/all-models-wiring-status.md, docs/scarlett-madelyn-wiring-status.md, workspace hold-none-work tracks (see header)
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-063 — Chimera test build NOT wired into the served app — **REMAINING**
- Where: workspace: ~/workspace/hold-none-work/chimera/chimera-test-build.html; repo: served app lab list
- Blocker: The chimera test build is a standalone page; it is not in the served app's lab list, index.html script tags, or sw.js.
- Next step: Wire the chimera mixing layer into the served app as a lab (or a clearly labelled standalone page linked from the app), add it to sw.js, and verify registration in a live browser.
- Source: repo docs/wireup-status.md, docs/friend-ideas-safe-wiring.md, docs/all-models-wiring-status.md, docs/scarlett-madelyn-wiring-status.md, workspace hold-none-work tracks (see header)
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

## D. Unreal, Lyra, and Aura — 8 items, 0 done, 8 remaining

### PC-064 — Lyra PWA live test T1–T15 NOT run — **REMAINING**
- Where: workspace: ~/workspace/hold-none-work/lyra/pwa-equivalent-ui/ (index.html, app.js, styles.css, labs-register.json, mapping.md) + TESTING.md
- Blocker: Syntax checks pass (node --check on app.js, 12 JSON files parse), but the page was not opened in a live browser by any subagent.
- Next step: Parent/live-browser task runs T1–T15 (menu, models, wheel, lab, town, fight, settings, back stack, adults gate, real phone T15) against the deployed link and logs each step number, browser/phone, and result.
- Source: repo docs/wireup-status.md, docs/friend-ideas-safe-wiring.md, docs/all-models-wiring-status.md, docs/scarlett-madelyn-wiring-status.md, workspace hold-none-work tracks (see header)
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-065 — Lyra Unreal Editor build NOT done (skeleton only) — **REMAINING**
- Where: workspace: ~/workspace/hold-none-work/lyra/unreal-skeleton/PhysiqueLab.uproject (EngineAssociation 5.8, 75 plugins, PL_Core/PL_CharacterWheel/PL_Lab/PL_World/PL_LifeSim/PL_Fight/PL_Physics listed), Config/, GameFeatures.json
- Blocker: No Unreal Editor on this Linux VM (Ubuntu, no GPU). No .uproject was opened, compiled, or packaged here. Skeleton is text/checklist only — no Content, no binaries, no Lyra source.
- Next step: On a Windows/macOS Editor machine: open the skeleton, compile, smoke-test, then add Game Features one at a time in Path A layer order with a smoke test each.
- Source: repo docs/wireup-status.md, docs/friend-ideas-safe-wiring.md, docs/all-models-wiring-status.md, docs/scarlett-madelyn-wiring-status.md, workspace hold-none-work tracks (see header)
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-066 — Lyra animation templates have NOT become real clips yet — **REMAINING**
- Where: workspace: ~/workspace/hold-none-work/lyra/templates/animation-idle.json, animation-walk.json, animation-wave.json, animation-dance.json, animation-fight-attack.json, animation-how-to-build.md
- Blocker: Templates are keys/timing/joint chains on paper; no clip built from them has been played on a real model.
- Next step: Build a clip in Blender/Unreal from one template (walk first, then idle), retarget it onto a real model, play it, and log the result. Templates stay the starting point, not the finished clip.
- Source: repo docs/wireup-status.md, docs/friend-ideas-safe-wiring.md, docs/all-models-wiring-status.md, docs/scarlett-madelyn-wiring-status.md, workspace hold-none-work tracks (see header)
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-067 — Lyra workspace files NOT pushed; two PWA copies must stay in step — **REMAINING**
- Where: workspace: ~/workspace/hold-none-work/lyra/ (primary) + ~/workspace/hold-none-work/lyra-pwa/ (mirror of the same 6 PWA files)
- Blocker: No push by the subagent. The mirror copy can drift from the primary if only one is updated.
- Next step: Parent pushes lyra/ as primary (and the mirror, or drops the mirror with a note), verifies back from HEAD, and records which copy is canonical so future edits touch one place.
- Source: repo docs/wireup-status.md, docs/friend-ideas-safe-wiring.md, docs/all-models-wiring-status.md, docs/scarlett-madelyn-wiring-status.md, workspace hold-none-work tracks (see header)
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-068 — Fresh 5.8 Lyra from Fab / Launcher NOT claimed — **REMAINING**
- Where: workspace: ~/workspace/hold-none-work/lyra/lyra-5.8-path-a-plan.md (Path A: keep 5.3 tagged lyra-5.3-keep untouched, fresh 5.8 in a new folder)
- Blocker: Fab claim is Jay's step (Epic sign-in, never a password in chat). Not claimed, not downloaded, not signed in to here. Do not mix 5.3 Content with a 5.8 engine.
- Next step: Jay claims fresh 5.8 Lyra from Fab/Launcher in a new folder, confirms it is in his library, then the Path A merge proceeds one Game Feature at a time.
- Source: repo docs/wireup-status.md, docs/friend-ideas-safe-wiring.md, docs/all-models-wiring-status.md, docs/scarlett-madelyn-wiring-status.md, workspace hold-none-work tracks (see header)
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-069 — Aura AI has been signed in but NEVER used on a project — **REMAINING**
- Where: workspace: ~/workspace/lyra-aura-wiring-plan.md (companion to the stub audit); Aura account: Google sign-in, Free Plan (expiring Nov 16 per master checklist)
- Blocker: Aura has no Linux installer (Unreal-Windows, Unreal-Windows (Fab), macOS only; Windows UE 5.4–5.8, macOS Apple Silicon UE 5.7–5.8). No installer downloaded, no Unreal project changed, no Aura work ever shown to Jay.
- Next step: On a Windows (or Mac) machine: install Aura, open the Unreal project there, run one real Aura task on a real project, and show Jay the result. This Linux VM cannot run it.
- Source: repo docs/wireup-status.md, docs/friend-ideas-safe-wiring.md, docs/all-models-wiring-status.md, docs/scarlett-madelyn-wiring-status.md, workspace hold-none-work tracks (see header)
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-070 — Unreal IK retarget map NOT applied in the Editor on a real model — **REMAINING**
- Where: workspace: ~/workspace/hold-none-work/tools/unreal/ik-retarget-map.json; repo: docs/ik-retarget-map.json (from finish-everything run 1)
- Blocker: The map is a JSON plan (21 canonical jobs). No Editor retarget, no retargeted clip exported from Unreal, no result shown.
- Next step: In the Editor: apply the IK retarget map to a real model, export a retargeted clip, play it, and log bone coverage and any twist/knee issues (same honesty bar as the Blender retarget).
- Source: repo docs/wireup-status.md, docs/friend-ideas-safe-wiring.md, docs/all-models-wiring-status.md, docs/scarlett-madelyn-wiring-status.md, workspace hold-none-work tracks (see header)
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-071 — Daz Genesis ownership NOT proven — Daz use stays skipped — **REMAINING**
- Where: workspace: ~/workspace/hold-none-work/lyra/usable-list-report.md (Daz Genesis via Diffeomorphic: SKIPPED)
- Blocker: Kiriko materials are DAZ/Diffeomorphic node groups and Adri is Diffeomorphic-based, but that is a Genesis-content flag, not proof Jay owns the Genesis content. No Daz content was downloaded in the Lyra job. Redistribution of Adri/Kiriko phone GLBs is blocked until ownership is confirmed.
- Next step: Jay provides ownership evidence if he has it; then add a new row to usable-list-report.md and only then lift the redistribution block. Until then: private use only, no redistribution, no assumption.
- Source: repo docs/wireup-status.md, docs/friend-ideas-safe-wiring.md, docs/all-models-wiring-status.md, docs/scarlett-madelyn-wiring-status.md, workspace hold-none-work tracks (see header)
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

## E. Tools (prototypes, Mixamo, Yarn, MediaPipe) — 7 items, 0 done, 7 remaining

### PC-072 — Tools workspace files NOT pushed to the repo — **REMAINING**
- Where: workspace: ~/workspace/hold-none-work/tools/ (prototypes, rapier-drop-standalone.mjs, yarn-runner.js, smart-objects.js, mediapipe-pose-map.js, shrink-glbs.js, glb-inspect.js, retarget-maps.json, blender/rigify-jiggle-setup.py, blender/mhx-rig-check.py, unreal/ik-retarget-map.json, tools-wiring.md, test-log.md, run-all-tests.sh)
- Blocker: No push by the subagent; none of these files has been verified back from repo HEAD. (Repo commit 6f33974 'Tools scripts' is a related earlier landing — do not assume it contains these exact workspace files.)
- Next step: Parent pushes the UTF-8/tool files, verifies back from HEAD, and records which tool scripts are repo tools vs workspace prototypes.
- Source: repo docs/wireup-status.md, docs/friend-ideas-safe-wiring.md, docs/all-models-wiring-status.md, docs/scarlett-madelyn-wiring-status.md, workspace hold-none-work tracks (see header)
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-073 — Tools Node tests only: WASM load, camera, and video-mode loop NOT tested — **REMAINING**
- Where: workspace: ~/workspace/hold-none-work/tools/test-log.md (12 pass, 0 fail, 1 skipped — Rapier node:test skip; 11 HS2 tests pass in the same log run)
- Blocker: Tests are Node unit tests. Model download, WASM load, webcam/phone camera, and VIDEO-mode loop were explicitly not tested.
- Next step: Run the Rapier drop with real WASM loading, open a real camera (with permission) for MediaPipe pose/face, and run the video-mode loop on a real clip; log each result separately from the Node tests.
- Source: repo docs/wireup-status.md, docs/friend-ideas-safe-wiring.md, docs/all-models-wiring-status.md, docs/scarlett-madelyn-wiring-status.md, workspace hold-none-work tracks (see header)
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-074 — Blender jiggle setup NOT verified as a real simulation on a real model — **REMAINING**
- Where: workspace: ~/workspace/hold-none-work/tools/blender/rigify-jiggle-setup.py, mhx-rig-check.py
- Blocker: MHX check passes on a full MHX list; Rigify jiggle values are recipes. No verified jiggle simulation motion on a real Blender model is recorded in the tools test log.
- Next step: Run the Rigify jiggle setup on a real rigged model in Blender, record tip motion / settle behaviour, and fix or report any KeyError/NaN-style failure instead of presenting values as a verified sim.
- Source: repo docs/wireup-status.md, docs/friend-ideas-safe-wiring.md, docs/all-models-wiring-status.md, docs/scarlett-madelyn-wiring-status.md, workspace hold-none-work tracks (see header)
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-075 — GLB shrink / optimizer NOT landed and NOT run end-to-end with before/after numbers — **REMAINING**
- Where: workspace: ~/workspace/hold-none-work/tools/shrink-glbs.js, glb-inspect.js; repo: (no tools/optimize.mjs — see stub item 21)
- Blocker: Shrink/optimizer code exists as a workspace prototype; no repo optimizer script and no recorded before/after size + tri count + load test on a real GLB in the served lane.
- Next step: Land tools/optimize.mjs (or the shrink script, whichever is canonical — do not land both as if they were different tools), run it on one real GLB, record before/after size, tri count, and load result.
- Source: repo docs/wireup-status.md, docs/friend-ideas-safe-wiring.md, docs/all-models-wiring-status.md, docs/scarlett-madelyn-wiring-status.md, workspace hold-none-work tracks (see header)
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-076 — Mixamo animations: mapped, NO clip downloaded or tested — **REMAINING**
- Where: workspace: ~/workspace/extra3/ (Extra 3 A: 27 clip types mapped to 21 canonical jobs)
- Blocker: Jay's step: Adobe ID sign-in, download clips one at a time, retarget per clip on a real model. No clip has been downloaded or tested.
- Next step: Jay downloads the first clip (walk), the retarget is run on a real model, the clip is played, and the result is logged. Do not present the map as downloaded clips.
- Source: repo docs/wireup-status.md, docs/friend-ideas-safe-wiring.md, docs/all-models-wiring-status.md, docs/scarlett-madelyn-wiring-status.md, workspace hold-none-work tracks (see header)
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-077 — Yarn Spinner + Smart Objects: subset runner only, real runtime and more objects NOT done — **REMAINING**
- Where: workspace: ~/workspace/hold-none-work/tools/yarn-runner.js, smart-objects.js (subset runner, chair Smart Object: find→claim→sit→release)
- Blocker: Dialogue runner is a subset, not the full Yarn runtime; sit values are skeleton values, not measured; no Unreal Smart Object subsystem, no save/load, no bed/desk/TV objects.
- Next step: Wire the real Yarn runtime (or record why the subset stays), add bed/desk/TV Smart Objects with measured values, add save/load, and test the full sit/claim/release loop in the served app.
- Source: repo docs/wireup-status.md, docs/friend-ideas-safe-wiring.md, docs/all-models-wiring-status.md, docs/scarlett-madelyn-wiring-status.md, workspace hold-none-work tracks (see header)
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-078 — MediaPipe Pose/Face + VRM capture: mapping only, NO live capture done — **REMAINING**
- Where: workspace: ~/workspace/hold-none-work/tools/mediapipe-pose-map.js (33 pose landmarks → 21 jobs, 52 blendshapes → ARKit-52, VRM spring bones → jiggle starting values)
- Blocker: On-device WASM only, no cloud, no face upload — but no camera opened, no .task file downloaded, no live capture run.
- Next step: User fetches the .task files, camera permission is granted, live pose/face capture is run on a real person (adult, consented, private), and the landmark-to-jiggle result is logged. Starting values stay starting values until then.
- Source: repo docs/wireup-status.md, docs/friend-ideas-safe-wiring.md, docs/all-models-wiring-status.md, docs/scarlett-madelyn-wiring-status.md, workspace hold-none-work tracks (see header)
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

## F. Team / life-sim and HS2 modding — 3 items, 0 done, 3 remaining

### PC-079 — Team/community + Sims/Tamagotchi systems: landed in repo, NOT wired into the served app or phone-tested — **REMAINING**
- Where: repo: commit 32c2f305 (Team/community + Sims/Tamagotchi systems, original code, 24 checks); workspace: ~/workspace/hold-none-work/team-lifesim/ (sims-tamagotchi.js, team-community.js, designs, tests)
- Blocker: Repo landing is code + tests, not a served-app UI and not a phone test. The served app does not yet show these systems as usable features.
- Next step: Wire team/community and Sims/Tamagotchi systems into the served app UI (or a clearly linked standalone page), then test on a real phone and log the result. Keep the repo landing and the served wiring as two separate checklist steps.
- Source: repo docs/wireup-status.md, docs/friend-ideas-safe-wiring.md, docs/all-models-wiring-status.md, docs/scarlett-madelyn-wiring-status.md, workspace hold-none-work tracks (see header)
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-080 — HS2 modding layer workspace files NOT pushed; no live test, no install feature — **REMAINING**
- Where: workspace: ~/workspace/hold-none-work/hs2-modding/ (character-maker/, studio/, mod-manager.js, plugin-loader.js, tests, better-than-hs2-koikatsu.md, file-structure.md, per-system-report.md)
- Blocker: Tests are Node unit tests only (maker/studio/manager/loader). No live test in a game, in Blender, or on a phone. No zip unpacking, no mesh rendering, no physics. Manager reports updates; installing one is a separate user-confirmed step. Jay's ownership of HS2/Koikatsu was not assumed or verified.
- Next step: Parent pushes the UTF-8 files and verifies back from HEAD; then test maker + studio in a live browser, and only add an install step after a separate user confirmation. No HF-Patch, repack, or game-ownership claim.
- Source: repo docs/wireup-status.md, docs/friend-ideas-safe-wiring.md, docs/all-models-wiring-status.md, docs/scarlett-madelyn-wiring-status.md, workspace hold-none-work tracks (see header)
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-081 — HS2 maker/studio rendering and jiggle/softbody physics NOT done (belongs to the main app) — **REMAINING**
- Where: workspace: ~/workspace/hold-none-work/hs2-modding/character-maker/maker.js, studio/studio.js (validate data, save scene data only)
- Blocker: The maker validates data and the studio saves scene data. Rendering a character and running jiggle/softbody physics belong to the main Physique Lab app, not this modding layer.
- Next step: Wire a maker/studio scene into the main app's renderer and physics labs, test on a real model, and log the result. Do not present data validation as rendering.
- Source: repo docs/wireup-status.md, docs/friend-ideas-safe-wiring.md, docs/all-models-wiring-status.md, docs/scarlett-madelyn-wiring-status.md, workspace hold-none-work tracks (see header)
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

## G. Cleanup, unmerged work, and the URLs list — 7 items, 0 done, 7 remaining

### PC-082 — Staged push folders vs repo HEAD NOT reconciled (duplicates can drift) — **REMAINING**
- Where: workspace: ~/workspace/push-all-models/, push-friendideas/, push-friendideas-served/, push-wireup1/, push-wireup2/, push-wireup3/ (staged copies of content/, docs/, lab/, index.html, sw.js, local/, model-viewer.js)
- Blocker: These folders are staging copies from earlier jobs. Some of their contents have since landed at HEAD (e.g. friend-ideas served labs, wireup labs); which exact files in each folder are still unpushed has not been diffed file by file.
- Next step: Diff each push folder against repo HEAD 0441442 file by file; push only what is still missing, delete or archive the rest with a note, and record the diff result here. Never push a stale copy over a newer HEAD file.
- Source: repo docs/wireup-status.md, docs/friend-ideas-safe-wiring.md, docs/all-models-wiring-status.md, docs/scarlett-madelyn-wiring-status.md, workspace hold-none-work tracks (see header)
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-083 — Duplicate mirrors NOT cleaned up (one canonical copy each) — **REMAINING**
- Where: workspace: ~/workspace/hold-none-work/lyra/pwa-equivalent-ui/ vs lyra-pwa/ ; ~/workspace/all-models-work/phone-glbs/ vs hold-none-work/phone-glbs/ ; ~/workspace/hold-none-work/current_models.json vs models_current.json
- Blocker: Two copies of the same PWA, two phone-GLB sets, and two similarly named model JSON files exist. Editing one copy while the other is served is a real drift risk.
- Next step: Name one canonical copy for each pair, delete or archive the other with a note pointing at the canonical copy, and record the decision in this checklist. Do not keep both as if both were live.
- Source: repo docs/wireup-status.md, docs/friend-ideas-safe-wiring.md, docs/all-models-wiring-status.md, docs/scarlett-madelyn-wiring-status.md, workspace hold-none-work tracks (see header)
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-084 — All-URLs todo list: NOT found — url-audit folder is empty, audit still in progress — **REMAINING**
- Where: workspace: ~/workspace/hold-none-work/url-audit/ (empty folder, checked 2026-11-02); no ordered all-URLs list was found in the workspace tracks read for this checklist
- Blocker: The task order for this checklist names 'the all-URLs todo list already ordered', but no such list was delivered in the workspace tracks read, and the url-audit folder that should hold it is empty. No URLs are invented here.
- Next step: Parent supplies the ordered all-URLs list (or points at the file/job that holds it); then each URL becomes its own checklist row (fetched / checked / landed / blocked) in a future update of this file. Until then this item stays open with this exact blocker, not closed and not guessed.
- Source: repo docs/wireup-status.md, docs/friend-ideas-safe-wiring.md, docs/all-models-wiring-status.md, docs/scarlett-madelyn-wiring-status.md, workspace hold-none-work tracks (see header)
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-085 — Binary-file guard NOT yet proven on a real push (model/video/key files must stay out of the public path) — **REMAINING**
- Where: workspace: ~/workspace/hold-none-work/phone-glbs/*.glb, held-back/*.blend, held-back/wolf-womens-src/, ~/workspace/local-models/ ; repo: .gitignore (landed, see stub item 25)
- Blocker: .gitignore has landed, but no push in this checklist's sources proves that a snapshot push actually excluded every binary (GLB, .blend, texture, video, cookie, key) in practice.
- Next step: Before the next model/video push, run a dry check listing exactly which files the push would include, confirm no binary/private file is in it, and log that check here. Personal-use model files never go into a public repo.
- Source: repo docs/wireup-status.md, docs/friend-ideas-safe-wiring.md, docs/all-models-wiring-status.md, docs/scarlett-madelyn-wiring-status.md, workspace hold-none-work tracks (see header)
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-086 — Godot 4 + Vital.sandbox phone prototype lane: open, not verified — **REMAINING**
- Where: workspace: ~/workspace/five-other/godot/ (per master checklist §F)
- Blocker: Godot is MIT and Vital.sandbox is open (not adult out of the box, patterns only). No verified phone prototype result is recorded in the sources read for this checklist.
- Next step: Verify the Godot phone prototype lane in ~/workspace/five-other/godot/ (build + run on a phone or record why not), or explicitly park it with a reason. Do not present it as done from the master checklist line alone.
- Source: repo docs/wireup-status.md, docs/friend-ideas-safe-wiring.md, docs/all-models-wiring-status.md, docs/scarlett-madelyn-wiring-status.md, workspace hold-none-work tracks (see header)
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-087 — Khronos glTF end-to-end test (Validator + Meshopt + Draco) NOT done on a real GLB — **REMAINING**
- Where: workspace: ~/workspace/five-other/gltf/ (per master checklist §F); MeshoptDecoder already vendored in the repo
- Blocker: Validator is staged and MeshoptDecoder is vendored, but no end-to-end before/after size + load test on a real GLB is recorded.
- Next step: Run Validator + Meshopt (+ Draco check) end-to-end on one real GLB, record before/after size, tri count, and load result in the served viewer.
- Source: repo docs/wireup-status.md, docs/friend-ideas-safe-wiring.md, docs/all-models-wiring-status.md, docs/scarlett-madelyn-wiring-status.md, workspace hold-none-work tracks (see header)
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)

### PC-088 — ffmpeg + yt-dlp + MediaPipe video pipeline: synthetic test only, real video still needed — **REMAINING**
- Where: workspace: ~/workspace/five-other/video/ (per master checklist §F)
- Blocker: No gated download is claimed. The pipeline has only a local synthetic video test; a real user video (phone file or public non-gated clip) is still needed, and the Facebook reel produced no file or motion data.
- Next step: Test the pipeline on a real video supplied by Jay (phone file first) or a public non-gated clip, and log motion notes from continuous playback. Never claim motion data from the Facebook reel.
- Source: repo docs/wireup-status.md, docs/friend-ideas-safe-wiring.md, docs/all-models-wiring-status.md, docs/scarlett-madelyn-wiring-status.md, workspace hold-none-work tracks (see header)
- Last updated: 2026-11-02 (checklist created; repo HEAD 044144207a7b3dfe6d10639b22c20efa283e6342 verified via GitHub connector)
