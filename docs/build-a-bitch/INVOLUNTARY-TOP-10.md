# INVOLUNTARY-TOP-10 — the involuntary-reaction component stack

Owner order 2026-11-08: "Pull in more parts that will help us build that
involuntary factor that are industry standard like 10 things and wire them
up fully."

The involuntary factor is the game's core system (owner, same night: the
involuntary layer is "the core of our game"). This document is the ranked
top 10 industry-standard components for building it — the "losing control"
layer: independent eye drift, vergence loss, eye roll-back, lid flutter,
pupil response, skin flush, breathing/heart-rate driven motion, muscle
tension, involuntary facial micro-movement — each licence-verified from
primary texts, vendored or pinned under `vendor/<name>/`, and wired into
the integration layer at `tools/reaction/` (see its README for the wiring
map and self-check).

**Method.** Candidates were ranked by industry standing × licence
cleanliness × usefulness to involuntary reactions specifically.
Dependency trees were checked, not just top-level licences: a component
whose weights or required models trace to non-commercial/research-only
terms fails the chain even when its code is MIT. Banned anywhere in the
chain (project hard rule): FLAME, SMPL/SMPL-X, BFM, DECA, EMOCA, MICA,
SMIRK, SPECTRE, Pixel3DMM. GPL components are documented and skipped, not
silently vendored. Non-commercial/research-only = documented-not-pulled.
Nothing below is a faked pull: every "vendored" entry is byte-identical
to its pinned upstream (per-file sha256 in its VENDOR.md, or a
hash-verified distribution pin), and every gap is labelled a gap.

**Already in the stack (not re-pulled):** MediaPipe Face Landmarker +
Iris (vendor/mediapipe-tasks-vision), Google GNM Head v3 and the XR
Blocks GNM fitter (vendor/xrblocks-gnm), ICT-FaceKit FACS definitions
(vendor/ict-facekit), NAVER Anny + Meta MHR bodies (vendor/anny,
vendor/mhr). The ten below are the involuntary-specific additions; they
compose with — never duplicate — that base.

**Physiology parameters** come from the project's research report
(`research/` annex; deep-research run
involuntary-arousal-physiology-20261109-0453): pupil +~20% progressive
dilation (cap), blink rate FALLS during arousal, orgasm face AU42/AU43 +
AU4 + AU26 (Fernández-Dols 2011), sex flush in 50–75% of women with the
documented spread order, HR 110–180 bpm at orgasm, respiration >40/min,
contractions ~0.8 s intervals (3–15), oxytocin peak at orgasm, prolactin
orgasm-dependent +60 min. Two evidence flags are carried everywhere in
this stack: **eye-rolling has NO clinical evidence base** (folklore /
ahegao — implemented only as a labelled stylistic preset, never as
physiology), and the **plasma "endorphin flood" is unsupported** (Exton
1999 — no endorphin term exists in the model). Design rule from the same
report: female genital–subjective arousal concordance is r≈0.26 —
**physical signs are never coded as indicating desire or consent.**

---

## The 10

### 1. NeuroKit2 — physiology signal engine
- **Does for the system:** simulates and analyses the body's signals —
  ECG, respiration, EDA — that drive breath/chest motion, flush timing
  and arousal gain. The waveform source of truth at bake/validation.
- **Industry standing:** the standard open neurophysiological signal
  toolkit in research (Université/Makowski lab; used across
  psychophysiology literature).
- **Licence:** MIT (primary text vendored). Clean.
- **Status: VENDORED + WIRED.** Whole package (314 files) at
  vendor/neurokit2, wheel-hash verified
  (neurokit2-0.3.0, sha256 05cfa7cb…27b0). Live proof: vendored copy
  simulated 120 bpm ECG (19 R-peaks) + RSP + EDA.
- **Wiring point:** tools/reaction `neurokit_waveform_check` +
  physiology.py parameter validation.

### 2. Py-Feat — FACS action-unit analysis (code only)
- **Does:** the reference AU analysis stack for reference-video bakes;
  its AU CSV format is the pipeline's AU input contract.
- **Industry standing:** the standard open FACS toolkit in affective
  science (Cosan Lab); the usual OpenFace successor in current papers.
- **Licence:** code MIT with commercial use explicit (primary texts
  vendored, incl. its own LICENSES/ audits). **Weights fail the chain:**
  Detectorv2 designated noncommercial research (ConvNeXt-V2 backbone
  CC BY-NC 4.0; Gaze360 + ETH-XGaze training restrictions; img2pose
  CC BY-NC 4.0 distillation); v1 fitted AU parameters carry unresolved
  redistribution terms. Excluded subpackages: img2pose code (NC),
  internal L2CS copy, identity_detectors (recognition is not in this
  system), tests/evaluation.
