# Build-A-Bitch — Parametric Face / Body / Creator Research
**For:** `mhvnsnt/physics-playground-pwa` (Physique Lab) → Western Heart character creation  
**Date of research:** 2026-11-08 (America/Chicago) — live web research, primary sources prioritised  
**Method:** `browser.search` + `browser.open` on GitHub repos, official licence pages (MPI, Basel, Epic, Reallusion, DAZ), official docs (Google AI Edge / MediaPipe, Meta, NAVER). Anything not read on a primary page is marked **UNVERIFIED**.

> **Headline finding — the 2025-2026 landscape changed:** The old choice “SMPL or nothing” is dead. Three *permissively-licensed* parametric systems now exist that did not exist / were not open 18 months ago:
> 1. **Google GNM Head (July 2026) — Apache-2.0, head**
> 2. **NAVER Anny (Nov 2025) — Apache-2.0 + CC0 assets, full body, built on MakeHuman/MPFB2**
> 3. **Meta MHR — Momentum Human Rig (Nov 2025) — Apache-2.0, full body + face**
>
> Together with **MPFB2 (assets CC0)** they form a fully commercial, pull-in-able stack. SMPL / SMPL-X / STAR / FLAME (classic) / BFM remain non-commercial traps.

---

## (a) PARAMETRIC FACE

### A1. Google GNM — CORRECTED NAME

**Exact name — NOT “Generic Head Model”, NOT “Generic Neural Model”:**
**GNM = Generative aNthropometric Model**, pronounced *“genome”* `/ˈdʒiː.noʊm/`.
Source: `google/GNM` repo, `gnm/shape/README.md` — “GNM is a state-of-the-art parametric 3D statistical model of the human head, learned from a large dataset of 3D scans.”
Secondary press (CGChannel, 80 Level) sometimes expands it as “Generative aNthropomorphic Model” — **primary source spelling is aNthropometric**. First released module is **GNM Head**; Google describes GNM as a *family / ecosystem* — a GNM Body has **not** been released as of this research. Mark any “GNM Body exists” claim **UNVERIFIED / false as of 2026-11-08**.

**What it does:**
Holistic head — not a hollow shell like FLAME/BFM. Unified statistical space for: cranial/facial skin, eyeballs (sclera/cornea/pupil dilation), teeth + gums, tongue. Trained on high-resolution 3D scans + artist-made anatomy assets. Semantic Sampler (dual-CVAE): `IdentitySampler` (gender + ethnicity labels in the model’s own terminology) and `ExpressionSampler` (“happy”, “surprise”, blends) map semantic labels → raw PCA coefficients.

**Exact parameters (verified from primary README, opened 2026-11-09):**

| Space | Dim | Breakdown | Range |
|---|---|---|---|
| **Identity** | **253** | 170 head + 80 teeth + 3 eyeballs | -3 to +3 |
| **Expression** | **383** | 100 left eye + 100 right eye + 150 lower face + 32 tongue + 1 iris | -3 to +3 |
| **Pose** | 4 joints | neck, head, left eye, right eye — axis-angle rotations + global translation | — |
| Topology | 17,821 verts in browser demo build | UDIM tiles 1001–1007: skin / L-eye interior / L-eye exterior / R-eye interior / R-eye exterior / teeth+gums / tongue | — |

Identity/expression components are **PCA directions (`head_000…`), NOT semantic sliders** (“nose width”, “jaw”). Semantic control only comes via the Sampler or via a wrapper that groups/regions them (GNM provides normalized region masks).

**Licence — VERIFIED:**
- Code + model weights (`google/gnm-v3`, `gnm_head.npz`): **Apache License 2.0**
- README: “Permissive License: Apache 2.0.” Hugging Face model card: “released under the Apache 2.0 permissive license, suitable for both academic research and commercial applications.” Paper: “licensed for both academic research and commercial applications.”
- **Commercial OK? YES.** No NC, no copyleft, no field-of-use ban in the Apache text as published. Preserve LICENSE + NOTICE on redistribution.
- **Asset trap:** None found in primary text — weights, textures in repo, and semantic sampler `.h5` models are under the same release. Re-check the HF repo’s `LICENSE` file at pull time (hash-pin it).

**Platform / how it’s used in Blender:**
- Native backends: NumPy (primary), JAX, PyTorch, TensorFlow. Python 3.13 tested. Weights auto-download from Hugging Face Hub / Kaggle Models to `~/.cache/gnm/models/` on `GNM.from_remote(version=V3, variant=HEAD)`.
- **Blender — community, not Google-official:**
  - *Nathan Dickson GNM Head Importer for Blender* — free, Blender **5.1+**, live sliders in viewport (CGChannel, 2026-07-15, updated for 3ds Max integration).
  - *ThreeDee Head Generator for Blender* — Blender **4.5 LTS+**, commercial wrapper over the open GNM model (independent, not endorsed by Google): 16 artist-friendly named controls on top of the 253/383 raw axes, 20 ready expressions / 14 motion presets, bake modes “Rig Only / Rig + 20 Expressions / Technical 383 Axes”, GLB/FBX export prep.
