# Face-From-Photo / Video Reconstruction — 2024–2026 State of the Art
## Licence audit for the “Build-A-Bitch” system — `mhvnsnt/physics-playground-pwa`
Researched 2026-11-08 (America/Chicago) from primary sources: official licence pages, GitHub repos / LICENSE files, official product / pricing pages, and papers. Anything not read in a primary licence text is marked **UNVERIFIED**, not guessed.

## Executive verdict

1. **The owner’s standing ban is still correct for the classic FLAME stack** — FLAME 2017/2019/2020/2023, DECA, EMOCA, MICA, SPECTRE, INFERNO/EMICA, InsightFace weights, BFM, and Sapiens are all non-commercial / research-only in whole or in load-bearing part.
2. **Two material changes since that ban was written:**
   - **Google GNM Head (2026) is real and Apache-2.0, code + weights, commercial expressly allowed.** It is a full FLAME replacement, not a toy.
   - **FLAME 2023 Open (released Nov 2025) is CC-BY-4.0 and commercial-allowed** — *only* that one model file, after registration, with attribution + pornographic / defamatory-use bans. All other FLAME versions, and the FLAME texture model, remain non-commercial.
3. **The licence-clean top-tier stack is therefore:** MediaPipe Face Landmarker (Apache-2.0) → **Google XR Blocks GNM fitter** (MediaPipe→GNM, JS) → GNM Head (Apache-2.0) in Python/Blender, **plus ICT-FaceKit (MIT)** for ARKit expression rig / deformation transfer. That stack is *not* missing a clean parametric head model anymore.
4. **What it *is* still missing, with no clean drop-in found:** (a) a feed-forward photo→parameters regressor for GNM (DECA/MICA-class, for FLAME only), (b) a clean wrinkle/detail displacement regressor, (c) a clean photo→albedo/PBR texture solver. See “Gaps” at the end.

---

## 1. Perception / landmarks

### 1.1 MediaPipe Face Landmarker + Face Geometry — Google
- **What it does:** On-device detection + dense face geometry from image/video/webcam. Current Tasks API bundles BlazeFace short-range detector + FaceMesh-V2 + blendshape model: **478 3D landmarks (468 face + 10 iris), 52 blendshape scores, facial transformation matrix**. Legacy Face Mesh: 468 landmarks. Face Geometry module: Procrustes fit against a **canonical face model (468-point topology, metric units = cm by default)** to get metric pose + triangular mesh in a right-handed metric space.
- **Licence:** **Apache-2.0, code and models** — MediaPipe repo LICENSE; Google docs / multiple downstream licence audits confirm Apache-2.0 for the `face_landmarker.task` bundle. Note the Tasks telemetry/consent disclosure in Google’s docs is a product obligation, not a licence restriction.
- **Commercial OK?** Yes.
- **Platform:** Web (JS/WASM), Python, Android, iOS. Runs in-browser in a PWA — ideal for Physique Lab.
- **Pull-in verdict:** **PULL — already the correct front end.** It is a landmark/blendshape *detector*, not a head model: no scalp, ears, skull back, teeth, or identity prior. It must be paired with a parametric model (GNM/ICT) — raw landmarks alone are a shell, not a reconstruction.

Sources: `https://github.com/google-ai-edge/mediapipe/wiki/MediaPipe-Face-Mesh` ; Banuba/Google-docs summaries of the Face Landmarker guide at developers.google.com/edge/mediapipe/solutions/vision/face_landmarker

### 1.2 InsightFace / ArcFace (dependency warning)
- **What it does:** Detection (SCRFD), recognition embeddings (ArcFace/Partial FC), alignment. MICA and many FLAME regressors use its `buffalo_l` / `antelopev2` embeddings as identity input.
- **Licence:** **Code: MIT. Training data and all pretrained models: non-commercial research only** — verbatim in the InsightFace README: *“The code of InsightFace is released under the MIT License… The training data containing the annotation (and the models trained with these data) are available for non-commercial research purposes only.”* 2025 updates route commercial licensing for `inswapper` and recognition packs through InsightFace contacts.
- **Commercial OK?** Code yes, **weights no** without a separate deal.
- **Pull-in verdict:** **DO NOT PULL weights.** Any pipeline that silently auto-downloads `buffalo_l` inherits the ban. This is the hidden poison in MICA / LivePortrait-style stacks.

---

## 2. Parametric head models (the prior)

