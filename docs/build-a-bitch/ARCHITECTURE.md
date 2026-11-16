# Build-A-Bitch — Architecture for the wiring phases

**Status:** Phase-1 design, handed to the "Build A Bitch" side conversation
(2026-11-08). Components and licence verdicts: `SURVEY-2026-11-08.md`,
`TOP-20.md`. Nothing here is wired yet — this document is the contract the
wiring phases build against.

## 1. Shape of the system

Two stages, one data contract — mirroring the MetaHuman reference shape
(fit → parametric edit → solve) with the clean stack substituted in:

```
OFFLINE BAKE (Blender / Python — never shipped)
  GNM (Apache) ──┐
  MPFB2 (CC0 data) ──┼─► baked head/body deltas ─► GLB morph targets
  Anny / MHR (Apache) ┘        + params sidecar JSON
                                        │
RUNTIME (Physique Lab PWA + Western Heart creation suite — shared formats)
  three.js linear morph evaluator (UMA DNA/Slot/Overlay/Recipe in TS)
  MediaPipe Tasks Vision (on-device): photo/video → landmarks/blendshapes
  XR-Blocks-recipe fitter: landmarks → GNM identity solve (expression-separated)
  Sliders: every face region + body phenotype, named, JSON in/out
```

Rules that follow from the licence audit:
- GPL/AGPL tools (Blender, MPFB2 add-on) live **offline only**. What ships
  is CC0/Apache/MIT data and our own code.
- The PWA never runs the Python models live: GNM/Anny/MHR are **baked**
  to GLB morph targets + a params sidecar; the browser evaluates linear
  blends (the same math the community GNM browser demo proves exact for
  the linear part).
- Photos never leave the device (MediaPipe WASM on-device).

## 2. Data contract (shared by both repos)

One system, two homes: Physique Lab builds/proves it; Western Heart's
creation suite consumes the **same** formats under its own in-universe
naming. The string "Build-A-Bitch" exists only in this repo.

**face-params/v1** (measurement sidecar; IOD-normalized):
```json
{ "format": "face-params/v1", "units": "inter-ocular distance",
  "source": {"kind": "video|photo", "frames_used": 0, "gate": {}},
  "params": { "global.*": 0.0, "brows.*": 0.0, "eyes.*": 0.0,
              "nose.*": 0.0, "lips.*": 0.0, "jaw.*": 0.0, "cheeks.*": 0.0 },
  "mean_shape": "landmark array ref" }
```
Region groups: global / brows / eyes / nose / lips / jaw / cheeks —
every group is a named slider family in the UI and a named shape-key
family on the model. Vertical measurements are pitch-corrected from the
landmarker transformation matrix (the v1 pilot threw verticals away;
the system does not).

**Character recipe** (UMA-pattern): `{ dna: {param: value…},
slots: {part: assetId…}, overlays: {layer: …}, faceParams: <face-params/v1
or GNM coefficient block> }` — a recipe fully reconstructs a character
from shipped base data; recipes are what Western Heart saves/loads.

**GNM coefficient block**: identity 253 + expression 383 raw coefficients
(−3…+3) are the canonical fit output; semantic sliders are a *view* over
them via region masks / MPFB2-target mapping (Phase-2 mapping task).

## Foundation rule — real measurements, every inch (owner 2026-11-08 ~20:51 CST)

Owner's words: "real measurements and data of everything, every inch
of their bodies."

This system is MEASUREMENT-DRIVEN, never eyeball-driven:

1. **A measurement sheet per person**, stored in the repo as data
   (`body-measurements/v1`, the body sibling of the face-params/v1
   sidecar — see MEASUREMENTS-SCHEMA.md): stature, leg segments
   (thigh / shin / inseam), torso, bust / waist / hip widths AND
   circumferences, shoulder width, arm segments, neck, head and face
   dimensions. Every number carries its **method** and **confidence**
   (measured / derived / claim-based).
2. **Builds are driven FROM the sheet.** The parametric build reads
   the data table; it does not start from a slider guess.
3. **Comparison rules compute from sheets.** The MAX rule
   (principles #3) and every other cross-character rule compare the
   two measurement sheets — never an eyeballed estimate.
4. **Unmeasured stays unmeasured.** A dimension the evidence cannot
   support is logged in the sheet's `unmeasured` list with the reason
   — never invented, never silently filled.

First sheet: `proving-case/angel-fernandez-measurements-v1.json`,
seeded from the held study's measured ratios (docs/work-archive/
angel-fernandez-work/STUDY.md §4) with its limits carried over.

## 3. Fitting pipeline (photo/video → face)

1. MediaPipe Face Landmarker per frame (478 pts + 52 blendshapes + matrix).
2. Frame selection by expression/pose gates — **but** identity is solved
   expression-separated (GNM identity inversion with expression solved
   jointly per XR Blocks recipe), so expressive talking takes are usable;
   the neutral-frame census from the survey (1/24 on the Angel 457 take)
   is why single-frame proportion transfer is NOT the mechanism.
3. Differential registration against landmarker-on-GNM-reference to cancel
   the ~11 mm z-bias; ridge-regularized identity solve over rigid
   landmarks; then per-region refinement.
4. Output: GNM coefficients + face-params/v1 + fitted deltas baked to the
   target character's topology via deformation transfer (ICT ARKit set
   supplies the expression layer on non-GNM targets).