- **In-browser proof it fits a PWA:** Because identity/expression are *linear* (`mesh = neutral + Σ delta`), a community browser demo precomputes vertex deltas and evaluates pose/gaze live via GNM’s 4-joint LBS skinning — verified 0.00% error for the linear part; only pose-correctives are omitted. That is exactly the architecture a PWA needs: **bake in Python/Blender offline, ship deltas as shape keys / morph targets in GLB, evaluate in three.js.**

**Pull-in verdict: PULL — head core.** Pull `google/GNM` code (Apache-2.0) as an *offline* Python tool, pin `gnm-v3` weights by SHA-256 from the HF card, generate/bake heads, export GLB morph targets. Do NOT attempt to run the full Python GNM live in the browser.

Sources: https://github.com/google/GNM/blob/main/gnm/shape/README.md · https://www.cgchannel.com/2026/07/google-open-sources-gnm-head-its-parametric-human-head-model/

---

### A2. MPFB2 face controls

**What it does:** MakeHuman’s target system inside Blender. Face is shaped by the same system as body:
- **Macro targets:** gender, age, ethnicity/“race” in MakeHuman terminology, muscle, weight, height, proportions.
- **Detail targets:** ~1,258 `.target.gz` files in the bundled data (count from a primary-adjacent MPFB2 install audit) — per-feature vertex displacements (eye shape, nose width/bridge, chin, cheek volume/sag, mouth, ears, etc.), each a Blender shape key, slider 0.0–1.0, opposed/sided pairs.
- **Expressions — changed in 2.0.16 (2026-06-13):** MPFB previously had no MakeHuman-style expression mixer. 2.0.16 adds it, driven by the **`faceunits01` asset pack: 52 ARKit-compatible face units** (brow / eye / cheek / jaw / mouth / nose / tongue groups), composed via “MakeExpression” (save `.json` expressions) and “Expressions library” (one slider per saved expression). Where MakeHuman composes expressions from *bone pose units (BVH)*, **MPFB drives Blender shape keys directly**. Earlier MPFB installs have ~25 face units (blink, brow, mouth corner) per game-pipeline audits — version matters.
- Lip-sync: `FaceService.load_targets` loads viseme/face-unit packs onto basemesh and propagates to proxy/clothing meshes.

**Licence:** See §B1 — code GPL-3.0-or-later, **bundled assets incl. targets/expressions CC0 1.0, `faceunits01` by Mika Suominen CC0**. Community asset packs are **per-pack CC0 or CC-BY** — check each.
**Commercial OK? YES for bundled + faceunits01.**  
**Pull-in verdict: PULL — face slider vocabulary + data format.** Its named, artist-readable detail targets are the best template for Build-A-Bitch’s UI sliders, complementing GNM’s unnamed PCA axes.

Source: https://static.makehumancommunity.org/mpfb/releases/release_2016.html

### A3. MakeHuman (standalone) face sliders

Same target library as MPFB2, presented as Modelling tab sliders: macro sliders (gender/age/muscle/weight/height/proportions) + face categories (eyes, nose, mouth, chin, cheeks, ears, forehead) adjusted one category at a time. Expressions in standalone are pose-unit/BVH-based, not shape-key-based (difference above).
**Licence / verdict:** See §B2. **Design reference + source of targets; prefer MPFB2 as the actual pipeline** to avoid the standalone AGPL/export-exception ambiguity.

### A4. DAZ Genesis 9 — Face Control / morph system — DESIGN REFERENCE ONLY

**What it does:**
- **Genesis 9 (2022): unified unisex base** (one figure dials masculine↔feminine), doubled mesh density vs G8, separate mouth + eye geometry, 8K materials, asymmetry morphs, new Proportions system.
- Face: built-in **FACS-based expression dials** (Genesis 8.1 first introduced the Face Control widget; G9 has FACS dials built in), 17 viseme pose controllers (shared G8/G8.1/G9 pattern in importer audits), plus a huge paid morph ecosystem — e.g. “200 Plus Genesis 9” = 270+ head/face dials (cranium, ears, eyes, forehead, brows, cheeks, nose, chin, jaw, mouth/lips, teeth + ethnic/age presets); “JW Face Control Expansion” adds bone-level eye/mouth/nose/brow/ear/cheek movement the default dials can’t reach. Dials are `.dsf` morphs blended arbitrarily — the classic “dial a character” UX.
- Face Control utility: a controller widget beside the head driving all facial bones + dual-eye gaze control with a cameo camera view.

