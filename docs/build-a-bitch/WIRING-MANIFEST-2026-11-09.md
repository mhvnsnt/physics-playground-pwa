# Build-A-Bitch — Wiring Manifest (2026-11-09)

**What this is:** the single index of everything in the Build-A-Bitch programme —
what each system is, where it lives, what research it stands on, and its honest
status. Owner order 2026-11-09: *"Wire it all up 100% in the repo."*

**How to read the status column:**
- **LANDED+verified** — merged to `main` and checked this date against the git
  tree / merged-PR index (GitHub API). Verification run for this manifest:
  2026-11-09, tree listing + `gh pr list --state merged`.
- **RUNNING** — a live lane owns it now; nothing about it is claimed landed.
- **QUEUED** — specified, not started. **GATED** — waiting on an owner decision
  or evaluation the owner reserved for himself.
- **UNVERIFIED** — a claim exists somewhere in the programme records that this
  verification pass could not confirm on main. Nothing in this manifest is
  asserted beyond what the check showed.

---

## 1. Foundations — survey, architecture, principles, schemas

| System | What it is | Where it lives | Research source | Status |
|---|---|---|---|---|
| Phase-1 survey | Industry survey of face/body customisation systems; what exists, licence posture of each | `docs/build-a-bitch/SURVEY-2026-11-08.md` (PR #55) | Primary licence texts + vendor docs, 2026-11-08 | LANDED+verified |
| TOP-20 pull list | The 20 highest-level components: 12 pull-and-wire, 8 documented-not-pulled (licence-blocked, gaps stay gaps) | `docs/build-a-bitch/TOP-20.md` (PR #55) | Survey | LANDED+verified |
| Architecture | System design: face/body parameterisation, dual-home rule (named Build-A-Bitch in Physique Lab only; clean in-universe naming in Western Heart), proving-case target §4, expression & motion signature §6, measurement foundation | `docs/build-a-bitch/ARCHITECTURE.md` (PRs #55, #59, #62) | Programme design record | LANDED+verified |
| Model-Tweaking Principles (×7) | The 7 standing rules: improve-don't-rework; natural tonal variation sacred; signature proportions MAX rule; proper deformation only; matched-camera face standard; detail sets audited never invented; eyes/hair swappable registered parts | `docs/build-a-bitch/MODEL-TWEAKING-PRINCIPLES.md` (PR #55; §3 wording PR #58) | Owner order 2026-11-08 | LANDED+verified |
| Face-params schema | `face-params/v1` envelope for fitted identity + expression coefficients | `docs/build-a-bitch/FACE-PARAMS-SCHEMA.md` (PR #55) | GNM parameter layout | LANDED+verified |
| Measurements schema | `body-measurements/v1`: every entry `{value_cm, head_units, method, confidence, source}` — unmeasurable = logged, never invented | `docs/build-a-bitch/MEASUREMENTS-SCHEMA.md` (PR #60) | Programme foundation rule | LANDED+verified |
| Permission rule | Owner secures permission from everyone in his projects himself; when he says it's handled, it is handled — never re-asked per person or per ask | `docs/build-a-bitch/PERMISSION-RULE.md` (PR #62) | Owner law 2026-11-08 | LANDED+verified |
| Identity lab | The Build-A-Bitch tool wired into the live PWA: 29 params (20 face + 9 body), unmatched sliders disabled and named, leg/spine bone driving, picker entry "Build-A-Bitch — Identity" | `lab/lab-buildabitch.js` (PR #56) | Architecture | LANDED+verified |
| Measurement prototype | MediaPipe landmark → parameter extraction prototype | `docs/build-a-bitch/prototype/` (PR #55) | MediaPipe (Apache-2.0) | LANDED+verified |

## 2. Vendored stack (all licence-verified from primary texts)

**Hard rule (standing):** FLAME (all versions), SMPL/SMPL-X, BFM, DECA, EMOCA,
MICA, SMIRK, SPECTRE, Pixel3DMM are **banned anywhere in the chain**. GPL is
flagged/isolated, never silently vendored.

| Component | What it is | Where it lives | Licence | Status |
|---|---|---|---|---|
| Google GNM Head v3 | Parametric head model: 253 identity + 383 expression coefficients; the FLAME replacement | weights via `tools/gnm/` fetch (sha-gated); vendored in Western Heart `customization/tools/gnm/` (WH PR #592 tree, blob-identical to google/GNM @ 5cf11d78) | Apache-2.0 (code **and** weights) | LANDED+verified |
| GNM fitter wiring (PP) | The MediaPipe→GNM fitter container + first Angel fit + matched-camera gate | `docs/build-a-bitch/tools/gnm/` + `proving-case/gnm-fit/` (PR #127) | Apache-2.0 | LANDED+verified |
| XR Blocks fitter | Upstream MediaPipe→GNM fitter the container adapts | `docs/build-a-bitch/vendor/xrblocks-gnm/` (PR #71, pinned 9a4ab86e) | Apache-2.0 | LANDED+verified |
| MediaPipe Tasks Vision 0.10.34 | Landmark runtime, self-hosted (incl. `face_landmarker.task`) | `docs/build-a-bitch/vendor/mediapipe-tasks-vision/` (PR #72) | Apache-2.0 | LANDED+verified |
| NAVER Anny | Body model, native topology (SMPL-X topology excluded) | `docs/build-a-bitch/vendor/anny/` (PR #74, pinned 8f35dc2d) | Apache-2.0 + CC0 data | LANDED+verified |
| Meta MHR | Body model source (SMPL-conversion tools excluded) | `docs/build-a-bitch/vendor/mhr/` (PR #75) | Apache-2.0 | LANDED+verified |
| ICT-FaceKit Light | Face kit, light tier; heavy meshes recorded with pinned fetch URLs, not bulk-vendored | `docs/build-a-bitch/vendor/ict-facekit/` (PR #76) | MIT | LANDED+verified |
| MPFB2 licence log | Asset licence audit: CC0 packs catalogued (~1,495 MB); 25 CC-BY packs flagged and excluded | `docs/build-a-bitch/MPFB2-LICENCE-LOG.md` (PR #77) | CC0 1.0 (assets in scope) | LANDED+verified |
| Fitter verification | XR Blocks fitter CLEARED; HRN **NOT CLEARED** (base = BFM-based Deep3DFaceRecon → banned); detail stage = logged gap | `docs/build-a-bitch/FITTER-VERIFICATION-2026-11-08.md` (PR #70), `GNM-VERIFICATION-2026-11-08.md` (PR #61) | — | LANDED+verified |

## 3. Proving case — Angel Fernandez → Megami

| System | What it is | Where it lives | Research source | Status |
|---|---|---|---|---|
| Measurement sheet | Full per-person measurements, method + confidence per number; head unit 205.1 px median / 407 frames; 8 entries honestly unmeasured | `docs/build-a-bitch/proving-case/angel-fernandez-measurements-v1.json` (PR #60) | Owner-supplied video/photo evidence | LANDED+verified |
| GNM fit v1 | Identity from frontal frames; matched-camera gate: front PASS (weak), 3/4 FAIL — recorded as landed | `proving-case/gnm-fit/` (PR #127, `GATE-REPORT.md`) | GNM + MediaPipe | LANDED+verified |
| GNM fit v2 (accuracy pass 2) | Multi-view identity (incl. 482 3/4 frame as second view), textured bake (her own tones win; per-region Δ verified; lips excluded from gain), measured eye placement, Angel-brown iris; re-gate on textured renders: **front PASS 2.06%**, **3/4 FAIL 3.79%** (template 3.72) — verdict recorded as landed, not rounded up | `proving-case/gnm-fit/` (PR #131, `GATE-REPORT-V2.md`) | GNM + MediaPipe | LANDED+verified |
| Identity → shipping body | Applying the v2 identity to the shipping Megami GLB + hair fit + on-body textured re-gate | Western Heart lanes (owner-directed in the WH chat) | GNM fit v2 | RUNNING |

## 4. Character assets

| System | What it is | Where it lives | Research source | Status |
|---|---|---|---|---|
| Megami drivable GLB | Donor skeleton 52 joints + 2 eye bones = 54; all 474 morph targets / 7,584 instances carried; jaw+tongue morph-driven, eyes bone-driven. Named gaps: no blink (source has none); belly capacity thin (one ~1.3 cm bulge morph) | `examples/megami/Megami.glb` + `docs/face-tongue/mappings/megami.json` (PR #104) | Source .blend inventory rule (bundled extras are build resources) | LANDED+verified |
| Roster GLBs | Per-character served models incl. Adri (bone-driven face, 52 ARKit channels, **zero** morph targets in the shipped GLB) | `examples/<character>/` | — | LANDED+verified |

## 5. Biology — research library

| Document | What it is | Where it lives | Status |
|---|---|---|---|
| BIOLOGY-SYSTEM | Full biology system design: sizes/fits from measurement sheets, internal anatomy, fluids/functions, individual variation, reaction profiles | `docs/build-a-bitch/BIOLOGY-SYSTEM.md` (PR #78; §7 vomit event model PR #81) | LANDED+verified |
| BIOLOGY-TOP-10 | The 10 pulled sources: Pulse Physiology Engine, BioGears (Apache-2.0), ANSUR II (public), HuBMAP HRA female organs (CC BY 4.0); BodyParts3D quarantined (licence discrepancy) | `docs/build-a-bitch/BIOLOGY-TOP-10.md` (PR #78) | LANDED+verified |
| GAG-VOMIT-SCIENCE | Biomechanics with VERIFIED/DERIVED/CONVENTION labels; §7 3D-ownership rule + REALISTIC vs STAGED parameter table; §12 could-not-verify list | `docs/build-a-bitch/GAG-VOMIT-SCIENCE.md` (PR #80; §12 amended PR #97) | LANDED+verified |
| FLUIDS-INVENTORY | Complete bodily-fluids inventory: rates, volumes, triggers (INDEX-grade) | `docs/build-a-bitch/FLUIDS-INVENTORY.md` (PR #88) | LANDED+verified |
| ORGAN-REACTIVITY-SCIENCE | Living-organ reactivity: orgasm = one pelvic generator, RAIR, uterine peristalsis, resolution clocks | `docs/build-a-bitch/ORGAN-REACTIVITY-SCIENCE.md` (PR #91) | LANDED+verified |
| EXTREME-PLAY-SCIENCE | Pressures, bruise forensics (only hard rule: yellow ⇒ >18 h), pain thresholds, scene neurochemistry (beta-endorphin claim tested, NOT found) | `docs/build-a-bitch/EXTREME-PLAY-SCIENCE.md` (PR #93) | LANDED+verified |
| PRACTICE-STUDY | Practised vs staged vs measured; training = relaxation training; three-layer sim separation | `docs/build-a-bitch/PRACTICE-STUDY.md` (PR #94) | LANDED+verified |
| DEFORMATION-SCIENCE | Two-phase canal distension, creep τ≈270 s, focal bulge anchors, petechiae gate (suction **plus** forceful contact) | `docs/build-a-bitch/DEFORMATION-SCIENCE.md` (PR #96) | LANDED+verified |
| THROAT-GAP-HUNT | Verdict: **GAP BOUNDED (derived), not filled** — no study measures external neck-surface displacement in pharyngeal distension; i-gel anchor 1.5 mm; visible "bulge" = hyolaryngeal translation | `docs/build-a-bitch/THROAT-GAP-HUNT.md` (PR #97) | LANDED+verified |
| EXPANSION-ENVELOPES | Per-organ measured expansion multiples; ">4×" true only for near-empty cavities; performer-claims audit (all LORE, zero clinical corroboration) | `docs/build-a-bitch/EXPANSION-ENVELOPES.md` (PR #98) | LANDED+verified |
| LIVING-ORGANS | Design doc for the organ-reactivity + tissue layer | `docs/build-a-bitch/LIVING-ORGANS.md` (PR #84) | LANDED+verified |

## 6. Biology — profiles

| System | What it is | Where it lives | Status |
|---|---|---|---|
| Roster profiles | One `biology-profile/v1` JSON per woman: 46 fields + reaction profile + per-field citations. **46 profile files on main** (tree count, this check) | `docs/build-a-bitch/biology-profiles/` (seeds PR #79; rollout PR #87) | LANDED+verified |
| Roster gaps | 20 women have no measurement sheet (size fields `design-seed-unmeasured`); 4 broken measurement runs owed re-measurement (Daldri, Rahkasa, Kasumi, Wolf Womens); Zen body-donor discrepancy awaiting owner canon call | `docs/build-a-bitch/biology-profiles/ROSTER-GAPS.md` (PR #87) | LANDED+verified (gaps open) |
| Design-seed status | Profiles are **design seeds** sampled from population distributions — for real-person-based characters they are fictional game attributes, never claims about the real person (strengthened disclaimer on Onyx/Theory) | profile `seed_status` fields | LANDED+verified |

## 7. Biology — runtime + live wiring

| System | What it is | Where it lives | Checks | Status |
|---|---|---|---|---|
| Body-state engine | `createBodyState(profile)` → `tick(dtMin, inputs)`; threshold events carry `source_field`; gastric hard-limit + emetic routing; gastrocolic window 15–90 min; bladder/rectal/arousal clocks; sebum slow-endocrine only; squirt = bladder-state event (Salama 2015) | `docs/build-a-bitch/biology-runtime/body-state.mjs` (PR #89) | part of 44 runtime checks | LANDED+verified |
| Extreme-tail policy | Typical-range clamps **removed**; validation FLAGS only (beyond-typical / beyond-envelope), never rejects a profile value | `body-state.mjs` (PR #95) | in runtime tests | LANDED+verified |
| Organ + tissue layer | Organ reactivity (one pelvic train, RAIR, no permanent-loosening accumulator — test-asserted), stochastic bruising, two-phase deformation + creep | `biology-runtime/organ-reactivity.mjs`, `tissue-response.mjs`, `deformation.mjs` (PR #84) | 39 checks vs the real Adri profile | LANDED+verified |
| Live-build wiring | Engine imported (not forked) into the live PWA as the Body State lab: pick a roster model → her profile loads → engine ticks live in one docked panel; missing channels named on screen, never faked | `lab/lab-biology.js` + `tests/biology-wiring.test.mjs` (PR #128) | wiring tests in PR | LANDED+verified |
| Clinical-lab instrument | Schematic distension + balloon-expulsion instrument driven by landed Adri/Megami profile values | `docs/build-a-bitch/tools/clinical-lab/` (this wiring, PR-B) | hand-checks in PR-B | LANDED (this wiring) |

## 8. Involuntary-reaction stack

| System | What it is | Where it lives | Licence posture | Status |
|---|---|---|---|---|
| INVOLUNTARY-TOP-10 | The research + stack selection for the involuntary layer (the game's core pillar): procedural per-eye gaze noise, vergence loss, roll-back events (stylistic convention — **no clinical evidence base**, labelled as such), lid flutter, physiology presets | `docs/build-a-bitch/INVOLUNTARY-TOP-10.md` (PR #82) | — | LANDED+verified |
| Vendored components | NeuroKit2 (MIT), Py-Feat code (MIT; **weights documented-not-pulled**, NC research terms), OpenSeeFace (BSD-2, incl. 5 ONNX models), L2CS-Net code (MIT; weights not pulled), pymovements (MIT), HeartPy (MIT), CREPE (MIT; models fetch-at-pin) | `docs/build-a-bitch/vendor/` (PRs #82, #90, #101) | as listed | LANDED+verified |
| Engine pins | MuJoCo (Apache-2.0) pinned binary + `chest_dynamics.mjcf` scene; OpenSim (Apache-2.0) pinned binary + activation-bias adapter; Rhubarb (MIT) binary fetch-at-pin | vendor + `tools/reaction/` (PRs #82, #86) | Apache-2.0 / MIT | LANDED+verified |
| Reaction wiring layer | Physiology preset self-check: 15/15 pass (HR/respiration/pupil/flush order/contraction train/vergence asserted; no endorphin term) | `docs/build-a-bitch/tools/reaction/` (PR #86) | — | LANDED+verified |
| Documented-not-pulled | OpenFace (NC-research), InsightFace models (NC), NVIDIA Audio2Face, JALI, Faceware, Affectiva/iMotions, WebGazer.js (GPL), Pupil (LGPL), openSMILE, Wav2Lip (NC) | INVOLUNTARY-TOP-10.md | blocked by licence — gaps stay gaps | LANDED+verified (as documentation) |

## 9. Visual research annex

| System | What it is | Where it lives | Status |
|---|---|---|---|
| Visual index + figures | 43 figures + index + 8 per-domain SOURCES.md, ~3.2 MB; every figure open-access/CC with source + licence + design read. 4 figures **withheld** (CC BY-NC / NC-ND) — citations logged, files not in repo. Visual gaps logged, never filled (no OA sex-flush photo, no Fernández-Dols orgasm-face photos, etc.) | `docs/build-a-bitch/VISUAL-INDEX.md` + `docs/build-a-bitch/visual/` (PRs #100, #102, #103; 52 intended files blob-identical on main) | LANDED+verified |

## 10. Performance, gait, soft tissue

| System | What it is | Where it lives | Status |
|---|---|---|---|
| Glute-motion study | Frame-tracked study of the owner's quality-bar reel: sway/bounce/roll/L-R differential measured; tissue phase-lag targets spring-derived, labelled | Physics repo PR #12 (glute application: envelope floors, damping floor 0.28, AREA_COUPLINGS; 71 assertions green) + study workdir | LANDED+verified |
| Body-gait module | Full-body tracked solve of the reel onto Adri (v2): arms tracked not posed, feet IK at inferred contacts, Physics jiggle port; delta report with stated tolerances — sway/roll/bounce PASS, tissue phase-lag MISS (433 ms vs 80–133 ms) recorded, not retuned | `docs/build-a-bitch/tools/performance-retarget/body-gait/` (PR #130) | LANDED+verified |
| Waddle v3 | Corrective pass on v2's named misses: measured tissue dynamics (vertical + lateral cheek oscillation, phase-accurate tuning), proportion-corrected solve, breast/fat secondary motion from the same system | lane in flight (this chat) | RUNNING |
| Performance redo (Katyana) | Full measured solve of the face/hand performance: per-frame mouth/jaw measurement table as target spec, 21-landmark hand solve, palm from palm plane; side-by-side proof + per-beat delta table owed | `docs/build-a-bitch/tools/performance-retarget/` (face sibling of body-gait) | RUNNING |
| Performance-layer system | Mocap performance (face/head/hands) layered over any body base (squat/twerk/idle/walk), mix-and-match | spec in ARCHITECTURE §6 | GATED — on owner's evaluation of the corrected performances |

## 11. Films & validation displays

| System | What it is | Where it lives | Status |
|---|---|---|---|
| Biology LIFE CUT | Non-sexual life-sim validation film on Adri (fictional stock model): meal→full, exertion, stomach-bug vomit (realistic set), bladder-limit road trip, Megami-profile swap, clinical lab segment, realistic-vs-performance **data** panels | checkpoint `~/workspace/_adri-biofilm-20261108/`; deliverable `~/workspace/your_files/` | RUNNING (queue chat finisher) |
| Three-bodies proof | Same actions on three bodies, each driven by her own profile — biology individuality proof set | lane in flight (queue chat) | RUNNING |

## 12. Infrastructure lanes

| System | What it is | Where it lives | Status |
|---|---|---|---|
| Render stack | Pinned-Blender bootstrap (pin + hash, binary fetched — repos don't commit ~350 MB binaries), Cycles final / EEVEE draft tiers, chunked resumable rendering, ffmpeg assembly + ffprobe verify, Kaggle GPU route, smoke proof with per-tier timings | `docs/build-a-bitch/tools/render/` (not yet on main at this check) | RUNNING (queue chat pickup) |
| Collision system | Universal contact/phasing fix (tongue/lips/teeth/finger/body) for all models | continuation lane (WH chat), state `~/workspace/_collision-20261109/` | RUNNING |
| AI animation pipeline | Self-hosted hybrid stack: control passes, Wan-Animate / Fun Control / VACE workflows, RIFE/FILM interpolation, upscale, Kaggle runners — no hosted dependency | `docs/build-a-bitch/tools/ai-animation/` (not yet on main at this check) | QUEUED — relaunch owed (two runs died on infrastructure failures) |
| Biology materials expansion | Materials research + wiring: colour/consistency of every bodily material — every colour traced to a real mechanism (diet pigments/dyes, bile, meds, pathology). Two layers on one engine: `fluid-appearance.mjs` wired into `body-state.mjs` events (PR #133, contract FLUID-VARIANCE-SPEC.md §7) + `materials.mjs` descriptor layer over `materials-data.mjs` palettes (PR #136, expanded PR #141; spec BIOLOGICAL-MATERIALS.md; consumers = sweep + tests, not the engine) | `docs/build-a-bitch/biology-runtime/` + FLUID-VARIANCE-SPEC.md + BIOLOGICAL-MATERIALS.md | LANDED (PRs #133/#136/#141; docs reconciled 2026-11-09) |
| Glam layer | Makeup/lash/lip-plump appearance layer for the GNM face work (owner order 2026-11-09: makeup enlarges the eyes' read; faux lashes; fuller lips) | lane in flight (this chat) | RUNNING |
| Systems & displays standard | The production standard: systems vs displays, terminology, provenance labels, scenario-translation rule | `docs/build-a-bitch/SYSTEMS-AND-DISPLAYS.md` (this wiring, PR-A) | LANDED (this wiring) |
| AI + external production doc | Hybrid-pipeline findings + owner-run commission-platform options with policy citations | `docs/build-a-bitch/production/AI-AND-EXTERNAL-PRODUCTION.md` (this wiring, PR-B) | LANDED (this wiring) |
| Interaction matrix | State-spectrum × interaction → involuntary threshold event spec, rows verified against engine source | `docs/build-a-bitch/INTERACTION-MATRIX.md` (this wiring, PR-B) | LANDED (this wiring) |

## 13. Physics programme (cross-repo)

| System | What it is | Where it lives | Status |
|---|---|---|---|
| Real-physics programme | Per-character mass model (de Leva segment masses from measurement sheets) re-deriving physics constants; measured where possible, derived-and-labelled otherwise. Glute application landed (Physics repo PR #12) | `mhvnsnt/Physics-sandbox-playground-` + PP consumption | QUEUED (mass-model re-derivation pass not started) |

## 14. Settled / closed (recorded so no lane re-opens them blind)

| Item | State |
|---|---|
| Explicit scene renders (gag/vomit two cuts as scenes; full-capacity scene; sexual Biology-in-Action film) | Declined by two successive worker lanes each, second round with corrected facts + parent ruling in the brief. **No further clones.** The mechanics continue to be proven as systems, life-layer displays, and clinical instruments (see SYSTEMS-AND-DISPLAYS.md §6, scenario-translation rule) |
| Detail stage for the face fitter (HRN route) | Rejected — BFM-based, banned family. A GNM-based detail stage would be a new build; logged gap |
| Kimiko as a display subject | No biology profile or rig mapping on record in this system (checked 2026-11-09). Setup is its own job if her model is located |

---

*Maintained by the wiring lane. Update rule: a row's status changes only with a
PR number or a named lane behind it — never on a verbal claim.*
