# Build-A-Bitch — face + body creation system (Physique Lab)

Owner order 2026-11-08: the top-level, industry-standard system for making
any woman's face and body as accurate and customizable as possible — built
and proven here in Physique Lab, feeding Western Heart's character
creation (same system, second home, clean in-universe naming there; this
name is Physique-Lab-only).

## Phase 1 — survey (LANDED 2026-11-08)

- `SURVEY-2026-11-08.md` — the full survey: parametric face, face-from-photo,
  parametric body, runtime architecture, licence verdicts, honest gaps,
  and this repo's measured pilot evidence (Pilot 1 pass 2.103%, 2509 fail
  4.466%, Pilot 2 v1 neutral gate 9.57/9.77%, Angel-457 expression census).
- `TOP-20.md` — the explicit top-20 list: 12 pull-and-wire (GNM Head,
  MediaPipe, XR Blocks fitter, ICT-FaceKit, MPFB2, Anny, MHR,
  OpenRigLogic, CharacterStudio, three-vrm, Blender, glTF delivery) and
  8 documented-not-pulled with licence evidence (FLAME, BFM, SMPL family,
  MPI regressors, Pixel3DMM, MetaHuman, DAZ Genesis, Reallusion).
- `ARCHITECTURE.md` — the contract the wiring phases build against:
  offline bake → GLB morph targets + face-params/v1 sidecar; UMA-pattern
  recipe (DNA/Slot/Overlay/Recipe) in TypeScript; expression-separated
  matched-camera fitting; the ≤3% / ≤6% gate; Phase-2 checklist.
- `research/` — the two primary-source research annexes (face
  reconstruction; parametric systems), with UNVERIFIED flags preserved.
- `prototype/` — the survey's measurement scripts (MediaPipe tracking +
  face-params extraction) and the Angel baseline they produced. Evidence
  tooling for the survey's numbers — **not** the system, and not a
  substitute for any pulled component.

**Headline:** the licence-clean top tier now exists — Google GNM Head
(Apache-2.0) replaces FLAME; NAVER Anny + Meta MHR (Apache-2.0) +
MPFB2 (CC0) cover the body; ICT-FaceKit (MIT) covers expressions.
The old FLAME/SMPL/BFM ban stands, verified against primary licence
texts. Genuine gaps (photo→GNM regressor, detail stage, albedo solver,
identity embedding) are logged in the survey §6 — open, not fabricated shut.

## Phase 3 UI — WIRED (2026-11-08)