### 2.1 Google GNM Head — Generative aNthropometric Model ⭐
- **Verified:** Repo `google/GNM` created **2026-03-23**, LICENSE **Apache-2.0**, 1,629 stars at check. Technical report released **2026-07-28**: *GNM Head: A Generative aNthropometric Model of the human head*, arXiv **2607.23687**, Ploumpis et al., Google.
- **What it provides:** Holistic parametric head learned from large-scale high-res 3D scans + artist assets: **head, face, neck, eyeballs, teeth/gums, and tongue in one statistical space**, skinning weights, UDIM UVs, template textures, semantic samplers.
  - **Topology:** **17,821 vertices / 17,662 quads** (community Maya integration, consistent with model files); triangulated form also provided.
  - **Identity: 253 dims** — 170 head + 3 eyeball + 80 teeth, typical range −3…+3.
  - **Expression: 383 dims** — 100 left eye + 100 right eye + 150 lower face + 32 tongue + 1 iris.
  - **Pose:** 4 joints (neck, head, left eye, right eye), axis-angle + translation.
  - **UV:** UDIM tiles **1001 skin, 1002/1003 left eye interior/exterior, 1004/1005 right eye, 1006 teeth/gums, 1007 tongue**.
  - **Weights:** `gnm_head.npz` (~51–53 MB), hosted on Hugging Face `google/gnm-v3` and Kaggle `google/gnm-v3`, auto-downloaded and cached on first `GNM.from_remote()`.
  - **Backends:** NumPy (primary), JAX, PyTorch, TensorFlow, unified API. Tested on Python 3.13 in the shape package.
  - Paper claim: *“consistently outperforms FLAME across these downstream modalities”* in tracking fidelity and generative expressiveness — treat as vendor paper claim, not independent benchmark.
  - Limitations stated by Google: training demographics use binary gender + four broad groups from 3DMM convention; not full human diversity.
- **Licence:** **Apache License 2.0** — repo LICENSE, HF model card (`license: apache-2.0`), and report: *“licensed for both academic research and commercial applications.”*
- **Commercial OK?** **Yes, expressly.**
- **Platform:** Python; JS/Web via XR Blocks (below); community Maya panel exists. No official Blender addon found — Blender integration is via Python/`trimesh`/OBJ-GLB export, which suits a headless Blender pipeline.
- **Pull-in verdict:** **PULL — this is the centrepiece.** It replaces FLAME+BFM+FaceWarehouse as the identity/expression prior with a single clean licence.

Sources: `https://github.com/google/GNM` ; `https://github.com/google/GNM/blob/main/gnm/shape/README.md`

#### GNM fitting — the glue that already exists: Google XR Blocks Avatar Lab
- **What it does:** Browser JS fitter: MediaPipe FaceLandmarker (478 landmarks + 52 blendshapes) → GNM parameters. Includes closed-form similarity fit (Horn’s method), **differential landmark registration** — it fits *landmarker-on-GNM-reference vs. landmarker-on-photo*, cancelling MediaPipe’s ~**11 mm RMS z-depth bias** instead of baking a deep skull into identity — and **ridge-regularized alternating identity inversion over 166 skull-fixed rigid landmarks**, plus live expression retargeting.
- **Licence:** Part of Google’s XR Blocks / GNM ecosystem release; exact per-sample licence **UNVERIFIED** in this pass — check the `google/xrblocks` LICENSE before vendoring code verbatim.
- **Pull-in verdict:** **PULL THE ALGORITHM, verify the sample licence first.** Do not hand-roll a naive landmark→GNM least-squares fit — the differential-bias correction is the difference between likeness and a distorted head. Community equivalents implementing the same recipe: GNM-Studio (Tauri/Three.js, 118 stable landmarks, 48-mode constrained subspace) and gnm-maya (68-landmark MediaPipe, damped Gauss-Newton) — both community, licence-check individually.

Source: `https://github.com/google/xrblocks/blob/HEAD/samples/avatar_lab/gnm/README.md`

### 2.2 FLAME — MPI for Intelligent Systems
- **What it does:** Linear head model from 3,800 4D scans: shape + expression + jaw/neck/eye pose, 5,023-vertex topology (standard release). The de-facto research standard; almost every regressor below outputs FLAME parameters.
- **Licence — split, read carefully (official model licence page):**
  - **FLAME 2017, 2019, 2020, 2023, and the FLAME 2020 Blender Add-on:** *“Software Copyright License for non-commercial scientific research purposes”* — sole purpose non-commercial research/education/art; *“any use for commercial, pornographic, military, or surveillance purposes is prohibited”*; commercial via `ps-license@tue.mpg.de`.
  - **FLAME 2023 Open ONLY (Nov 2025):** *“Creative Commons Attribution license… share and adapt the model for any purpose, **including commercial use**”* (CC-BY-4.0), with citation, registration/download agreement, and bans on pornographic and fake/libellous/misleading/defamatory use. Conversion code 2023→2023 Open was released with it.
  - **FLAME texture model:** **CC BY-NC-SA 4.0** — non-commercial, share-alike. Do not mix it into a commercial build.
  - PyTorch/TF *implementation code* in community repos (e.g. FLAME_PyTorch) is MIT — that does **not** licence the model files.