**Licence — VERIFIED trap:**
- DAZ Content under **DAZ EULA (proprietary)**. **2D renders/animations: commercial OK under Standard licence. 3D data (mesh, rig, morphs, textures, FBX/glTF exports thereof): NOT shippable without an Interactive License *per product***, and then only non-native format, extraction-protected, with extra written consent for separate in-game purchase sales / cloud delivery over revenue thresholds. Interactive add-on was $50 on Genesis 9 Starter Essentials when checked 2026-09-15 by a primary-reading audit.
- EULA also excludes DAZ Content as input to AI that generates derivative material.
- **Commercial OK for a PWA creator? NO** (without per-product Interactive licences, and even then a runtime *creator* that redistributes morphs is the worst fit).
**Pull-in verdict: DO NOT PULL. Design reference only** — steal the *UX pattern* (grouped dials, FACS layer over identity dials, Face Control widget) — which is functional, not their assets/names.

Sources: https://www.daz3d.com/introducing-genesis-9 · https://github.com/xander-rudolph/game-asset-engine/blob/HEAD/docs/reference/daz-genesis.md

### A5. Reallusion Character Creator — Headshot + SkinGen — DESIGN REFERENCE ONLY

**What it does (CC5 / Headshot 3, launched 2026-04-27 for CC5):**
- **Headshot 3:** AI photo→head (front photo, optional side; proprietary image-to-3D model, lens correction, de-lighting, texture reprojection) **or** mesh→head (wrap a scan/sculpt into a rigged CC head). Includes **Headshot Morph 1400+** — 1,400+ categorised head morphs (global → skull/ears/jaw peripheral → detailed features), 58 preset facial morphs with intensity sliders, on-mesh Sculpt Morphs, spline-based contour shaping. Headshot 3.0+ can also generate a matching **body shape from full-body photos**. Perpetual: CC5 $299, Headshot 3 $199 (store, 2026).
- **SkinGen Premium:** layered skin synthesis — 21 dynamic material tools, stackable Normal / Detail / Blemish / Makeup / SFX layers, 1K→4K, scan-based assets. Ships with Extended Licence at Standard price per Reallusion forum staff (2022, CC4 era — re-check for CC5).
- CC base itself: HD subdivision workflow, ActorMIXER (blend characters by gender/age/ethnicity “like genes”).

**Licence — VERIFIED, fatal for this use case:**
Reallusion Content EULA (updated 2026-11-01), §1.16 defines “Character Generation System” as *any* system letting end-users at runtime “generate, morph, or customize characters via morph sliders, bone manipulation, parametric shaping…” using Reallusion content. §2.1(C) / staff clarification: **You may NOT use Content or Derivative Content “for online or in-software character generation”, in character-generation APIs, or as embedded content in apps/online services — modified or not — without a negotiated Enterprise licence.** Fixed, non-customisable characters in a commercial game = allowed (with Extended Licence where required); a player-facing creator = prohibited.
**Commercial OK for Build-A-Bitch? NO.**
**Pull-in verdict: DO NOT PULL. Design reference only** — photo→head workflow, 1400+ morph *taxonomy*, SkinGen’s layer stack (base skin → detail → blemish → makeup) are the industry benchmark to match functionally with GNM + MediaPipe + own textures.

Sources: https://www.reallusion.com/character-creator/headshot/default.html · https://www.reallusion.com/Content/EULA/EULA.htm · https://discussions.reallusion.com/t/clarification-on-eula-for-using-character-creator-with-custom-assets-and-edited-morphs-in-game-with-character-customization-system/14770

### A6. MetaHuman facial rig — DESIGN REFERENCE + ONE PULLABLE PIECE

**What it does:**
- **RigLogic + DNA:** a few hundred semantic controls → joint transforms + blendshape channels + animated wrinkle-map weights. Primary/secondary breakdown from DNA audits: **174 GUI controls, 263 raw controls → ~700–800 facial joints, 782 blendshape channels**, 1,000+ corrective expressions. 3Lateral whitepaper: state-of-the-art rig ≈ 200 FACS controls + 1,000+ correctives + ~800 joints.
- Controls follow **MHFDS** naming (`CTRL_L_brow_raiseIn`, `CTRL_C_jaw_open`…); 52 ARKit channels map 1:1 as semantic inputs (Live Link Face). Per-vertex RigLogic deformation is LOD0-only.
- Workflow 5.6–5.8: Creator now *inside* Unreal Editor (web Creator closed 2026-11-05, 90-day download window); Mesh-to-MetaHuman (5.8: full-body, any topology → rigged MetaHuman); Animator: markerless face + (5.8) full-body capture from a single camera.

