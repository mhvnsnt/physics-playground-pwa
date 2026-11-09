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