- **Commercial OK?** 2017–2023: **No.** 2023 Open model only: **Yes, with conditions above.**
- **Pull-in verdict:** **DO NOT PULL 2017–2023.** FLAME 2023 Open is a lawful *fallback/comparison* prior if GNM fitting stalls, but it is lower-fidelity than GNM, registration-gated (cannot be freely redistributed in a public repo — users fetch it themselves), and its texture space stays NC-SA. Prefer GNM.

Sources: `https://flame.is.tue.mpg.de/modellicense.html` ; `https://flame.is.tue.mpg.de/index.html` ; texture: `https://flame.is.tue.mpg.de/texturelicense.html`

### 2.3 BFM — Basel Face Model, University of Basel
- **What it does:** PCA shape/colour/expression model. BFM 2009: 200 scans, ~53,490 vertices. BFM 2017: 200 neutral heads + 160 expression deformations, face-12 crop commonly used. Underlies 3DDFA_V2, NextFace, Deep3DFaceRecon, eos, and many others.
- **Licence:** **Non-commercial licence agreement** — BFM 2017 agreement grants *“non-exclusive, non-transferable, royalty-free license… for internal, non-commercial research, evaluation or testing purposes”* only; no manufacture/sale of products from the data. Commercial is a separate paid licence — a public GitHub issue reports a quote of **€10,000/yr or €40,000 perpetual** (single anecdote, **UNVERIFIED** as current price list).
- **Commercial OK?** **No** on the free licence.
- **Pull-in verdict:** **DO NOT PULL.** This is why “MIT-licensed” 3DDFA_V2 is not commercially clean end-to-end (see §3.5).

Source: `https://faces.dmi.unibas.ch/bfm/BFM2017_NonCommercial_License_Agreement.pdf`

### 2.4 FaceWarehouse — Zhejiang University
- **What it does:** *Dataset / bilinear model, not a reconstruction library:* 150 subjects aged 7–80, Kinect RGB-D, neutral + 19/47 expressions, common topology of **11,510 vertices**. Historically used for expression bases paired with BFM identity.
- **Licence:** **UNVERIFIED** — no primary licence text was retrieved in this pass (distribution is by application to the authors). Do not assume commercial rights.
- **Pull-in verdict:** **DO NOT PULL until a licence is obtained in writing.** Obsolete as a prior now that GNM/ICT ship expression spaces cleanly.

### 2.5 ICT-FaceKit — USC Institute for Creative Technologies ⭐ (clean find)
- **What it does:** Morphable face model + toolkit: full-head template with **ears, neck, scalp, teeth, eyeballs — 26,719 vertices**, **100 identity modes**, and **53 ARKit-named expression meshes** (`jawOpen`, `mouthSmile_L`, `eyeBlink_L`, …; light release lacks `tongueOut`) sharing one topology, so each expression = expression − neutral as a shape key. Names align with MediaPipe/ARKit blendshape naming, making retargeting direct.
- **Licence:** **MIT** for the released (light) model — code, head mesh, and morph data, notice embedded in the OBJs. A separate “full ICT Face Model” under a USC-specific licence is *not* the MIT release — ship only the MIT tier.
- **Commercial OK?** **Yes (MIT tier).**
- **Platform:** Python + Blender scripts (note: old scripts use `bpy.ops.import_scene.obj` — needs `wm.obj_import` on Blender 4.x).
- **Pull-in verdict:** **PULL — the main thing the MediaPipe+GNM stack was missing besides GNM itself.** Use it for: (1) 52/53-shape ARKit expression rig via deformation transfer onto GNM/character topology, (2) a second, independent full-head template for non-rigid wrap targets. Its identity space is reported weaker/older (2020, dormant) than GNM’s — use GNM for identity, ICT for expressions/rig.

Sources: `https://github.com/USC-ICT/ICT-FaceKit` (via GitPlanet mirror summary); licence corroborated in `https://github.com/fernandotonon/qtmesheditor/blob/HEAD/THIRD_PARTY_AI_MODELS.md`