**Licence — SPLIT, verified:**
- **Characters/assets/DNA files: Unreal Engine EULA + MetaHuman Content Addendum (proprietary, NOT open source).** Since UE 5.6 (June 2025): free under $1M gross revenue; above that $1,850/seat/yr; Epic FAQ (official, metahuman.com/faq): “MetaHuman characters and animation [may] be used across all engines and creative software”, classed as Non-Engine Products so no 5% royalty in other engines; selling characters/clothing on marketplaces allowed; **using MetaHumans/output to train/enhance AI models prohibited**. *Note:* an April 2026 third-party migration guide claims cross-engine shipping is still prohibited — **that conflicts with Epic’s own current FAQ; trust the FAQ/EULA, but this is a fast-moving term — re-read the EULA at ship time.**
- **OpenRigLogic + DNA libraries: MIT** — open-sourced in UE 5.8 (June 2026) as the first MetaHuman DevKit component, GitHub `EpicGames/OpenRigLogic`. MIT covers the *solver/format code only — it does NOT relicense any MetaHuman character, texture, groom, or DNA file.*
**Commercial OK?** Characters: conditional (UE EULA). OpenRigLogic code: YES.
**Pull-in verdict: PULL OpenRigLogic (MIT) as rig-evaluation design/code reference. DO NOT PULL MetaHuman assets/DNA into the PWA.** Its control taxonomy (GUI vs raw controls, correctives, wrinkle maps) is the gold-standard rig design to emulate on MPFB2/GNM data.

Sources: https://www.metahuman.com/faq · https://github.com/HolotypePteLtd/metahuman_arkit_export · https://cdn2.unrealengine.com/rig-logic-whitepaper-v2-5c9f23f7e210.pdf

### A7. The banned / trapped face models — for the record

| Model | Licence (verified) | Commercial? |
|---|---|---|
| **FLAME 2017/2019/2020 + Blender add-on** | MPI Software Copyright Licence — non-commercial research/education/art only; commercial via `ps-license@tue.mpg.de` | **NO** |
| **FLAME 2023 Open — ONLY this variant** | **CC-BY 4.0** (“share and adapt for any purpose, including commercial use”, pornographic use still barred) — official FLAME licence page, Nov 2025 news | YES, with attribution — **but** texture model is separately **CC-BY-NC-SA 4.0 (NO)**, and data is NC-only. Mixed-licence minefield. |
| **Basel Face Model (BFM 2009/2019)** | University of Basel — non-exclusive, non-transferable, internal non-commercial research/evaluation only; no distribution; commercial via Unitectra | **NO** |

**Verdict:** Even the FLAME 2023 Open exception does not beat GNM (Apache-2.0, no attribution, includes teeth/tongue/eyes). **Stay out — GNM replaces this whole family.** Note: any pipeline whose *weights were trained on BFM* inherits the problem (e.g. SadTalker/Deep3DFaceRecon audits) — check provenance, not just code licence.

Sources: https://flame.is.tue.mpg.de/modellicense.html · https://faces.dmi.unibas.ch/bfm/content/basel_face_model/downloads//BFM_NonCommercial_License_Agreement.pdf

---

## (b) PARAMETRIC BODY

### B1. MPFB2 — MakeHuman Plugin for Blender 2.x — THE CORE

**What it does:** Full parametric human in Blender (extension, Blender 4.2+; current 2.0.17 in 2026 audits). Macro phenotype sliders + 1,258 detail targets + rigs (incl. game-engine / Unreal-style rig), skins, clothes, poses, expressions (see A2). Headless scriptable: `create_human()` → bake targets → export FBX/GLB.

**Licence — VERIFIED from primary `LICENSE.md` / `LICENSE.ASSETS.md` as quoted in multiple independent audits:**
- **Add-on code: GPL-3.0-or-later** — tool only. If you redistribute the add-on itself, GPL applies. Using it offline to generate assets does not GPL your game/PWA.
- **Bundled assets — base mesh, targets, rigs, poses, expressions, skins, clothes, JSON: CC0 1.0 Universal.** Commercial, closed-source, no attribution required.
- **Output (§D, verbatim in audits): “the MakeHuman team makes no claim whatsoever over output”** — exports, scripted generation, renderings, saved blends are *your data*.
- **Asset trap — REAL:** the ~281 MB `makehuman_system_assets_cc0.zip` pack is CC0, but **community asset packs are per-file CC0 *or* CC-BY** (e.g. bodyparts06 is CC-BY — credit must survive). Policy used by other shippers and recommended here: **CC0-labelled packs only; log licence per asset; exclude CC-BY unless credit is wired.**

**Commercial OK? YES (bundled assets).**  
**Platform:** Blender / Python; output is engine-agnostic GLB/FBX.  
**Pull-in verdict: PULL — primary body system.** Keep the GPL add-on *outside* the shipped PWA (offline bake tool, exactly as other commercial pipelines do); ship only CC0 target data / baked GLBs + your own JS evaluator (`mesh = base + Σ target·weight` is trivial in three.js).

### B2. MakeHuman standalone

