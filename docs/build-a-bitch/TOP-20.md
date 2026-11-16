# Build-A-Bitch — TOP 20 pull-in list (owner directive 2026-11-08)

The 20 highest-level industry components for face/body creation, ranked by
role in the system. Every row is one of:

- **PULL-AND-WIRE** — licence verified clean on a primary source; the
  wiring phases pull it in full and wire it into the repos.
- **WIRED (fetch-at-pin)** — licence evidence recorded honestly; the item
  is pulled and wired under the 2026-11-09 LICENCE-NOT-A-GATE law via
  `tools/reaction/sweep/fetch_manifest.json`. Several remain the *quality
  bar* the production stack is measured against. (This section replaced
  the abolished "documented-not-pulled" category on 2026-11-09 — see
  SWEEP-2026-11-09.md.)

No hand-tooled or homebrew substitutes appear anywhere in this list. Where
the clean stack has a genuine hole, the hole is logged in the survey §6 —
it is not papered over with a substitute wearing a pulled component's name.

## PULL-AND-WIRE (1–12)

| # | Component | Role | Licence (verified) |
|---|---|---|---|
| 1 | **Google GNM Head v3** (`google/GNM`, `google/gnm-v3`) | Parametric head core: 253 identity + 383 expression, eyes/teeth/tongue, UDIM | **Apache-2.0** code + weights |
| 2 | **MediaPipe Face Landmarker + Tasks Vision JS** (Google) | Photo/video front end: 478 landmarks, 52 blendshapes, pose matrix; on-device in the PWA; Pose/Hand landmarker for body proportions | **Apache-2.0** |
| 3 | **Google XR Blocks Avatar Lab GNM fitter** | MediaPipe→GNM fitting: differential registration cancelling the ~11 mm landmarker depth bias, ridge identity solve over 166 rigid landmarks | Algorithm pull — **verify `google/xrblocks` sample licence before vendoring code** |
| 4 | **ICT-FaceKit Light** (USC ICT) | 100 identity modes + 53 ARKit expression meshes; deformation-transfer source; already gate-proven in this repo (Pilot 1, 2.103%) | **MIT** (light tier only) |
| 5 | **MPFB2** (MakeHuman community) | Primary body system + face slider vocabulary: macro phenotypes, ~1,258 detail targets, faceunits01 52 ARKit units | Assets **CC0 1.0**; add-on code GPL-3.0+ stays an offline tool; output unclaimed |
| 6 | **NAVER Anny** | Body engine: interpretable [0,1] phenotype params on MPFB2 data, differentiable, infants→elders | **Apache-2.0** + CC0 data — **native topology only; SMPL-X mode excluded (NC)** |
| 7 | **Meta MHR** (Momentum Human Rig) | Fidelity body+face: 45 identity + 204 pose + 72 FACS expressions, 7 LODs | **Apache-2.0** (re-confirm release assets at pull) |
| 8 | **OpenRigLogic + DNA libraries** (Epic, UE 5.8) | Rig-evaluation code/format reference for the face rig solver | **MIT** (code only — no MetaHuman assets) |
| 9 | **M3-org CharacterStudio** | PWA creator shell: three.js trait assembly, CharacterManager, GLB/VRM export | **MIT** code; bundled assets audited separately, none ship unaudited |
| 10 | **three-vrm / UniVRM** (VRM Consortium / pixiv) | VRM interop runtime if VRM export is wanted | **MIT** code; per-file VRM licence meta governs assets |
| 11 | **Blender** (house pipeline tool) | Offline bake: GNM Python API + MPFB2 → shape keys → GLB morph targets | GPL tool, offline use; outputs unencumbered |
| 12 | **glTF 2.0 morph-target delivery** (Khronos) | The wire format both repos already speak: baked deltas as GLB morph targets + a JSON params sidecar (see ARCHITECTURE.md) | Open standard |