- **Status: VENDORED (code, 64 files) + FORMAT-WIRED; weights
  documented-not-pulled.** vendor/py-feat.
- **Wiring point:** tools/reaction/adapters.py `read_pyfeat_csv`
  (AU → ARKit vocabulary). In-chain live AU estimation runs on
  MediaPipe blendshapes → the same AU definitions (ICT-FaceKit).

### 3. OpenSeeFace — real-time face + eye tracking
- **Does:** the tracking front-end for eye behaviour: per-eye openness,
  gaze vectors, head pose, live or offline.
- **Industry standing:** the de-facto open tracker of the VTuber/live2d
  ecosystem; the standard open alternative to proprietary webcam
  tracking.
- **Licence:** BSD-2 for code AND models (README states it verbatim;
  primary texts vendored incl. Licenses/).
- **Status: VENDORED + WIRED** (26 files incl. 5 ONNX models, 21.3 MB)
  at vendor/openseeface; unused landmark-model variants recorded
  fetch-at-pin.
- **Wiring point:** adapters parse BOTH real output formats — binary
  UDP packet (struct layout from its vendored source) and CSV log.

### 4. L2CS-Net — appearance-based gaze estimation (code only)
- **Does:** gaze-direction estimation reference + the yaw/pitch output
  contract the pipeline consumes.
- **Industry standing:** a standard cited gaze-estimation model
  (Gaze360/MPIIGaze benchmark family).
- **Licence:** code MIT (vendored). **Weights NOT pulled:** reference
  checkpoint is Gaze360-trained, and Gaze360's licence excludes
  commercial models; MPIIGaze path is research-only.
- **Status: VENDORED (code, 10 files) + FORMAT-WIRED; weights
  documented-not-pulled (dataset provenance).** vendor/l2cs-net.
- **Wiring point:** adapters `read_l2cs_csv`. In-chain gaze measurement:
  MediaPipe iris + OpenSeeFace gaze model (BSD-2).

### 5. pymovements — gaze event detection
- **Does:** fixation/saccade/blink event detection over gaze series —
  the measured event statistics that calibrate the procedural
  saccade/blink drivers (rates, durations, main-sequence behaviour).
- **Industry standing:** the current standard open eye-tracking
  analysis library (successor to the PyGaze analysis tradition).
- **Licence:** MIT (vendored). Clean.
- **Status: VENDORED + FORMAT-WIRED** (139 files, wheel-hash verified)
  at vendor/pymovements. All modules parse; live import needs its
  polars dependency set in the bake env (recorded, not hidden).
- **Wiring point:** adapters `read_pymovements_events`.

### 6. HeartPy — heart-rate / HRV analysis
- **Does:** BPM/HRV extraction from ECG; HR → arousal gain via
  heart-rate reserve.
- **Industry standing:** the standard open Python HR-analysis toolkit
  (van Gent; the `heartpy` reference implementation used across PPG/ECG
  studies).
- **Licence:** MIT (vendored). Clean.
- **Status: VENDORED + WIRED** (12 files) at vendor/heartpy. Live
  cross-proof: HeartPy read the vendored NeuroKit2's simulated 120 bpm
  ECG as **120.1 bpm**.
- **Wiring point:** adapters `hr_to_arousal` + HR series reader.

### 7. MuJoCo — physics dynamics engine
- **Does:** dynamics verification for secondary motion: breath-driven
  chest motion, soft-tissue lag, tremor — numbers checked in a real
  solver before being baked into spring chains.
- **Industry standing:** the industry/research standard rigid+soft
  dynamics engine (DeepMind; robotics and biomechanics default).
- **Licence:** Apache-2.0 (vendored). Clean.
- **Status: PULLED (pinned binary) + SCENE-WIRED.** Compiled engine —
  pinned by exact distribution + hash (mujoco==4.0.0 wheel sha256
  693a48af…0a8d), no source copy, per the stack's slim-pull pattern for
  compiled tools. vendor/mujoco.
- **Wiring point:** tools/reaction/chest_dynamics.mjcf (gravity
  −9.81 m/s²; breath servo ← `inv_chestRise`, tremor motor ←
  `inv_tremor`). Stepping the scene is bake work; not claimed here.

### 8. OpenSim — musculoskeletal modelling
- **Does:** muscle-activation solutions that bias the tension channels
  (which muscles, how hard, in what order).