Same assets/targets, standalone app (latest stable 1.3.0, 2024).
- **Code + data: AGPL-3.0-or-later, with §C exception:** assets bundled in an export made with the file-export function of an *official, unmodified* MakeHuman may be taken under CC0; 2D PNG/BMP/JPG outputs likewise.
- **§D in current `LICENSE.md` copies goes further** (output = combination of CC0 assets + your input, no claim even via scripting/plugins/MPFB) — which *conflicts* with stricter secondary summaries claiming automated/mass exports fall back to AGPL. **This discrepancy is real and unresolved in the sources read — mark the standalone scripted-export route UNVERIFIED / risky, and avoid it: the MPFB2 route (§B1) has no such carve-out in its GPL (not AGPL) licence.** That is the textbook trap the brief warned about: *sibling projects, different licences.*

**Pull-in verdict: REFERENCE / target source only. Do not build the pipeline on standalone exports.**

Source: https://github.com/neurodanzelus-cmd/comfyui_vnccs_utils/blob/HEAD/CharacterData/makehuman/LICENSE.md

### B3. Anny (NAVER Labs, Nov 2025) — THE NEW PERMISSIVE SMPL ALTERNATIVE

**What it does:** Differentiable PyTorch parametric body, **scan-free** — built from MakeHuman anthropometric assets, calibrated with WHO population statistics. **Interpretable phenotype parameters in [0,1]** (age, gender, height, weight, muscle, proportions, local traits like head fat / pregnancy belly) instead of opaque PCA latents — uniquely slider/LLM-friendly. Unified lifespan: infants → elders, one topology. 13,380 verts / 13,378 quads, default compact rig 104 bones (full MakeHuman rig 163 bones available; Mixamo-style + SOMA rigs in later versions), full-body + part models for hands and faces, facial actions from `faceunits01`. Fitting error reported competitive with SMPL-X (~2.4 mm on 3DBodyTex in secondary audits — **UNVERIFIED** on primary paper read here beyond the claim’s existence).

**Licence — VERIFIED from repo/PyPI:**
- **Code + core model: Apache 2.0** (© 2025 NAVER Corp.)
- `data/mpfb2`: CC0 1.0 · `data/faceunits01`: CC0 1.0 · `data/soma` (SOMA-X topology): Apache 2.0
- **⚠️ TRAP: SMPL-X-topology compatibility mode (added v0.3, 2026-02-04) is NON-COMMERCIAL ONLY** — it embeds SMPL-X-derived assets under the MPI licence. For commercial shipping, use *only* Anny’s native MakeHuman topology and exclude that mode from the build.

**Commercial OK? YES (native topology).**  
**Pull-in verdict: PULL / EVALUATE AS BODY ENGINE — strongest candidate alongside MPFB2.** Because Anny *is* MPFB2 data in a differentiable, interpretable form, it can serve as the mathematical core (Python bake + a JS port of its linear blendshape evaluation for the PWA) without new licence exposure. No clothing/textures included — those come from MPFB2 packs.

Sources: https://pypi.org/project/anny/ · https://arxiv.org/html/2511.03589v1 · https://europe.naverlabs.com/blog/anny-a-free-to-use-3d-human-parametric-model-for-all-ages/

### B4. MHR — Momentum Human Rig (Meta, Nov 2025)

**What it does (verified from primary README, opened 2026-11-09):**
- **45 identity params** (20 body + 20 head + 5 hands), **204 pose/model params** (joint angles + scaling, 127 joints), **72 facial expression params** (artist-sculpted, sparse, FACS-following semantic blendshapes, range -1 to +1 — *not* PCA).
- **7 LODs (0–6)**, neural pose correctives, PyTorch differentiable (CPU/GPU, >120 fps claim in paper — secondary), PyMomentum CPU solver, FBX rigs per LOD, SAM 3D Body integration for image→MHR fitting.

**Licence — VERIFIED: Apache 2.0** (repo LICENSE, README footer, conda-forge). Assets are downloaded from a release (`compact_v6_1.model`, corrective blendshapes, `lod?.fbx`, TorchScript model) — **confirm the release assets carry the same Apache grant at pull time; the README asserts the project licence without a separate asset carve-out, unlike Anny.**
**Commercial OK? YES.**  
**Trap:** Its SMPL/SMPL-X *conversion tools* do not import SMPL’s licence if you don’t ship SMPL data — don’t bundle converted SMPL assets. SAM 3D Body itself is under Meta’s separate SAM Licence (permissive but not Apache) — separate check if used.
**Pull-in verdict: PULL / EVALUATE — best face+body-in-one permissive model.** Heavier / more research-grade than Anny (Pixi install recommended, pip experimental); ideal as the *fidelity reference* and possible bake engine, less ideal as a direct JS runtime without baking LOD1 to GLB morphs.

Source: https://github.com/facebookresearch/mhr/blob/HEAD/README.md

### B5. DAZ Genesis 9 body morphs — REFERENCE ONLY
Unified base dialed via Body Morphs packs (waist, hips, muscularity, proportions, asymmetry, HD sculpt levels 3–4). Same licence as §A4: **renders OK, 3D/morph data needs per-product Interactive Licence, extraction-protected, no creator-system redistribution. DO NOT PULL.** Steal the dial-grouping UX only.