5. **Gate (unchanged standard):** matched-camera render vs source,
   mean landmark error ≤3%, no landmark >6%, plus the owner's
   at-a-glance likeness verdict. Baselines to beat: Pilot 1 ICT pass
   2.103% (frontal-neutral source); Pilot 2 v1 neutral 9.57/9.77%
   (unmatched camera — the number a matched-camera system fit must
   crush); 2509 ICT fail 4.466% (expressive source — the case the
   expression-separated solve exists for).

## 4. Proving case (first wiring target)

Angel Fernandez → Megami, exactly as Phase 4 of the original brief:
evidence = video-457/482 frames + owner's public-post screenshots;
target = Megami (WH PR #1678 line). Judged on matched-camera
side-by-sides + at-a-glance likeness vs the v1 baseline. Body side of the
same case (height/legs/build shaping) is specified by the owner's
2026-11-08 body amendment and executed in the v2 lane — the system's
body-parameter schema (Anny phenotypes + MPFB2 targets) must be able to
express it as a recipe.

**Target (owner-confirmed 2026-11-08 ~20:51 CST):** "she should look
and remind us of angel exactly but with only the exceptions made."
Exact Angel likeness + manner is the goal across face, body and the
expression set (§6). The ONLY exceptions: (1) skin — Megami's own base
tones win, the reference-ward shift is a light touch, natural
variation preserved (principles #1–2); (2) bust/hips/ass — the MAX
rule (principle #3). Every candidate this system produces for the
proving case is judged and reported against exactly that standard.

## 5. Phase-2 checklist for the wiring lane

1. ~~Verify WH's existing GNM pull against upstream~~ **DONE
   2026-11-08** — see GNM-VERIFICATION-2026-11-08.md. Correction: the
   pull was PR **#592**, not #125. Code byte-identical to upstream at
   the pinned commit; licence Apache-2.0 for code AND weights
   (weights live at HF `google/gnm-v3`, public). The weights had never
   been fetched and the fetch URL pointed at a nonexistent repo —
   fixed in WH (wire-up now hard-verifies size + SHA-256), weights
   downloaded and hash-verified, first real-weights run done
   (17,821 verts / 253 identity / 383 expression; 383-morph proof
   GLB exported). Optional: refresh the code snapshot (27 upstream
   commits behind, still v3.0).
2. ✅ DONE 2026-11-08 — `google/xrblocks` verified: root LICENSE is
   Apache-2.0 and the GNM sample (`samples/avatar_lab/gnm/`) carries
   no separate licence. The sample IS the fitter: `FaceFit.js`
   (similarity fit via Horn's method, identity via alternating ridge
   solve, pre-factored retargeter) driven by MediaPipe FaceLandmarker
   (478 landmarks) into GNM — our exact chain. Its binary assets are
   generated from the Apache-2.0 GNM weights verified in item 1.
   Verdict: CLEARED — vendoring the fitter is the next build step.
   Detail: FITTER-VERIFICATION-2026-11-08.md.
3. ✅ VERIFIED 2026-11-08 — HRN verdict: NOT CLEARED. Its code is
   Apache-2.0 (younglbw/HRN), but HRN as published sits on a base
   model from Deep3DFaceRecon_pytorch, which is BFM-based — and BFM
   is banned anywhere in this chain. The detail-stage payoff stays a
   logged gap: a GNM-based detail stage would be a new build, not a
   pull. Detail: FITTER-VERIFICATION-2026-11-08.md.
4. Pull: GNM, ICT-FaceKit Light (MIT tier only), MPFB2 (CC0 packs only,
   per-asset licence log), Anny (native topology only), MHR, MediaPipe
   Tasks Vision (self-hosted .task/WASM), CharacterStudio (code only).
5. Build the MPFB2-target ↔ GNM-region-mask slider mapping.
6. Stand up the bake → GLB + sidecar exporter; the TS recipe evaluator;
   the Physique Lab UI page; then the WH twin under clean naming
   (grep-verify the Physique-Lab-only name never crosses).
7. Proof on the proving case (§4) with matched-camera gate numbers and a
   UI customization video, per pipeline law.

## 6. Expression & motion signature (owner addition 2026-11-08 ~20:49 CST)

Owner's words: "Learning her expressions and faces and way she talks
and moves her mouth and face and eyes and etc is good too."

Likeness is not only the neutral face. The system learns the person's
**expression and motion signature** from video and binds it to the
character as a reusable capability:

- **What is learned:** mouth shapes through speech (talk cycle), brow
  and eye movement patterns, characteristic expressions (smiles,
  laughs, looks), head motion while talking.
- **Chain (licence-clean, same as identity):** tracked video
  (MediaPipe Face Landmarker blendshapes + head matrix per frame) →
  the parametric expression space (GNM's 383 expression parameters) →
  a per-character **expression/talk animation set** stored as part of
  the character's recipe.
- **Separation rule:** identity fitting stays expression-separated
  (§3) — the signature is captured as expression data, never baked
  into the neutral identity, and expression channels are preserved
  unflattened end to end.
- **Held starting material (proving case):** video 457 (13.6 s seated
  talk/laugh, face-tracked 407/408 frames) plus videos 482, 476, 898
  from the tattoo-catalogue work — all already in this repo's evidence.
- **Proof:** the proving-case deliverable includes a talking /
  expressing clip judged alongside the stills — the owner watches
  videos, so motion likeness is part of the verdict, not an extra.