- **Industry standing:** THE standard open musculoskeletal simulation
  platform (Stanford SimTK; the biomechanics field's reference tool).
- **Licence:** Apache-2.0 (vendored). Clean.
- **Status: PULLED (pinned binary) + FORMAT-WIRED** (opensim==4.6,
  reference wheel sha256 bc7664c5…f07b2 recorded). vendor/opensim.
- **Wiring point:** adapters `read_opensim_activations` →
  `inv_tensionGlobal` offsets (bias only). Full solves are bake work;
  none claimed.

### 9. Rhubarb Lip Sync — audio → mouth shapes
- **Does:** timed mouth-shape cues (A–H/X) from an audio take, so
  involuntary vocalisation (gasps, cries, speech collapse) gets timed
  mouth motion in the same channel vocabulary.
- **Industry standing:** the standard open lip-sync tool of indie
  animation/games (Daniel S. Wolf).
- **Licence:** MIT, and its own LICENSE.md audits every dependency as
  MIT/BSD-like and assigns output to the user (vendored in full).
- **Status: LICENCE VENDORED + FORMAT-WIRED; binary fetch-at-pin**
  (compiled C++ tool; releases at pinned commit
  9b9573cd…). vendor/rhubarb.
- **Wiring point:** adapters `read_rhubarb_tsv` + `read_rhubarb_json`.

### 10. CREPE — monophonic pitch tracking
- **Does:** f0 contours of reference audio: rising pitch / voicing
  breaks are the audio-side trace of breath-control loss.
- **Industry standing:** the standard open pitch tracker (MARL, NYU;
  the reference CREPE model family).
- **Licence:** MIT (vendored). Clean. Model .h5 files (~110 MB) live in
  the git repo, not the sdist — fetch-at-pin is a SIZE decision, not a
  licence block.
- **Status: VENDORED (code, 7 files) + FORMAT-WIRED; models
  fetch-at-pin.** vendor/crepe.
- **Wiring point:** adapters `read_crepe_f0_csv` (confidence > 0.5
  gate) → `inv_vocalPitchHz` / `inv_voicing`.

---

## Documented-not-pulled shortlist (industry standards that fail this chain)

| Candidate | Exact licence blocker (primary text) |
|---|---|
| **OpenFace** (CMU) | Its licence grants use to "ACADEMIC OR NON-PROFIT ORGANIZATION" for "NONCOMMERCIAL RESEARCH USE ONLY", and CMU owns derivatives. Fails on both prongs despite being the historical FACS standard — Py-Feat (#2) is its in-chain successor. |
| **InsightFace models** | README verbatim: code is MIT but ALL models are "for non-commercial research purposes only". (Also recognition, not reaction — out of scope regardless.) |
| **NVIDIA Audio2Face** | Proprietary Omniverse licence; free tier caps commercial content creation at ≤2 users per entity and runtime distribution needs a paid subscription. |
| **JALI** | Proprietary (JALI Research Inc.); no open release exists to pull. |
| **Faceware** | Proprietary commercial SDK; no open licence. |
| **Affectiva / iMotions** | Proprietary SDK; no open licence. |
| **WebGazer.js** | GPL (LICENSE is the GNU GPL text) — copyleft; documented and skipped per the chain's GPL rule, not silently vendored. |
| **Pupil Labs Pupil** | LGPL-3.0 via its API — copyleft; isolated/not pulled per the same rule. |
| **openSMILE** (audEERING) | Custom audEERING licence; commercial use runs through audEERING. |
| **Wav2Lip** | Released for personal/research/non-commercial use only; trained on LRS2 (itself restricted). |

Also excluded by the project hard ban, wherever they appear as
dependencies (checked for every candidate above): FLAME, SMPL/SMPL-X,
BFM, DECA, EMOCA, MICA, SMIRK, SPECTRE, Pixel3DMM — e.g. they are why no
3DMM-based expression tracker appears on this list even where popular.

## Honest limits

- Two components are code-only because their WEIGHTS fail provenance
  (Py-Feat, L2CS-Net). The chain's live perception therefore runs on
  the already-vendored MediaPipe + OpenSeeFace (BSD-2 models) path.
- MuJoCo/OpenSim are pinned binaries, not source copies — the stack's
  standing slim-pull treatment for compiled engines. Their scenes /
  adapters are wired; solver runs are bake work and are not claimed.
- pymovements' live import needs polars in the bake environment
  (parse-proven; import recorded as bake-env work).
- The pipeline's parameters are research-bounded, not invented: where
  the literature is thin (e.g. flush kinetics timing), physiology.py
  says so in its evidence grades, and the two folklore items
  (eye-rolling, endorphin flood) are excluded or fenced into the
  labelled stylistic preset.
