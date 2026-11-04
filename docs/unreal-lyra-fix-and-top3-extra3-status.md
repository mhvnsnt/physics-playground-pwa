# Unreal + Lyra Fix and Top 3 + Extra 3 — Status

Date: 2026-11-02. Workspace only. NOTHING pushed to GitHub by this task. NO paid/proprietary code, assets, animations, textures, or game binaries copied. "100%" is claimed for NO item below end-to-end — every item is PARTIAL or BLOCKED with a named reason, except the research/mapping/skeleton pieces explicitly marked DONE as research/skeleton.

## Lyra verdict (the fix)

- **Lyra code: PRESENT, twice over.**
  - `mhvnsnt/UnrealEngine` (Epic fork, release branch, ref `5c821831…`): `Samples/Games/Lyra/` contains `Lyra.uproject` (5,695 bytes, LyraGame Runtime + LyraEditor, EngineAssociation empty), `Config/DefaultEngine.ini`, `Source/LyraGame/LyraGame.Build.cs`, Build, Plugins, Platforms, README. It does NOT contain `Content/`, and its own README says content folders are not included in git and must come from the Marketplace via Epic Launcher.
  - `mhvnsnt/Lyra` (standalone public fork, ref `6ad14d62…`): `Lyra.uproject` with `EngineAssociation: "5.3"`, README (Expanse team deathmatch + Convolution control point, Manny and Quinn mannequins, "UE-Only Content - Licensed for Use Only with Unreal Engine-based Products"), and a `Content/` directory with Audio, Characters, Environments, Weapons, UI, Input, Effects, GameplayEffects, System, Tools, Legal, Localization, `B_LyraGameInstance.uasset`, `B_LyraGameMode.uasset`.