### B6. MetaHuman body — REFERENCE ONLY (assets)
Parametric body in Creator (blend archetypes, proportions), Mesh-to-MetaHuman full-body in 5.8, body DNA + RigLogic correctives, MetaHuman Collections for crowds in 5.8. Licence as §A6 (UE EULA, <$1M free, AI-training ban). **DO NOT PULL assets into a PWA; OpenRigLogic (MIT) only.**

### B7. SMPL / SMPL-X / STAR — DO NOT PULL

- **SMPL + SMPL-X (MPI):** “Software Copyright License for non-commercial scientific research purposes” — single-user, non-transferable; permitted: non-commercial research/education/art only; **“any other use, in particular any use for commercial purposes, is prohibited”**, including training NNs for commercial use; no redistribution. Commercial licensing via Meshcapade (exclusive sub-licensor; note secondary reports of Epic acquiring Meshcapade in Feb 2026 — **UNVERIFIED** pricing/future terms; rumoured ~€150k/yr is **RUMOR, not verified**). A separate CC-BY-4.0 page covers only *meshes generated with* the body model — **not the weights/software** — a classic misread trap. SMPL patent US10395411B2 exists.
- **STAR (MPI, ECCV 2020):** Same MPI non-commercial licence verbatim (read on `star.is.tue.mpg.de/license.html` + GitHub LICENSE); sparse local correctives, fewer params than SMPL — irrelevant, licence kills it. Commercial via Meshcapade / `smpl@max-planck-innovation.de`.
- **Consequence:** Any HMR code (WHAM, HMR2.0, TokenHMR, ROMP…) may be MIT/Apache, but its *output needs SMPL model files to become a mesh* — the trap propagates. **DO NOT PULL.**

Sources: https://smpl-x.is.tue.mpg.de/modellicense.html (as quoted in verified audits) · https://star.is.tue.mpg.de/license.html

### B8. GHUM / GHUML (Google, CVPR 2020)
Generative articulated body: GHUM 10,168 verts, GHUML 3,194 verts, deep-learning shape/pose pipeline; underpins BlazePose’s synthetic training data.
**Licence: NO public permissive licence found.** Distribution is **by request form only** (Google Forms link in `google-research/ghum` README), described in the paper as “available for research”. The BlazePose GHUM 3D *model card* is headed “Licensed under Apache 2.0” — that covers the MediaPipe/BlazePose documentation/model context, **not a grant to redistribute GHUM itself. Commercial use of GHUM proper: UNVERIFIED — treat as NO.**
**Pull-in verdict: DO NOT PULL GHUM. Its successor path is GNM (head, Apache) + MediaPipe Pose (see §C1).** Watch for a future GNM Body release — if it ships under the same Apache terms as GNM Head it would supersede this section.

Source: https://github.com/google-research/google-research/tree/master/ghum

### B9. Other permissive full-body options (brief)
- **Microsoft Rocketbox:** 115 rigged avatars, **MIT** — fixed avatars, not parametric; useful as crowd/NPC filler. (Secondary listing — verify repo LICENSE at pull.)
- **MB-Lab / CharMorph `mb_*` bases:** outputs/code **AGPL**-contaminated per multiple audits — **DO NOT PULL.**
- **UMA (below)** — MIT framework, Unity-only.

---

## (c) IN-BROWSER EQUIVALENTS

### C1. MediaPipe Tasks Vision (JS) — THE FITTING / CAPTURE LAYER
`@mediapipe/tasks-vision` (npm, WASM + WebGL GPU delegate, no server, no WebGPU required):
- **Face Landmarker:** **478 3D landmarks + 52 blendshape scores + facial transformation matrix** — the direct input for fitting GNM identity / driving a rig from a photo or webcam. This is the licence-clean replacement for the FLAME/BFM fitting stack in the existing face plan, and the community GNM browser demo already uses it for photo detection on-device (photo never leaves device).
- **Pose Landmarker (BlazePose GHUM):** 33 landmarks, image + metric world coords; Lite/Full/Heavy `.task` variants.
- **Hand Landmarker:** 21 points/hand.
**Licence:** Code + code samples **Apache 2.0** (Google AI Edge docs footer; repo LICENSE). Docs CC-BY 4.0. `.task` model files: distributed by Google for commercial app use and shipped in countless commercial apps; one 2026 audit rates model-file licence confidence “Medium-High” because the model card PDF is image-based — **self-host the `.task` + WASM files in the repo (don’t hotlink the CDN) and retain Google’s notices. Commercial OK? YES (framework).**
**Pull-in verdict: PULL — already the plan’s face-landmark core; extend to Pose/Hand for body proportion fitting.**

Source: https://developers.google.com/edge/mediapipe/demos

### C2. three.js character-creator frameworks