### 2.6 eos + Surrey Face Model
- **What it does:** Lightweight header-only C++ 3DMM fitting library (landmark + shape + camera fitting); supports SFM, BFM 2009/2017, 4DFM, LYHM.
- **Licence:** **Code: Apache-2.0. Bundled low-res Surrey model: non-commercial only**; full SFM by signed agreement.
- **Pull-in verdict:** Code pattern is clean and worth studying for fitting math; **do not ship the Surrey model commercially.** GNM + XR Blocks fitting supersedes it for this project.

---

## 3. Single-photo / video regressors & fitters (FLAME/BFM family)

### 3.1 DECA (SIGGRAPH 2021) — MPI-IS
- **What:** Single-image FLAME regressor: coarse shape/expression/pose/albedo/lighting + a detail encoder producing a UV displacement map for person-specific wrinkles. PyTorch, needs PyTorch3D + FLAME 2020 download.
- **Licence:** Official site + repo, verbatim: *“This code and model are available for non-commercial scientific research purposes”*; commercial via MPI licensing. **Commercial: No.**
- **Verdict: DO NOT PULL.**

Sources: `https://deca.is.tue.mpg.de/license.html` ; DECA README on GitHub

### 3.2 EMOCA / EMOCAv2 (ECCV 2022 workshops / 2023)
- **What:** DECA + emotion-recognition encoder; much better perceived emotion/expressive expressions from a single image. Now deprecated in favour of INFERNO.
- **Licence:** Same MPI **non-commercial scientific research** licence as DECA, verbatim on its licence page. **Commercial: No. Verdict: DO NOT PULL.**

Source: `https://emoca.is.tue.mpg.de/license.html`

### 3.3 MICA (ECCV 2022) — MPI-IS
- **What:** Best-in-class *neutral, metric* identity shape: ArcFace embedding → FLAME shape only, invariant to expression/pose/lighting. Still the identity initializer used by FlowFace and Pixel3DMM.
- **Licence:** MPI non-commercial family (repo LICENSE, per multiple audits); **plus** FLAME 2020 (NC) **plus** InsightFace weights (NC, §1.2) — triple-tainted. Its training dataset is stated *“shared only for academic, non-commercial usage.”* **Commercial: No. Verdict: DO NOT PULL.**

### 3.4 SPECTRE (CVPR 2023 workshops)
- **What:** Video face reconstruction on top of DECA with a lip-reading / visual-speech perceptual loss — best mouth articulation while speaking.
- **Licence:** **Non-commercial** per its project distribution and FLAME/DECA dependency; exact repo LICENSE text not directly re-read in this pass, so the repo-file wording is **UNVERIFIED**, the FLAME dependency ban is not. **Commercial: No. Verdict: DO NOT PULL.**

### 3.5 INFERNO / EMICA (DECA successor, current)
- **What:** Maintained library succeeding EMOCA; **EMICA = DECA + EMOCA + SPECTRE + MICA combined**, described by its author as producing *“excellent results”* — currently the strongest MPI-stack reconstruction quality.
- **Licence:** Repo, verbatim: *“This code and model are **available for non-commercial scientific research purposes**.”* **Commercial: No. Verdict: DO NOT PULL** — quality reference only; it defines the bar GNM fitting must meet.

Source: `https://github.com/radekd91/inferno`

### 3.6 SMIRK (CVPR 2024)
- **What:** FLAME regressor with analysis-by-neural-synthesis training; notably good at extreme/asymmetric/subtle expressions. MobileNetV3 encoders for pose/shape/expression.
- **Licence:** **Repo code: MIT** (LICENSE in `georgeretsi/smirk`) — **but it is a FLAME regressor**: usable output requires FLAME assets under §2.2. With FLAME **2023 Open** (CC-BY) instead of FLAME 2020, a commercial path is *arguable* — **UNVERIFIED** that SMIRK’s released weights/configs are compatible with 2023 Open without retraining, and its neural renderer was trained in the FLAME-2020 ecosystem.
- **Verdict: HOLD — most promising FLAME-family candidate *if* a 2023-Open-compatible checkpoint is verified. Do not pull on the MIT label alone.**

### 3.7 3DDFA / 3DDFA_V2 (ECCV 2020)
- **What:** Fast, stable dense alignment: MobileNet regressor → 62-dim 3DMM params → **~38,365-vertex BFM mesh**, plus pose/landmarks. ONNX path exists, ~ms/face on CPU. Face-only (no scalp/ears/back of head).
- **Licence:** **Code: MIT. Model basis: modified BFM 2009, academic use only** (see §2.3) — downstream notices state this explicitly: *“only for academic use. For commercial use, you need to apply for the commercial license [from Basel].”*
- **Commercial OK?** Code yes, **shipped system no.**
- **Verdict: DO NOT PULL as a product dependency.** Its speed/ONNX engineering is a useful reference for a GNM regressor.