- **So: Lyra Content is ABSENT in the engine-fork sample copy, PRESENT in `mhvnsnt/Lyra` (UE 5.3).** The fix is to point the Unreal lane at `mhvnsnt/Lyra`, not to download Content into the engine sample. The Legendary CLI route (open source, own Epic account only, downloads only owned/claimed content) is now the fallback, not the only route. Third-party Lyra mirrors (e.g. Bulkhead) are excluded — their own notes say content is not included.
- **Licence consequence:** Lyra Content is UE-Only. It stays in Unreal products only, NEVER copied into the Physique Lab PWA/web lab. The PWA in this task uses Western Heart GLBs, not Lyra assets.
- **Version consequence (Jay's decision, not made here):** `mhvnsnt/Lyra` is UE 5.3; the engine fork's release branch is the current release (5.8 in the parent plan). Either use Lyra as-is on UE 5.3, or upgrade it to 5.8 (Epic upgrade path, NOT attempted here). Do not mix 5.3 Lyra Content with a 5.8 engine and call it working.
- **Editor runnable on this Linux VM: NO.** No Unreal Editor build exists here; a Linux source build needs Setup.sh (18+ GiB binaries) + GenerateProjectFiles + native compile, possible on disk (147 GB free) but tight on RAM (7.7 GB) and NOT attempted. No Lyra project has been opened in any Editor in this task. Aura 1.2.4 is a separate blocker (Windows/macOS only, no Linux installer).
- **Why Jay had trouble from his phone:** Lyra is a UE sample project, not a phone app, and its Content is not a standalone phone download. That is now explained, not just noted.
- **Direct anonymous git clone of the engine fork FAILS** (`could not read Username`) because the fork is Epic-restricted/private — reachable via the GitHub App, not anonymously. That failure is NOT evidence the fork does not exist.

## Top 3

### 1. Unreal + Lyra pattern — PARTIAL (prep only)
- DONE: fork verified, Lyra code/Content locations verified (above), [lyra-linux-fix.md](sandbox://workspace/lyra-linux-fix.md) with exact Legendary steps + fallback + Jay blocker, Lyra-pattern game shape in [lyra-pattern/](sandbox://workspace/lyra-pattern/) (`PhysiqueLab.uproject` skeleton with Lyra-pattern plugin list, `Config/DefaultEngine.ini` skeleton, `Source/PhysiqueLabGame/` layout note, `IK-Retarget-Map.md`, empty `Content/` on purpose), retarget data referenced (`finish-everything/unreal/ik-retarget-map.json`, PREP ONLY; `pullin-1to6/wh-canonical-map.json`, WH-Canonical-22).
- BLOCKED: Lyra Content into the engine sample (moot if `mhvnsnt/Lyra` is used — see version decision), Editor build/run, IK Rig/IK Retargeter assets created in-editor, Chaos test, Aura install. No `.uproject` in this task is a built project; `lyra-pattern/PhysiqueLab.uproject` is a skeleton only.
- Landing list: `docs/lyra-linux-fix.md`, `docs/lyra-pattern/PhysiqueLab.uproject`, `docs/lyra-pattern/Config/DefaultEngine.ini`, `docs/lyra-pattern/README.md`, `docs/lyra-pattern/IK-Retarget-Map.md` (docs/prep only; do NOT land Lyra Content, Lyra maps/weapons/characters, or any engine file).

### 2. Blender ecosystem — PARTIAL (Blender verified, Rigify unfitted, Wiggle 2 blocked, MPFB not run)
- DONE: Blender 5.2.0 LTS verified live (build 2026-07-14, hash fbe6228777e7). Full report: [blender-top3-run.md](sandbox://workspace/blender-top3-run.md).
- PARTIAL — Rigify: 159-bone metarig → 706-bone generated rig works in 5.2, but UNFITTED (1.98 m rig vs 1.317 m mesh) and automatic weights are wrong (160 groups created, only 16 non-empty; finger bones e.g. DEF-thumb.03.L weighting 270+ verts).
- BLOCKED — Wiggle 2 swing: recipe values set exactly (stiffness 800→60, damping 3.0→0.4 root→tip), but tip motion vs rigid control is 0.0 m in 5.2 headless — 70 KeyError traces abort the add-on's list build, then a manual list build throws a NaN-matrix TypeError every frame. NO swing faked. Fallback documented, untested: Blender 4.x (not installed here) or the 5.2 GUI.
- PARTIAL — Exports: FBX 6.1 MB (re-imports bloated: 38,976 tris / 1,052 bones — do NOT ship), GLB 249 KB (re-imports clean: 1,218 tris / 706 bones, plus a stray 42-vert Icosphere). Both carry the unfitted weights, experimental only. Source GoldenThumbs mesh: 623 verts / 609 faces (= 1,218 tris), 0 bones originally.
- NOT RUN — MPFB: the 268 MB zip is system assets only (517 skin/eye files, no add-on code). No MPFB character was generated, and none is claimed.
- Next steps (not done): fit metarig to mesh + redo weights, test Wiggle 2 in Blender 4.x until the tip actually moves, diagnose the FBX 32× tri bloat, install a version-checked MPFB add-on.
- Landing list: `docs/blender-top3-run.md` only for now. The `.blend`/`.fbx`/`.glb` in `blender-top3-work/` are EXPERIMENTAL (bad weights, unfitted) — do NOT land them as finished models; land only if the parent explicitly wants the experimental files marked as such.

### 3. Physique Lab PWA — PARTIAL (merged lab built + Node-tested, NOT rendered, bone jiggle NOT wired)
- DONE: [physique-lab-top3-lab.html](sandbox://workspace/physique-lab-top3-lab.html) + [pwa-top3-core.js](sandbox://workspace/pwa-top3-core.js) + [pwa-top3.test.js](sandbox://workspace/pwa-top3.test.js) + [pwa-top3-run.md](sandbox://workspace/pwa-top3-run.md). One page: (a) Western Heart GLB by repo path, default Chatur, all 8 characters as buttons, GLTFLoader + OrbitControls, local-GLB fallback, WH-Canonical-22 rig check (15 required bones, `mixamorig:` stripped); (b) lab-touch gestures to 3 headless jiggle chains (tap = poke, double-tap 320 ms = poke all, press-hold = grab, swipe = next chain — deviation noted: original swipe meant next/prev lab, here it cycles chains on one page; drag/pinch/pan stay with OrbitControls); (c) funnel/rod phone controls at repo defaults (bounce −0.4, stiffness 0.15, damping 0.85, aperture readout); (d) video viewer ported from `finish-everything/video-viewer/video-viewer-lab.html` (local file only, `requestVideoFrameCallback`, physics-notes/1 export, pose tracking NOT DONE); (e) save/load schema `physique-lab.top3-save/1` v1 (localStorage + JSON download, invalid files rejected); (f) 5-visual-tests skeleton (pendulum, bounce, stretch 120%, contact, multi-frequency; tolerances freq ±20%, amplitude ±25%, settle ±30%; hard fails NaN/explosion, oscillation >5 s, clipping, volume loss).
- Evidence: `node --check` passes on core, test file, and both extracted inline page scripts; `node pwa-top3.test.js` ALL PASS (pendulum f=2.013 Hz, amp=0.956, settle=1.77 s; multi-frequency fA=0.38 Hz, fB=0.78 Hz, phase 38.7°; save round-trip; under-damped pendulum correctly hard-fails >5 s). Upstream tests re-run and pass (lab-touch, funnel-rod-sim, wh-canonical-map, clock-needs). Two real bugs found and fixed (peak-finder doubling frequency, first pendulum draft failing its own hard fail).
- CORRECTED in this task: the exact Chatur path was unconfirmed by the PWA worker (`examples/chatur/chatur.glb` guess). Verified directly from the repo: `examples/chatur/Chatur.glb`, 2,361,776 bytes, capital C. The page's pre-filled path and warning were fixed to that exact path.
- NOT DONE: GLB bone jiggle (gestures drive headless chains only), rendered scene test (no browser/phone/headset on this VM — Node PASS ≠ rendered PASS, page banner says so), pose tracking, life-sim clock-needs merge (deliberately left to the extra-3 lane). Serving-path decision owed at landing: model paths are repo-root-relative `examples/...` (prefix `../` if served from `/lab/`), and CDN three@0.160.0 vs repo `vendor/three/` must be decided.
- Landing list (local-first until phone-tested): `lab/top3-lab.html`, `lab/top3-core.js`, `tests/top3.test.js`, `docs/pwa-top3-run.md` — land only after a phone load test confirms the serving path.

## Extra 3

### A. Mixamo animation library — DONE (list/map/checklist) / BLOCKED (real clips)
- DONE: [extra3/A-mixamo-clip-types.md](sandbox://workspace/extra3/A-mixamo-clip-types.md) + [extra3/A-mixamo-map.json](sandbox://workspace/extra3/A-mixamo-map.json) — 27 clip TYPES in priority order: 10 P0 life-sim (idle standing/sitting, walk, sit-down/stand-up, sit/standing talk, eat, sleep lie-down/idle), 7 P1 social/dance (wave, hug, social dance, idle groove, laugh, nod/shake, point), 10 P2 work/play — each mapped to the 21 canonical bone jobs. Map facts from source files: Mixamo `Spine` + `Spine1` → `spine`, `Spine2` → `chest`; finger bones follow their Hand job; `Root` is not one of the 21 jobs; Mixamo T-pose rest needs world-space delta conversion, not local-rotation copying.
- BLOCKED (Jay's step): downloading any clip. If Mixamo requires Adobe ID sign-in, Jay signs in with his own account — not done, bypassed, or tested here. No Mixamo price, licence, or download button was verified. No paid clips.
- Landing list: `docs/extra3/A-mixamo-clip-types.md`, `docs/extra3/A-mixamo-map.json`.

### B. Yarn Spinner dialogue + Smart Objects life-sim — DONE (skeleton + tests) / PARTIAL (real runtimes)
- DONE: [extra3/B-dialogue.yarn](sandbox://workspace/extra3/B-dialogue.yarn) (Start → Talk / EatTogether / RestTogether → End, Yarn ONLY, no Ink), [extra3/B-dialogue-runner.js](sandbox://workspace/extra3/B-dialogue-runner.js) (documented subset only: lines, options, `<<set>>`, `<<jump>>`, `<<if>>/<<else>>/<<endif>>` — explicitly NOT a full Yarn Spinner), [extra3/B-smart-object-chair.js](sandbox://workspace/extra3/B-smart-object-chair.js) (chair: find → claim → sit → release, release in `finally` so it always happens on failure), [extra3/B-life-sim-wiring.md](sandbox://workspace/extra3/B-life-sim-wiring.md), tests [extra3/B-dialogue-chair.test.mjs](sandbox://workspace/extra3/B-dialogue-chair.test.mjs) ALL PASS (Yarn subset, host needs mapping, chair claim/release incl. release-on-failure). Wired to `finish-everything/life-sim/clock-needs.js`: needs change only via `restore()` (0–100 clamp in one place), dialogue variables reach needs only through a host mapping.
- PARTIAL: sit restore values are skeleton values (eat hunger +20, rest energy +15, talk social +15, play fun +15), NOT measured results. Not done: real Yarn Spinner runtime/plugin, Unreal Smart Object subsystem, save/load (chairs in-memory only), bed/desk/TV-seat objects.
- Landing list: `local/life-sim/` (Yarn script + runner stub + chair + wiring doc + test), marked SKELETON, not a runtime.

### C. MediaPipe Pose/Face + VRM — DONE (mapping + skeleton + tests) / BLOCKED (live capture)
- DONE: [extra3/C-mediapipe-vrm-mapping.md](sandbox://workspace/extra3/C-mediapipe-vrm-mapping.md) + [extra3/C-mediapipe-skeleton.js](sandbox://workspace/extra3/C-mediapipe-skeleton.js) + [extra3/C-mediapipe.test.mjs](sandbox://workspace/extra3/C-mediapipe.test.mjs) ALL PASS (21 pose jobs + unit dirs + Y-up flip + low-confidence flag, 52 sliders + clipping/deadzone/cap/smoothing, VRM spring → jiggle starting values + clamps). On-device only: MediaPipe Pose + Face Landmarker via WASM, no cloud, no face upload, no third-party face service, no recognition/identity, no face template stored. 33 pose landmarks → all 21 bone jobs as segment directions (lengths are normalised units, NOT metres). 52 blendshapes → ARKit-52 sliders 1:1 by name (per-key clipping 0–1, blink/tongue deadzones, jaw/mouth caps, smoothing). VRM spring bones → jiggle chains (breast, butt, thigh, belly, hair, tail, ears) as STARTING values only, to be measured (bounce frequency, damping, overshoot, settle ±5%).
- Bugs fixed in that run, not hidden: double-release returned false on an already-free chair; first face list had 53 keys by adding `_neutral` — verified MediaPipe/ARKit output is exactly 52 with no neutral entry (neutral = all scores near 0), so it was removed.
- BLOCKED: no `.task` model bundled or downloaded, no camera opened, no live capture. Later host steps: camera permission, user-fetched MediaPipe `.task` files, live host wiring, joint-rotation retarget from pose directions, per-model/per-chain tuning measurements.
- Landing list: `local/mediapipe/` (mapping doc + skeleton + test), marked SKELETON, no model files.

## What is NOT 100%, in one paragraph

No item above is wired 100% end-to-end. The closest to done are the research/mapping/skeleton pieces (Lyra locations, Mixamo map, Yarn/chair skeleton, MediaPipe/VRM mapping, PWA merged lab in Node). The hard blockers are all the same kind — things, not knowledge: an Editor that has not run here, Lyra Content version decision (5.3 standalone repo vs 5.8 engine fork), Wiggle 2 not swinging in Blender 5.2, a Rigify rig that is unfitted with wrong weights, MPFB not installed, real Mixamo clips not downloaded (Adobe ID is Jay's), real Yarn/MediaPipe runtimes not installed, and a rendered phone/headset test that has never happened. Anything that claims otherwise from this run is overclaiming.

## Full landing list for the parent (workspace → proposed repo path, no push by this task)

- `~/workspace/lyra-linux-fix.md` → `docs/lyra-linux-fix.md`
- `~/workspace/lyra-pattern/PhysiqueLab.uproject` → `docs/lyra-pattern/PhysiqueLab.uproject`
- `~/workspace/lyra-pattern/Config/DefaultEngine.ini` → `docs/lyra-pattern/Config/DefaultEngine.ini`
- `~/workspace/lyra-pattern/README.md` → `docs/lyra-pattern/README.md`
- `~/workspace/lyra-pattern/IK-Retarget-Map.md` → `docs/lyra-pattern/IK-Retarget-Map.md`
- `~/workspace/blender-top3-run.md` → `docs/blender-top3-run.md` (experimental .blend/.fbx/.glb in `blender-top3-work/` NOT recommended for landing as finished models)
- `~/workspace/physique-lab-top3-lab.html` → `lab/top3-lab.html` (after phone serving-path test)
- `~/workspace/pwa-top3-core.js` → `lab/top3-core.js`
- `~/workspace/pwa-top3.test.js` → `tests/top3.test.js`
- `~/workspace/pwa-top3-run.md` → `docs/pwa-top3-run.md`
- `~/workspace/extra3/A-mixamo-clip-types.md` → `docs/extra3/A-mixamo-clip-types.md`
- `~/workspace/extra3/A-mixamo-map.json` → `docs/extra3/A-mixamo-map.json`
- `~/workspace/extra3/B-dialogue.yarn` + `B-dialogue-runner.js` + `B-smart-object-chair.js` + `B-life-sim-wiring.md` + `B-dialogue-chair.test.mjs` → `local/life-sim/` (SKELETON)
- `~/workspace/extra3/C-mediapipe-vrm-mapping.md` + `C-mediapipe-skeleton.js` + `C-mediapipe.test.mjs` → `local/mediapipe/` (SKELETON)
- `~/workspace/unreal-lyra-fix-and-top3-extra3-status.md` → `docs/unreal-lyra-fix-and-top3-extra3-status.md`

## Next steps for Jay, in order

1. Decide Lyra version: use `mhvnsnt/Lyra` as-is on UE 5.3, or upgrade it to 5.8.
2. Confirm a Windows machine (or accept a Linux source build attempt, RAM-tight) for the Unreal Editor + Aura lane; Aura has no Linux installer.
3. Fit the Rigify metarig to the GoldenThumbs mesh + redo weights; test Wiggle 2 in Blender 4.x until the tip actually moves; install a version-checked MPFB add-on.
4. Phone load test of the merged PWA lab with `examples/chatur/Chatur.glb` (exact path now verified), then land it.
5. Sign into Mixamo (Adobe ID, own account) and download P0 clips one at a time, then run the retarget checklist per clip on a real model.
6. Camera permission + user-fetched MediaPipe `.task` files for a live capture test; swap the Yarn stub for the real Yarn Spinner runtime when the dialogue lane moves to Unreal.