- **M3-org CharacterStudio — MIT.** “Open source web based custom VRM avatar creation platform” — Three.js + WebGL, React now optional, logic in a `CharacterManager` class, trait/asset assembly (needs separate `loot-assets` / `character-assets` repos — **per-asset licences there are separate and must be audited**). Direct descendant of the Webaverse character creator (see C3). **Verdict: PULL as PWA architecture reference / forkable shell — trait system, VRM/GLB export, asset-manifest pattern. Audit every bundled asset separately.**
  Source: https://github.com/M3-org/characterstudio
- **Wawa Sensei / other “Character Studio” three.js tutorials & starters:** small open three.js configurators (swap parts, colours, export GLB) — pattern reference only; licences vary per repo — **UNVERIFIED** as a class.
- **met4citizen/TalkingHead — MIT** (per secondary comparison): Three.js, Ready Player Me / Mixamo avatar speaking, visemes + head motion. Useful lip-sync reference. RPM avatars themselves are under RPM terms — separate.
- **GNM Head browser studio (community):** precomputed-delta GNM in the browser + MediaPipe fitting (see A1) — **best proof-of-concept for Build-A-Bitch’s exact runtime**, licence of that demo code itself **UNVERIFIED** — reimplement the (linear) math, don’t copy the demo blindly.

### C3. VRM ecosystem
- **Format:** VRM = glTF 2.0 GLB + humanoid/expression/spring-bone extensions (VRM Consortium; 0.x `VRM`, 1.0 `VRMC_vrm`). Spec stewarded toward Khronos glTF ratification.
- **Code: `@pixiv/three-vrm` MIT, UniVRM (Unity) MIT** — loaders/runtime only.
- **⚠️ ASSET TRAP — the format carries its licence *inside the file*:** VRM meta fields (`commercialUsage`, `modification`, `redistribution`, `allowedUser`, sexual/violent flags; 1.0 defaults are restrictive: redistribution=false, modification=prohibited). **An MIT loader does NOT make a `.vrm` file MIT.** Only explicitly cleared samples are safe to bundle (e.g. VRM Consortium “Vita” — CC0 per secondary audit; pixiv AvatarSample_A/B/C — VRM Public License 1.0, redistribution + corporate commercial allowed, no credit). VRoid Studio itself is free with broad commercial use, but **each VRoid Hub model’s flags govern**.
**Verdict: USE three-vrm (MIT) if VRM export/interop is wanted; generate your own VRMs from MPFB2/GNM data so the embedded licence is yours to set. Never bundle third-party VRMs without reading their embedded meta.**

### C4. Webaverse / Exokit — lineage, not a pull
Webaverse (open web metaverse, three.js) originated the character-creator that M3-org CharacterStudio forked; its own Character Creator / studio (`webaverse-studios/CharacterCreator`) follows the same trait-assembly pattern. **Exokit** (native XR browser engine) and Exokit Avatars are **unmaintained** per awesome-webxr listings (“original repo is no longer maintained, use the fork”). **Verdict: DO NOT PULL Webaverse/Exokit directly — pull their living descendant, CharacterStudio (C2), and the pattern (manifest-driven traits → assembled GLB/VRM).**

### C5. UMA — Unity Multipurpose Avatar — ARCHITECTURE REFERENCE
MIT, Unity 6.3+ (UMA 3.1). Runtime character generation done right for a decade: **DNA (46+ tweakable values: height → ear rotation), Slots (meshes), Overlays (textures), texture atlasing, skinned-mesh combining, packed avatar recipes for network replication.** Unity/C# only — cannot run in a PWA. **Verdict: DO NOT PULL code; COPY THE ARCHITECTURE — DNA + Slot + Overlay + Recipe is precisely the data model to reimplement in TypeScript for Build-A-Bitch (MPFB2 targets = DNA, parts = Slots, SkinGen-style layers = Overlays).**
Source: https://raw.githubusercontent.com/umasteeringgroup/UMA/master/README.md

---

## RECOMMENDED STACK FOR BUILD-A-BITCH (from this research)

1. **Offline bake (Blender/Python, not shipped):** MPFB2 (GPL tool, CC0 data) + GNM Python (Apache-2.0) + optionally Anny/MHR (Apache-2.0) for fitting/validation.
2. **Shipped data (PWA repo):** CC0 MPFB2 base + targets (or Anny native-topology blendshapes), GNM-baked head deltas as GLB morph targets, own/CC0 textures only. Per-asset licence log; CC-BY packs excluded or credited; **zero SMPL/FLAME/BFM/DAZ/Reallusion/MetaHuman-asset bytes.**
3. **Runtime (three.js):** linear morph evaluator (UMA-style DNA/Slot/Overlay/Recipe in TS) + CharacterStudio trait patterns + optional three-vrm export.
4. **Photo fitting (on-device):** MediaPipe Face Landmarker (478 pts + 52 blendshapes) → solve GNM identity / MPFB detail targets; Pose Landmarker → body proportions. No photo leaves the device.
5. **Design benchmarks (functional steal only):** Headshot’s morph taxonomy + photo workflow, SkinGen’s layer stack, Genesis 9’s grouped FACS-over-identity dials, MetaHuman RigLogic’s GUI/raw/corrective separation, OpenRigLogic (MIT) evaluation order.