### 3.8 NextFace / DeepNextFace (Eurographics 2021)
- **What:** High-fidelity monocular reconstruction with differentiable ray tracing (Mitsuba-class in forks): geometry + **PBR skin reflectance (diffuse/specular/roughness/normals)**, camera, and illumination — the strongest open *texture/material* reconstruction in this list.
- **Licence:** **Repo code: GPL-3.0** (LICENSE, 675 lines) — commercial use is permitted *by GPL*, but distribution triggers copyleft for the combined work; **and** it requires **BFM 2017 (NC, §2.3)** downloaded under its own agreement, plus MediaPipe (Apache) landmarks.
- **Verdict: DO NOT PULL into a proprietary PWA pipeline.** GPL + BFM together kill it for this use. It is the quality reference for the missing clean albedo/PBR stage (see Gaps).

### 3.9 HRN (CVPR 2023, Alibaba DAMO)
- **What:** Hierarchical Representation Network: disentangled low/mid/high-frequency geometry + detail priors + de-retouching module; <1 s inference, CUDA + nvdiffrast + PyTorch3D. Multi-view extension MVHRN.
- **Licence:** Reported **Apache-2.0** for the repo (`youngLBW/HRN`) in a 2026-08 licence dossier citing the repo — **primary LICENSE file not directly re-read in this pass, so treat as UNVERIFIED**, and verify what 3DMM basis / pretrained detail priors the released weights embed before any commercial reliance.
- **Verdict: HOLD / VERIFY.** If its LICENSE and weights are genuinely Apache with no BFM/FLAME basis inside, HRN is the *only* candidate clean detail-reconstruction method found. That verification is a single focused follow-up, worth doing before building a detail stage by hand.

### 3.10 Pixel3DMM (ICLR 2026) ⭐ quality leader, licence unclear
- **What:** State-of-the-art single-image FLAME fitting: two DINOv2-based ViTs predict **per-pixel surface normals + UV coordinates**, which constrain an optimization fit; trained on >1,000 identities / 976K images registered to FLAME topology; authors report **>15% better geometric accuracy** than prior baselines on posed expressions, and it tops the new NeRSemble-SVFR benchmark in the Pix2NPHM comparison (CD ~1.66 vs DECA 2.07, MICA 1.68 posed/neutral tables). Uses MICA to initialize identity.
- **Licence:** GitHub API reports repo licence as **“Other / NOASSERTION”** — no clean SPDX licence verified; method depends on **FLAME + MICA (both NC)** and DINOv2 priors. **Commercial: No on current evidence.**
- **Verdict: DO NOT PULL. Benchmark/reference only** — its *idea* (predict normals+UV, then fit the clean model) is directly transferable to GNM: train/fine-tune a normals/UV head against **GNM topology** instead of FLAME and the architecture becomes clean. That is a build job, not a pull.

### 3.11 TokenFace (2023), FlowFace (2024)
- **What:** Transformer regressors (TokenFace: trainable on mixed 2D+3D data; FlowFace: ViT predicting UV→image flow, iteratively refined). Both strong feed-forward baselines in the Pixel3DMM/Pix2NPHM benchmarks.
- **Licence / availability:** Pixel3DMM paper notes **FlowFace was “not publicly available”** at benchmark time and TokenFace authors provided results rather than a public release — **no pullable, licence-verified release found; UNVERIFIED** for any newer release.
- **Verdict: DO NOT PULL (nothing clean to pull).**

### 3.12 Pix2NPHM / NPHM / MonoNPHM (2025)
- **What:** Feed-forward ViT regressing **Neural Parametric Head Model** latent codes (implicit SDF head, higher geometric detail than mesh 3DMMs); optional test-time optimization against Pixel3DMM normals.
- **Licence:** NPHM-ecosystem datasets/models are listed as **non-commercial** in commercial-stack audits (e.g. FaceScape / NeRSemble / NPHM grouped as NC); repo-level licence **UNVERIFIED** in this pass.
- **Verdict: DO NOT PULL without a licence pass. Quality reference for implicit-head detail.**

### 3.13 Face Anything (ECCV/ICLR-cycle 2026, TUM / Huawei Noah’s Ark)
- **What:** Unified **feed-forward 4D** reconstruction + dense tracking from *any* image sequence (single photo to video): jointly predicts depth + canonical facial point maps; ~3× lower correspondence error and +16% depth accuracy claimed vs. prior dynamic methods. FLAME-aligned canonical space via NeRSemble.
- **Licence:** Social/demo summaries describe a ~15 GB checkpoint **licensed for non-commercial use** — primary licence file **UNVERIFIED**; FLAME/NeRSemble lineage suggests NC.
- **Verdict: DO NOT PULL yet; watch it.** If a clean release appears, video→4D tracking is exactly the “face from video” upgrade path — today the clean video path remains MediaPipe (per-frame) + GNM fitting + temporal smoothing.