- `lab/lab-buildabitch.js` — the identity panel, registered in the Lab
  picker as **"Build-A-Bitch — Identity"** (after Face Parameters) and
  lazy-loaded with the PerfLoad `face` group. WHAT IT'S FOR: reshape
  WHO a character is (face + body proportions, named sliders, grouped
  and labelled) or load a measured face-params/v1 file. Sliders drive
  matching morph targets; leg/torso length drives bones (height rides
  the legs — principle #4). Unmatched sliders are disabled and named in
  the panel note — no dead controls.
- `WAVE2-STACKS.md` — the owner-named wave-2 stacks/games/software,
  each labelled with what it adds and its status.

## Later phases (owned by the "Build A Bitch" side conversation)

Phase 2 pull-in + wiring per `ARCHITECTURE.md` §5 · Phase 3 the mechanic
(photo→face, full sliders, GLB + recipe export, Physique Lab UI) ·
Phase 4 proof on Angel→Megami against the §1 baselines, then the
Western Heart twin under clean naming.

## Document index (all of `docs/build-a-bitch/`)

### System design
- `ARCHITECTURE.md` — the build contract: offline bake → GLB morph targets + face-params/v1 sidecar, recipe evaluator, fitting gates, Phase-2 checklist.
- `SURVEY-2026-11-08.md` — Phase-1 survey: landscape, licence verdicts, pilot evidence, honest gaps.
- `TOP-20.md` — the top-20 component list: 12 pull-and-wire, 8 documented-not-pulled with licence evidence.
- `WAVE2-STACKS.md` — wave-2 stacks/games/software, each labelled with what it adds and its status.
- `FACE-PARAMS-SCHEMA.md` — face-params/v1: the parametric face format both repos share.
- `MEASUREMENTS-SCHEMA.md` — body-measurements/v1: every body value stored with method + confidence; unmeasured stays logged, never invented.
- `MODEL-TWEAKING-PRINCIPLES.md` — the owner's 7 principles: improve-don't-rework, natural variation sacred, per-area MAX rule, proper deformation, face standard, audited detail sets, swappable parts.
- `PERMISSION-RULE.md` — the owner's-word-on-permission rule for likeness and reference use.

### Verification & licences
- `GNM-VERIFICATION-2026-11-08.md` — Google GNM Head v3 verified: Apache-2.0 code + weights, byte-identical pull proof.
- `FITTER-VERIFICATION-2026-11-08.md` — XR Blocks MediaPipe→GNM fitter cleared (Apache-2.0); HRN rejected (BFM-based) — detail stage stays a logged gap.
- `MPFB2-LICENCE-LOG.md` — MPFB2 asset licence log: CC0 packs catalogued, CC-BY packs excluded, per-asset logging procedure.
- `INVOLUNTARY-TOP-10.md` — top-10 industry-standard components for the involuntary-reaction system, licence-verified.

### Biology & physiology science
- `BIOLOGY-SYSTEM.md` — the full biology system: sizes layer (industry sizing standards), biology-profile/v1 schema (46 fields), body-state simulation design, §7 vomit-pathway event model.
- `BIOLOGY-TOP-10.md` — biology component top-10: Pulse Physiology Engine, BioGears, ANSUR II and HuBMAP HRA pulled-and-wired; the rest licence-verdicted.
- `FLUIDS-INVENTORY.md` — every bodily fluid and secretion: production rates, involuntary activation routes, and the completeness audit (what has no published rate stays flagged).
- `GAG-VOMIT-SCIENCE.md` — gagging/vomiting biomechanics: Iqbal pressure dataset, the retch-expels-nothing phase rule, FACS sequence, REALISTIC vs STAGED parameter sets, §12 open gaps.
- `ORGAN-REACTIVITY-SCIENCE.md` — living-organ reactivity research: the one-generator orgasm contraction train, uterine peristalsis by cycle phase, RAIR/accommodation/fatigue — source report for the wired modules in `LIVING-ORGANS.md`.
- `LIVING-ORGANS.md` — the landed organ/tissue/deformation modules: interfaces, values, rationale (39 tests, PR #84).
- `EXTREME-PLAY-SCIENCE.md` — extreme-play physiology: distension bands, impact/bruise chemistry with the forensic ageing verdict, scene neurochemistry with folklore corrections, cosmetics failure science.
- `PRACTICE-STUDY.md` — practice & staging study: relaxation-training progression, passive vs active gape, performer body diversity, outcomes data, RACK frame — PRACTICED / STAGED / MEASURED kept separate.
- `DEFORMATION-SCIENCE.md` — soft-tissue deformation: viscoelastic creep (τ≈270 s), two-phase canal distension, focal bulge physics, palatal petechiae, suction thresholds.
- `THROAT-GAP-HUNT.md` — the external neck-displacement gap hunt: verdict GAP BOUNDED (derived) — i-gel anchor 1.5 mm, whole-neck radial ≈1.5–2.6 mm, no cm-scale route; visible prominence is hyolaryngeal translation.
- `EXPANSION-ENVELOPES.md` — per-organ measured expansion multiples, the claims audit (measured vs claimed vs folklore), simulation-ready envelopes.

### Data, code & annexes
- `biology-profiles/` — per-character biology-profile/v1 JSON seeds (46 fields each; every value confidence-labelled — design seeds, not facts about any real person).
- `biology-runtime/` — the organ-reactivity, tissue-response and deformation modules the body-state engine consumes.
- `proving-case/` — proving-case measurement data (Angel Fernandez seed sheet, claim-based values flagged).
- `prototype/` — the survey's MediaPipe measurement scripts and the Angel baseline they produced (evidence tooling, not the system).
- `research/` — primary-source research annexes behind the survey, UNVERIFIED flags preserved.
- `vendor/` — vendored licence-clean components, each with VENDOR.md + pinned commit: XR Blocks GNM fitter, MediaPipe Tasks Vision, NAVER Anny, Meta MHR, ICT-FaceKit.
- `tools/` — build tooling for the system. **Start at `tools/TOOLCHAIN.md`** — the toolchain manifest (Blender 5.2.4/4.2.3/4.0.2, gltf-transform, conversion + render stacks): versions, where each tool lives, what each opens/exports, and the known walls (5.x `.blend` files need 5.x Blender; `export_apply=False`; lossless-texture + pair-render gates). `tools/bootstrap-toolchain.sh` stands the Blenders up from this repo alone.
- `visual/` + `VISUAL-INDEX.md` — the visual annex (owner's visual-research law): clinical/anatomical figures, FACS plates, imaging frames and render-vs-reference comparisons, each logged with source + licence + design read.
- `../../lab/lab-buildabitch.js` — the wired identity lab ("Build-A-Bitch — Identity" in the Lab picker).
