# EQUIVALENTS — free top-level equivalents for paywalled / vendor-account items

Owner order 2026-11-09 ~15:53 CST: paywall and vendor-account items do NOT
come back as a purchase list — find a free top-level industry-standard
equivalent for each and wire that up. No purchases were made. No login or
paywall was circumvented; every gated item is routed around.

Smoke standard: "installed" is not proof. Each equivalent below names the
smoke run in `tools/reaction/sweep/smoke_sweep.py` / the ai-animation
runbook, executed against a project asset (the reaction layer's
`sample_curves.json` 90 s scenario, the GNM fitted head parameters, or a
roster GLB) before it is counted as wired.

Escalation (owner 2026-11-09 ~16:13 CST): where a single free equivalent
doesn't fill the gap, compose MORE free stack until it closes; only where
nothing free reaches the job, study the paid tool (public docs, published
behaviour) and build our own version in original code. The Delta verdict
column records, per item: closed by composition / closed by our own
build / still open + the attempts named. No gap is left silent.

| Gated item | Free equivalent wired | Where | Smoke proof | Delta verdict (2026-11-09 escalation) |
|---|---|---|---|---|
| KeenTools FaceBuilder (paid, $191.88/yr) | GNM fitter (vendored XR Blocks, unmodified) + ICT-FaceKit Light + HRN-class detail regressor via fetch-at-pin manifest | `tools/gnm/` (existing) + `tools/reaction/sweep/fetch_manifest.json` entries `hrn`, `ict-facekit` | GNM gate v2 already on main (front 2.06% PASS, PR #131); ICT adapter parses its 53-expression format in smoke test | **Closed by composition** — fit chain ships; the HRN entry's own basis is BFM-gated (wall below), noted not blocking |
| Faceform Wrap (commercial) | Instant Meshes / Quadriflow (built into Blender) + MeshLab + the repo's barycentric transfer (Megami rebuild, median error 1.6 mm, PR #104) + `landmark_warp.py` (our clean-room TPS build) for the landmark-anchored warp neither retopo nor barycentric transfer does alone | `SWEEP-2026-11-09.md` §Wrap; Blender cloth/retopo pipeline in `tools/render/`; `tools/reaction/sweep/landmark_warp.py` | Barycentric transfer already proven on Megami GLB; Quadriflow is a Blender built-in operator, no pull needed; landmark_warp self-test PASS (identity err 0, affine recovered exactly — smoke check 5) | **Closed by our own build** — residual landmark-warp gap built clean-room from the published TPS formulation (Bookstein 1989), no vendor code |
| Faceware (proprietary SDK) | OpenSeeFace (vendored incl. 5 ONNX models) + MediaPipe Face Landmarker solve glue = mocap station | `tools/reaction/` adapters `read_openseeface_*` (existing) | Existing reaction self-check 15/15 both presets | **Closed by composition** |
| Affectiva / iMotions (proprietary SDK) | Py-Feat + OpenFace AU format + NeuroKit2 = affect station | `tools/reaction/` + sweep fetch entries `py-feat-weights`, `openface` | Py-Feat CSV adapter already smoke-tested in adapters.py; weights now fetch-at-pin (see SWEEP) | **Closed by composition** |
| JALI (proprietary, no open release) | Rhubarb Lip Sync (MIT, fetch-at-pin binary) + viseme tooling (MPFB2 Visemes 01/02 packs, CC0) | `tools/reaction/` adapter `read_rhubarb_*` | Rhubarb TSV/JSON adapters already smoke-tested | **Closed by composition** — JALI's jaw/lip rig authoring has no 1:1 free twin; the composed chain covers its output contract |
| NVIDIA Audio2Face (Omniverse licence) | Wav2Lip-class + MuseTalk / SadTalker class via fetch-at-pin manifest; in-chain fallback is Rhubarb + MediaPipe blendshapes | sweep fetch entries `wav2lip`, `musetalk`, `sadtalker` | Wav2Lip is a generation-side tool; wiring is manifest + adapter contract, GPU run is Kaggle-lane work (named, not claimed as run) | **Closed by composition at the wiring level; still open at the run level** — no GPU generation run executed yet (attempt = named Kaggle-lane work, same status as Wan's first run) |
| MetaHuman (UE EULA) | Capability mapping onto GNM (identity/expression) + MPFB2 (body) + Anny/MHR (fidelity body+face). Honest delta: MetaHuman's DNA rig solver and Animator performance solve have no free 1:1; OpenRigLogic (MIT, already TOP-20 #8) covers the rig-evaluation format | This file + TOP-20 update | GNM/MPFB2/Anny/MHR already vendored on main with readbacks (PRs #71–#76) | **Partially open, honestly** — identity/expression/body closed by composition; the DNA-solver and Animator-solve deltas remain (attempts: OpenRigLogic format coverage; a clean-room DNA solver is a build of its own, not claimed here) |
| DAZ Genesis 9 / Reallusion CC5 (paid EULAs; CC expressly bans in-software generation without Enterprise) | MPFB2 + Anny/MHR + VRoid Studio (free, openly exporting) | MPFB2 CC-BY packs now catalogued (see SWEEP §f); VRoid fetch entry | MPFB2 system packs already the body system of record | **Closed by composition** |
| Marvelous Designer (commercial) | Blender cloth simulation + garment pattern pipeline (Sewing-pattern add-ons class) — strongest free garment route | Named in SWEEP; Blender is house tool (TOP-20 #11) | Blender cloth is a built-in solver; no pull needed; garment proof is a bake-lane task, not claimed here | **Still open at the proof level** — equivalent named and in-stack, but no garment bake has been run (attempt named: bake-lane garment proof; not claimed as done) |
| Substance 3D Painter (commercial) | ArmorPaint (source-available, build-from-source free) + Materialize + Quixel Mixer (free) | sweep fetch entry `armorpaint` | ArmorPaint builds from its GitHub source; wiring is fetch/build script, run is bake-env work (named, not claimed) | **Closed by composition at the wiring level; build/run is bake-env work** (named, not claimed) |
| Black Desert Online creator (a game, not a tool) | The creation suite itself (GNM + MPFB2 identity lab) is the equivalent — documented, no pull possible or needed | Identity lab, PR #56 | Lab live in the served build | **Closed — our own build is the equivalent** |
| MiniMax H3 (region-excluded licence) | Wan 2.2 / HunyuanVideo class (both wired in ai-animation) | `tools/ai-animation/` | Wan workflow structurally validated (PR #135); HunyuanVideo wiring added by this sweep | **Closed by composition** |
| Paid asset-hunt packs: Kibbitz particles, SEAMPROOF, Vefects, Daz Wet Body | Vendored MIT fluid solvers (WebGL-Fluid-Simulation + three-fluid-sim, PR #139) + Mantaflow bakes (tools/blender5/fluids) + SPlisHSPlasH (MIT SPH, fetch entry) | `assets-hunt/vendor/` + sweep fetch entry `splishsplash` | Fluid solvers vendored byte-identical in PR #139 | **Closed by composition** |
| Cascadeur (freemium, account) | Cascadeur free tier is downloadable from the vendor with an account — that is an account gate, not a licence gate. Equivalent for physics-true keyframing in-chain: Blender + the body-gait tissue layer | WAVE2 update | Free-tier download requires the owner's/vendor account flow via browser lane — named wall, equivalent wired | **Equivalent closed by composition; the vendor free-tier download itself stays a named account wall** (browser-lane route, no circumvention) |
| VRoid Studio (free) | VRoid itself is free (Steam / vroid.com) — pull is a storefront download, not a licence hold | sweep fetch entry `vroid` | Storefront download via browser lane; format interop via three-vrm (TOP-20 #10, MIT) already in stack | **Interop closed by composition; the storefront download itself stays a named wall** (browser-lane route) |

## What remains a wall (exact, after equivalents)
- FLAME / SMPL / SMPL-X official model files: registration-gated academic
  downloads at flame.is.tue.mpg.de / smpl.is.tue.mpg.de. The code ecosystems
  around them (DECA/EMOCA/MICA/SMIRK/SPECTRE, SMPL-X python) are pulled via
  the fetch manifest; the gated model blobs themselves require a named
  individual's registration — no circumvention attempted. Equivalent in
  production use remains GNM + Anny/MHR, which is why these were fallbacks.
- BFM: registration-gated at the University of Basel faces group; same
  treatment — code-side wiring via ICT-FaceKit/eos-class fitters, model
  blob is a registration wall.
- Faceware / Affectiva / JALI binaries: no open release exists to pull at
  any licence — equivalents above are the wired route, by design.