### 3.14 Sapiens (Meta, human foundation models)
- **What:** Human-centric ViT backbones (0.3B–2B) for pose, segmentation, **depth, and surface normals** — Pixel3DMM-class normal estimation at foundation scale.
- **Licence:** **CC-BY-NC-4.0** on the released weights. **Commercial: No. Verdict: DO NOT PULL** — this blocks the easy “use Sapiens normals to fit GNM” shortcut; a GNM normals head must be trained on clean data or use a permissively-licensed normal estimator (e.g. Depth Anything V2 **Small** is Apache-2.0 while its larger variants are CC-BY-NC — variant-level check required).

---

## 4. Commercial tools (reference / workflow only — do not pull code)

### 4.1 KeenTools FaceBuilder for Blender (+ new KeenFace)
- **What:** Manual/semi-auto pin-based fitting of a proprietary head template to multiple photos inside Blender (also Nuke); textured, MetaHuman-compatible heads; FaceTracker adds performance capture on FaceBuilder topology. The industry benchmark for “artist-in-the-loop photo→head in Blender.”
- **Licence / cost (official KeenTools store, current):** Proprietary subscription, **all plans usable for commercial work, and “everything you create… belongs to you” / models may be sold.** FaceBuilder for Blender: **Freelancer $15.99/mo billed yearly ($191.88/yr) or $19.99/mo monthly; Studio (floating) $699/yr.** Bundles: FaceBundle $999/yr studio, FullBundle $1,399/yr studio. 15-day free trial. (Older $149/$299/$399 perpetual-style pricing in 2020–2022 coverage is superseded.)
- **New (Oct 2026): KeenFace** — KeenTools’ browser, AI, credit-based service: 2–15 images → “production-ready” head, **150 credits × $0.10 = $15/head**.
- **Verdict: REFERENCE ONLY.** No card without owner approval per standing rules. Its workflow lessons for Build-A-Bitch: multi-photo pin correspondence, per-view texture blending, and “user corrects pins, solver refits” UX. Not embeddable in a GitHub/PWA pipeline.

Source: `https://keentools.io/products/facebuilder-for-blender`

### 4.2 Reallusion Headshot (Character Creator)
- **What:** AI photo→rigged CC head (Auto/Image modes) + Mesh Mode converting imported scans to CC characters; now **Headshot 3 for Character Creator 5, launched 2026-04-27**: new image-to-3D model, 58 preset morphs, spline reshaper with independent front/side control.
- **Licence / cost:** Proprietary, Windows, requires CC. Headshot 2 perpetual **$199** (pre-launch offer $129 with free Headshot 3 upgrade; Headshot 3 early-bird $129, upgrade $99). Character Creator 5: **$299 perpetual** or **$99/yr / $29/mo** subscription (2026 pricing change).
- **Verdict: REFERENCE ONLY.** Closed CC-ecosystem output, not a web/Blender pipeline component. Workflow lesson: single-photo default + morph-slider correction stage after auto-fit.

### 4.3 Epic MetaHuman — Creator / Mesh-to-MetaHuman / Animator
- **Workflow (the reference pipeline to copy):**
  1. **Mesh-to-MetaHuman:** import a custom head mesh (scan, sculpt, or photogrammetry) → automatic landmark/track placement → solver conforms it to the MetaHuman topology/rig → parametric identity you can keep editing in Creator.
  2. **MetaHuman Creator:** parametric blending/editing of that identity (presets are starting points, fitted meshes are the pro path).
  3. **MetaHuman Animator:** video (iPhone / stereo HMC, now also monocular in recent UE versions) → solved facial performance on the rig, with per-frame identity calibration.
  That three-stage shape — *fit to a fixed production topology → parametric edit → performance solve on the same rig* — is exactly the Build-A-Bitch architecture with GNM substituted for the MetaHuman topology.
