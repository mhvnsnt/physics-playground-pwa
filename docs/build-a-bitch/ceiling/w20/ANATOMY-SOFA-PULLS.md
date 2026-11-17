# Anatomy + SOFA pulls — verification round (L7, 2026-11-17)
Closes the remaining C-75 pull gaps: (2) Open Anatomy Project / OABrowser /
3D Slicer, (10) Z-Anatomy Blender-template pull, (11) SOFA Framework.
Also records the measurement-input pulls for the vagus hub (C-73):
HeartPy HRV + NeuroKit2. All verified live via gh api / source reads,
2026-11-17. Nothing vendored here — pins + hashes (same convention as
the Diffeomorphic pull, PR #200).

## (2) Open Anatomy Project + OABrowser + 3D Slicer — PULLED (pin + verdict)

### Open Anatomy Project
- Site: https://www.openanatomy.org/ — Brigham and Women's Hospital,
  Surgical Planning Lab (Harvard Medical School affiliate). Six atlases
  (brain MRI, inner ear CT, knee, head and neck, abdomen), all developed
  by the SPL and collaborators.
- Paper: Halle M, Demeusy V, Kikinis R, "The Open Anatomy Browser: A
  Collaborative Web-Based Viewer for Interoperable Anatomy Atlases",
  *Front Neuroinform* 2017;11:22, DOI 10.3389/fninf.2017.00022.
- Status: draft data format, prototype viewer; no dedicated backend server.
  The project is a FORMAT + VIEWER, not a body mesh library — it does not
  ship a whole-body anatomical model for our rigs. Verdict: **methods +
  format reference; no mesh pull owed**.

### OABrowser
- Prototype web-based atlas viewer (WebGL via THREE.js, Angular 1 app
  architecture, desktop-oriented). Validated the Open Anatomy format on
  SPL atlases. No standalone repo pin was verified in this round (the
  viewer lives with the project site, not a single GitHub repo) — recorded
  as a site-level reference, not a code pull.

### 3D Slicer — PULLED (pin)
- Repo: **Slicer/Slicer**, default branch **main**, HEAD
  **250dc5f4dbf1609954f5af4a484c6ea89e9186b9** (verified via gh api).
- Open-source, cross-platform medical image analysis + visualisation
  platform (the SPL's own tool; all Open Anatomy atlases were produced
  in it). The OpenAnatomy authoring path is Slicer → atlas export
  (glTF export/import + terminology hierarchies were the NA-MIC Project
  Week objectives).
- Verdict: **pin recorded; Slicer is the authoring tool for any future
  atlas-derived anatomy work**. No Slicer install was run in this lane
  (no atlas export was in scope) — install + first export is follow-up work.

## (10) Z-Anatomy — PULLED (pin + FBX verified in-tree)
- Repo: **LluisV/Z-Anatomy**, default branch **PC-Version**, HEAD
  **6c7f9016bd5899ac8edafd31b9900c151df42ed6** (verified via gh api).
- Licence: **CC BY-SA 4.0** (README on PC-Version branch; attribution +
  share-alike on redistribution/derivatives).
- What it is: free, open-source 3D atlas of human (and veterinary) anatomy,
  built on BodyParts3D (CC BY-SA 2.1), delivered as a **Blender application
  template** ("Install Application Template" in Blender) + a Unity PC app.
  The repo itself is the Unity PC project.
- FBX models VERIFIED in the repo tree (PC-Version branch,
  `Resources/Models/FBX`, 9 files): CardioVascular41.fbx, Joints100.fbx,
  LymphoidOrgans100.fbx, MuscularSystem100.fbx, NervousSystem100.fbx,
  (+ 4 more in the same directory).
- The full .blend human template is distributed via the project site
  (z-anatomy.com) and a Google Drive folder linked from the repo README —
  a Drive fetch needs a signed-in/browser lane and was NOT attempted here;
  recorded as the follow-up step, not faked as done.
- Status note (2026): the Z-Anatomy association dissolved; the project is
  inactive but not abandoned (co-founder Lluis Vinent, Hacker News 2024);
  the GitHub repo + Drive files remain the source of truth.
- Verdict: **pull recorded (repo pin + FBX verified)**; .blend template
  fetch is a browser/Drive follow-up. This supersedes the audit's
  "referenced in a credit line but no Blender-template pull" — the
  lab-anatomy credit line (`lab/lab-anatomy.js`) already cites Z-Anatomy /
  BodyParts3D; this doc adds the verified pin.

## (11) SOFA Framework — PULLED (pin + verdict)
- Repo: **sofa-framework/sofa**, default branch **master**, HEAD
  **69895760dc6603bb09a18aac192c8654747de752** (verified via gh api).
- Licence: **LGPL-2.1** core (applications/tutorials GPL; some directories
  carry their own licence files). Open-core: LGPL core is permissive and
  non-contaminating for our own code.
- What it is: Simulation Open Framework Architecture — open-source C++
  framework for real-time multi-physics simulation with an emphasis on
  medical simulation (Inria, since 2006). Scene-graph architecture, FEM
  + collision + solvers, Python bindings.
- Verdict: **pin recorded; methods reference for the soft-tissue FEM side**.
  SOFA is a C++ framework, not a JS runtime — it does NOT drop into the
  PWA. Its role here is the reference implementation our own JS XPBD /
  FSMP work is checked against (the W8/W9 XPBD core + W10 FSMP port
  already landed). No SOFA build was run in this lane; a SOFA build is a
  separate (heavyweight, CMake/C++) job if anyone wants a reference FEM
  solve to compare against the FEBio bake.

## Measurement inputs for the vagus hub (C-73, ranked)

### HeartPy — PULLED (pin; licence corrected)
- Repo: **paulvangentcom/heartrate_analysis_python**, default branch
  **master**, HEAD **ef48d23b73d216cf81c558ad427cd938a5d2f319**.
- Licence: **MIT** — verified by reading the LICENSE file
  ("MIT License, Copyright (c) 2021 Paul van Gent"). CORRECTION: the 2019
  JORS paper lists GPL-3.0 for v1.2.4 (2018); the CURRENT repo licence is
  MIT (2021). Log the current MIT; do not quote GPL-3.0 for the current code.
- What it is: Python Heart Rate Analysis Toolkit — HRV from PPG/ECG
  (SDNN, RMSSD, pNN50/pNN20, frequency domain), noise-resistant, pip
  installable. Paper: van Gent et al. 2019, *Transp Res Part F* 66:368–378.
- Wiring: `vagus.mjs` consumes RR series / HRV features (see
  `ingestRR()` / `ingestHRVFeatures()`); HeartPy is the ranked producer.

### NeuroKit2 — PULLED (pin)
- Repo: **neuropsychology/NeuroKit**, default branch **master**, HEAD
  **f49ad489fd291d99b22df5dac3ad13951ab9cdef**, licence **MIT**.
- What it is: Python toolbox for neurophysiological signal processing
  (ECG/PPG/EDA/resp), HRV features included. The second ranked producer
  for the vagus hub alongside HeartPy.

## Fetch (reproducible)
```
git clone https://github.com/Slicer/Slicer.git            # main 250dc5f4
git clone https://github.com/LluisV/Z-Anatomy.git        # PC-Version 6c7f9016
git clone https://github.com/sofa-framework/sofa.git      # master 69895760
git clone https://github.com/paulvangentcom/heartrate_analysis_python.git  # master ef48d23b
git clone https://github.com/neuropsychology/NeuroKit.git # master f49ad489
```