---

## SUMMARY TABLE

| Component | Capability | Licence | Commercial OK? | Pull-in verdict |
|---|---|---|---|---|
| **Google GNM Head v3** | 253 identity + 383 expression PCA, eyes/teeth/tongue, semantic sampler | **Apache-2.0** (code + weights) | **YES** | **PULL — head core (offline bake → GLB deltas)** |
| **MPFB2** | Full body+face, macros + ~1,258 targets, 52 ARKit face units (faceunits01) | Code **GPL-3.0+**; bundled assets **CC0 1.0**; output unclaimed | **YES** (assets) | **PULL — primary body/face data; GPL tool stays offline** |
| **MakeHuman standalone** | Same targets, standalone sliders | Code/data **AGPL-3.0** + CC0 export exception (§C/§D conflict) | Ambiguous for scripted export | **REFERENCE ONLY — use MPFB2 route** |
| **NAVER Anny** | Full body, interpretable [0,1] phenotypes, infants→elders, hands/face parts | Code/model **Apache-2.0**; MPFB2/faceunits data **CC0**; soma **Apache-2.0** | **YES — native topology only** | **PULL/EVALUATE — body engine; EXCLUDE SMPL-X topology mode (NC)** |
| **Meta MHR** | 45 identity + 204 pose + 72 FACS expr, 7 LODs, 127 joints | **Apache-2.0** | **YES** | **PULL/EVALUATE — fidelity body+face; bake LOD to GLB** |
| **MediaPipe Tasks Vision (JS)** | Face 478 pts + 52 blendshapes; Pose 33; Hand 21/hand; WASM on-device | **Apache-2.0** (code/samples) | **YES** | **PULL — photo fitting / capture layer** |
| **OpenRigLogic + DNA libs (Epic)** | MetaHuman rig evaluation, DNA format | **MIT** | **YES** (code only) | **PULL — rig-eval reference/code** |
| **CharacterStudio (M3-org)** | Web VRM/GLB trait creator, Three.js, CharacterManager | **MIT** (code; assets separate) | YES (code) | **PULL — PWA shell/architecture; audit assets** |
| **three-vrm / UniVRM** | VRM loading/runtime in three.js / Unity | **MIT** (code) | YES (code) | **PULL if VRM interop wanted; per-file VRM licence trap** |
| **UMA** | Unity runtime DNA/Slots/Overlays/Recipes | **MIT** | YES | **REFERENCE — copy architecture in TS, not code** |
| **MetaHuman characters/DNA** | 174 GUI / 263 raw controls → 782 blendshapes, ~800 joints, full body | **UE EULA** (<$1M free; $1,850/seat above; no AI training) | Conditional | **DO NOT PULL assets — design reference only** |
| **DAZ Genesis 9** | Unified base, FACS dials, 270+ dial packs, 8K | **DAZ EULA proprietary**; 3D needs per-product Interactive Licence | **NO** for creator/PWA (renders only) | **DO NOT PULL — UX reference only** |
| **Reallusion CC5 + Headshot 3 + SkinGen** | Photo→head, 1,400+ morphs, layered skin | **Reallusion Content EULA proprietary** | **NO — in-game/online character generation expressly prohibited** w/o Enterprise | **DO NOT PULL — workflow reference only** |
| **SMPL / SMPL-X** | Body (X: +face/hands) parametric | **MPI Non-Commercial Research**; commercial via Meshcapade | **NO** | **DO NOT PULL** |
| **STAR** | Sparse-corrective body, SMPL successor | **MPI Non-Commercial Research** | **NO** | **DO NOT PULL** |
| **FLAME (classic) / BFM** | Face PCA + jaw/neck/eyes | **MPI NC / Basel NC** (FLAME 2023 Open alone is CC-BY 4.0, texture NC-SA) | **NO** (Open variant: partial) | **DO NOT PULL — superseded by GNM** |
| **GHUM / GHUML** | Articulated body, BlazePose ancestor | **No public licence; request-form, research only — commercial UNVERIFIED** | **Treat as NO** | **DO NOT PULL — watch for future GNM Body** |
| **Webaverse / Exokit** | Web metaverse + avatar creator lineage | Mixed / unmaintained | — | **DO NOT PULL — use CharacterStudio descendant** |

*Unverified items flagged in-line: GNM Body existence (none found), Meshcapade/Epic acquisition + pricing (rumor), MHR release-asset licence uniformity (re-check LICENSE at pull), MediaPipe `.task` model-file licence confidence (Medium-High), MakeHuman standalone §D vs mass-export summaries (conflicting sources — avoided by using MPFB2).*