- **Licence — changed in UE 5.6 (2025), read the current FAQ, not old summaries:** MetaHuman is **included under the standard Unreal Engine licence, no separate licence**; free under **$1M revenue**, seat licences above that ($1,850/yr cited at launch coverage). Characters/animations are classed **Non-Engine Products**: Epic’s current FAQ states they may be used **across all engines and creative software**, sold on marketplaces, and used in other-engine games **without UE royalties** (seat licence still applies >$1M). **Oct 2026 EULA revision** additionally *removed* the former ban on using MetaHuman characters/curves as AI/ML training input. Older “Unreal-only forever” explainers (and the in-context rule that MetaHuman renders must never train models) are **superseded by Epic’s current text — flagging for the owner’s canon, not silently adopting it.**
- **Verdict: WORKFLOW REFERENCE + lawful export target, not a pull-in.** Nothing runs in a browser PWA or a Blender repo pipeline; the tools live in Unreal Editor 5.6+. A GNM-built head could be sent *to* Mesh-to-MetaHuman as an output path.

Sources: `https://www.metahuman.com/faq` ; `https://www.cgchannel.com/2025/06/you-can-now-sell-metahumans-or-use-them-in-unity-or-godot/`

---

## 5. Body side (brief — the task’s stack is face-led)

### Anny — NAVER (2025) ⭐
- Differentiable PyTorch full-body model on MakeHuman/MPFB2 assets: interpretable phenotype params (age/gender/height/weight…), infants→elders, 13,380-vert quad topology. **Code: Apache-2.0. MPFB2 assets: CC0 1.0. Face-units pack: CC0.** Exception: optional SMPL-X-topology mode is non-commercial — do not enable it.
- **Verdict: PULL for the body parameter space** alongside MPFB2-in-Blender (MPFB2 code itself is GPL-3.0-or-later — use it as an external Blender addon, never vendored; its *output/assets* are CC0). SMPL/SMPL-X remain MPI non-commercial/patented — **do not pull**, consistent with the FLAME family.

Source: `https://pypi.org/project/anny/`

---

## 6. Gaps — what a MediaPipe + GNM + Blender stack is genuinely missing

| Gap | Why it matters | Clean option found? |
|---|---|---|
| **Feed-forward photo→GNM regressor** (DECA/MICA equivalent) | Optimization fitting (XR Blocks recipe) works but is slower and weaker on single in-the-wild photos than a trained regressor, especially for jaw/pose/expression disentanglement | **None.** All SOTA regressors output FLAME/BFM. Build path: train a regressor *to GNM coefficients* using GNM-fitted pseudo-ground-truth + MediaPipe landmarks — the Pixel3DMM normals/UV-head architecture re-targeted to GNM topology is the best blueprint. |
| **Detail / wrinkle displacement** (DECA detail encoder equivalent) | GNM’s 383-dim expression basis is smooth; it will not reproduce pores, nasolabial depth, or person-specific wrinkles from a photo | **None verified clean.** HRN (§3.9) is the one candidate — **verify its LICENSE + embedded basis first.** Otherwise generate displacement from a permissive normal estimator + GNM-UV bake in Blender. |
| **Photo→albedo / PBR texture** (NextFace equivalent) | GNM ships UDIM layout + template textures, not a solver that removes lighting/shadow from input photos | **None clean** (NextFace = GPL+BFM). Build path: multi-view UV projection + delighting in Blender, the KeenTools-style per-view blend — engineering, not research. |
| **Identity embedding** (ArcFace equivalent) | Needed to verify “same person” across photos and to drive identity initialization | **InsightFace weights are NC.** Needs a permissively-licensed recognition embedding or a GNM-fit-residual metric instead. **UNVERIFIED** — no specific clean replacement was licence-checked in this pass. |
| **Hair** | No component above produces hair geometry/cards | Out of scope of every model audited — remains a separate parts/library problem, as in the owner’s existing hair lanes. |

**Not gaps:** parametric identity (GNM ≥ FLAME), expression basis (GNM + ICT ARKit set), landmarks/blendshapes/video tracking front-end (MediaPipe), fitting math (XR Blocks differential fit), body params (Anny/MPFB2 CC0 assets), Blender delivery (GNM Python API → OBJ/GLB).

---

## 7. Summary table