## WIRED VIA FETCH-AT-PIN / EQUIVALENT (13–20) — formerly held, swept 2026-11-09

| # | Component | Why it's top-20 | Licence evidence |
|---|---|---|---|
| 13 | **FLAME family** (MPI) incl. 2023 Open exception | The incumbent standard the whole field targets | 2017–2023: MPI non-commercial research licence, commercial/pornographic use prohibited. **2023 Open only: CC-BY-4.0** + registration + use bans; texture model CC-BY-NC-SA. GNM is the production core; FLAME code ecosystem wired fetch-at-pin, model blob is a registration wall (SWEEP §Part 1) |
| 14 | **Basel Face Model** (U. Basel) | Basis under half the published fitters | Non-commercial agreement (logged, not a gate). Model blob registration-gated at Basel — wall + equivalent in SWEEP/EQUIVALENTS |
| 15 | **SMPL / SMPL-X / STAR** (MPI) | The incumbent body standard | MPI non-commercial research licence (logged, not a gate). Code wired fetch-at-pin; model blobs registration wall; production equivalent Anny/MHR |
| 16 | **MPI regressor family**: DECA · EMOCA · MICA · SPECTRE · INFERNO/EMICA · SMIRK | The quality bar for photo→face | Non-commercial (MPI/FLAME/InsightFace-tainted). SMIRK code is MIT but outputs FLAME; a 2023-Open pairing is UNVERIFIED → HOLD. Code wired fetch-at-pin (SWEEP manifest `flame-code-ecosystem`) |
| 17 | **Pixel3DMM** (ICLR 2026) | Current SOTA accuracy; its normals/UV-head→fit architecture is the blueprint for a future clean GNM regressor | Repo licence NOASSERTION (logged); wired fetch-at-pin, depends on FLAME + MICA chain |
| 18 | **Epic MetaHuman** (Creator / Mesh-to-MetaHuman / Animator) | The reference workflow: fit → parametric edit → performance solve | Unreal Engine EULA (free <$1M; Non-Engine Products; AI-training ban on characters). Workflow reference + export target; capability equivalent wired (GNM+MPFB2+Anny/MHR, EQUIVALENTS.md) |
| 19 | **DAZ Genesis 9** | The classic dial-a-character UX; 270+ dial packs | DAZ EULA: 3D/morph data needs per-product Interactive Licence; runtime creator redistribution is the prohibited case. UX reference; equivalent wired (MPFB2+Anny/MHR+VRoid, EQUIVALENTS.md) |
| 20 | **Reallusion CC5 + Headshot 3 + SkinGen** | Photo→head workflow + 1,400-morph taxonomy + layered skin stack | Reallusion Content EULA **expressly prohibits** online/in-software character generation without an Enterprise licence. Workflow reference; equivalent wired (GNM fitter + ICT-FaceKit, EQUIVALENTS.md) |

## Watchlist (not top-20; re-check on each phase)

- **HRN** (Alibaba DAMO) — reported Apache-2.0; **priority licence
  verification**: if clean incl. weights, it fills the detail-regression
  gap (survey §6).
- **KeenTools FaceBuilder / KeenFace** — proprietary paid ($191.88/yr /
  $15 per head); output owned by user; no purchase without owner approval.
- **GHUM / GHUML** (Google) — no public licence → NO; superseded watch:
  a future **GNM Body** release on Apache terms would re-rank the body
  rows.
- **UMA** (MIT, Unity) — architecture reference: DNA/Slot/Overlay/Recipe
  data model, reimplemented in TypeScript (see ARCHITECTURE.md).
- **Face Anything** (2026) — feed-forward 4D; reported NC checkpoint,
  UNVERIFIED. **NextFace** — GPL-3.0 + BFM (texture quality bar).
  **3DDFA_V2 / eos** — fitting-math references (bases NC).
  **InsightFace weights / Sapiens** — NC; never auto-download.
  **FaceWarehouse** — licence UNVERIFIED; do not pull.