| Component | Capability | Licence | Commercial OK? | Pull-in verdict |
|---|---|---|---|---|
| MediaPipe Face Landmarker / Face Geometry | 478 landmarks, 52 blendshapes, pose matrix, canonical metric model | Apache-2.0 | ✅ Yes | **PULL — front end** |
| Google GNM Head v3 | Full parametric head: 253 identity + 383 expression, eyes/teeth/tongue, UDIM | Apache-2.0 | ✅ Yes | **PULL — core prior** |
| Google XR Blocks GNM fitter | MediaPipe→GNM fit, differential bias correction, ridge identity solve (JS) | Ecosystem release; per-sample licence UNVERIFIED | ⚠️ Verify | **PULL algorithm, verify licence** |
| ICT-FaceKit (light) | Full-head template 26,719 v, 100 identity, 53 ARKit expressions | MIT | ✅ Yes | **PULL — expression rig / wrap target** |
| FLAME 2017–2023 | Standard linear head model | MPI non-commercial research | ❌ No | DO NOT PULL |
| FLAME 2023 Open | Same family, open release (Nov 2025) | CC-BY-4.0 + use bans, registration | ✅ Conditional | Fallback only; gated download |
| FLAME texture model | Texture space for FLAME | CC BY-NC-SA 4.0 | ❌ No | DO NOT PULL |
| BFM 2009 / 2017 | PCA face model, basis for many regressors | U. Basel non-commercial agreement | ❌ No (paid licence exists) | DO NOT PULL |
| FaceWarehouse | Expression dataset/model, 150 subjects | UNVERIFIED (by application) | ❓ Unknown | DO NOT PULL until licensed |
| DECA | Single-image FLAME + detail displacement | MPI non-commercial | ❌ No | DO NOT PULL |
| EMOCA v2 | DECA + emotion-aware expression | MPI non-commercial | ❌ No | DO NOT PULL |
| MICA | Metric neutral identity (ArcFace→FLAME) | MPI NC + FLAME NC + InsightFace NC | ❌ No | DO NOT PULL |
| SPECTRE | Video reconstruction, lip-speech loss | Non-commercial (repo text UNVERIFIED; FLAME dep. NC) | ❌ No | DO NOT PULL |
| INFERNO / EMICA | DECA+EMOCA+SPECTRE+MICA combined, current MPI SOTA | Non-commercial research | ❌ No | DO NOT PULL — quality bar only |
| SMIRK | FLAME expression regressor, neural synthesis | Code MIT; FLAME assets control | ⚠️ Only if paired w/ 2023 Open — UNVERIFIED | HOLD |
| 3DDFA_V2 | Fast dense BFM alignment, ONNX | Code MIT; BFM basis academic only | ❌ No (as shipped) | DO NOT PULL |
| NextFace | Geometry + PBR reflectance via differentiable RT | GPL-3.0 code; requires BFM (NC) | ❌ No for this pipeline | DO NOT PULL — texture quality bar |
| HRN | Hierarchical detail reconstruction | Reported Apache-2.0 — UNVERIFIED primary | ❓ Verify | **HOLD — priority licence check** |
| Pixel3DMM | SOTA normals/UV priors → FLAME fit (ICLR 2026) | “Other/NOASSERTION”; FLAME+MICA deps | ❌ No | DO NOT PULL — re-target idea to GNM |
| TokenFace / FlowFace | Transformer FLAME regressors | No verified public release — UNVERIFIED | ❓ | Nothing to pull |
| Pix2NPHM / NPHM | Implicit (SDF) head regression | UNVERIFIED; ecosystem NC-listed | ❓ Likely no | DO NOT PULL without licence pass |
| Face Anything | Feed-forward 4D reconstruction/tracking (2026) | Reported non-commercial — UNVERIFIED | ❓ Likely no | Watch; do not pull yet |
| Sapiens (Meta) | Human depth/normals/pose foundation models | CC-BY-NC-4.0 | ❌ No | DO NOT PULL |
| InsightFace weights | ArcFace identity embeddings | Code MIT; weights NC research | ❌ No (weights) | DO NOT PULL weights |
| eos (code) | C++ 3DMM fitting library | Apache-2.0 code; Surrey model NC | ⚠️ Code only | Reference fitting math only |
| Anny (body) | Differentiable full-body phenotype model | Apache-2.0 code; MPFB2 assets CC0 | ✅ Yes (excl. SMPL-X mode) | **PULL — body side** |
| KeenTools FaceBuilder / KeenFace | Blender photo→head, pin fitting / $15 web head | Proprietary subscription; output owned by user | ✅ With paid licence | Reference only — no purchase w/o owner OK |
| Reallusion Headshot 2/3 | Photo→rigged CC head | Proprietary; $199 / $129 + CC $299 | ✅ With paid licence | Reference only |
| Epic MetaHuman / Mesh-to-MetaHuman / Animator | Scan/photo→production rig; video performance solve (UE 5.6+) | Unreal Engine EULA; free <$1M; Non-Engine Product use incl. other engines | ✅ Under UE terms | Workflow reference + export target only |

*Honesty note: licences marked UNVERIFIED (FaceWarehouse, HRN primary file, Pixel3DMM repo licence, SPECTRE repo file, XR Blocks sample licence, TokenFace/FlowFace/Pix2NPHM releases, Face Anything checkpoint) were not read as primary licence texts in this pass and must be checked before any reliance — in either direction.*
