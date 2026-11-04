# Teardown Top 3 — What 1–3 Legal Systems Can Actually Cover

Date: 2026-11-02. Source of gaps: `~/workspace/gap-to-100-audit.md` (71 audit rows).
Status: RESEARCH ONLY. Nothing here is wired, run, or landed. Nothing was copied.

## The 3 systems, one line each

1. **Unreal Engine 5.8 + Lyra starter game (Epic, free sample)** — the game-project shape, the character/retarget pipeline, Chaos physics, and the life-sim brain (Mass + StateTree + Smart Objects).
2. **Blender ecosystem (MPFB, Rigify, Wiggle 2, Diffeomorphic, Blender Studio bases)** — the character factory: make a character from sliders, rig it, give it jiggle chains and morphs, export it twice (FBX for Unreal, GLB for phone).
3. **Physique Lab itself + Three.js / Rapier / VRM (open web stack, already in the repo)** — the phone lab: gesture, jiggle/softbody/ragdoll/funnel labs, bone map, VRM spring bones, video viewer, save/load, and tests.

## Teardown rules — read this first

- **Teardown = study, then re-implement our own code.** Study public docs, public sample code, and public behaviour. Never copy paid or proprietary game code, assets, animations, textures, or meshes into Physique Lab.
- **Lyra is a sample, not Jay's game.** Use its project shape (`.uproject`, Game Feature plugins, Experience definitions, pawn/character setup) as the pattern for a new, empty Physique Lab game project. Do not ship Lyra's shooter maps, weapons, or characters as Jay's game.
- **Blender tools are the factory, not the models.** MPFB / Blender Studio bases are CC0. A SmutBase creator's model is never replaced by claiming an MPFB build *is* that model — an MPFB build is an own-build *alternative*, and must be labelled as such.
- **Status words, used exactly:**
  - **COVERED** — the missing piece can be re-implemented from one of the 3 systems' public docs/sample behaviour, with no purchase, no sign-in, and no outside person needed. (It still has to be built and tested — COVERED does not mean DONE.)
  - **PARTIAL** — the 3 systems cover part of the gap, and something else is still needed: a download, a sign-in, Jay's phone/headset test, Jay's per-character confirmation, or a separate free tool (named in the row).
  - **NOT COVERED** — no teardown fills this. It needs Jay, a sign-in, a real file download, a Windows machine, a real test, a permission document, or a paid item — none of which a teardown can conjure.

## Count (71 audit rows, one status each)

- **COVERED: 16**
- **PARTIAL: 27**
- **NOT COVERED: 28**
- Total: 71. So the honest headline is: **the 3 teardowns cover or partly cover 43 of 71 gaps, and 28 gaps are untouched by any teardown.** The 28 are mostly *files and people*, not *knowledge*: real model downloads, sign-ins, a Windows machine, phone/headset tests, and permissions.

## System 1 — Unreal 5.8 + Lyra: what to take, and what NOT to take

Take (re-implement as our own project):
- **Project shape:** a new `.uproject` + `Config/` + `Source/<Game>/` + `Content/` layout, following Lyra's modular pattern — Game Feature plugins (`Plugins/GameFeatures/`), Experience definitions that load game modes/maps through data, not hard-coded rules, and a Game Instance / Asset Manager startup flow. Lyra's public structure shows `Source/LyraGame/System/LyraGameInstance.h`, `LyraAssetManager.h`, `GameModes/LyraGameMode.h`, `GameModes/LyraExperienceManagerComponent.h`, `GameFeatures/LyraGameFeaturePolicy.h`.
- **Character + retarget:** Epic's Manny/Quinn as the canonical target; IK Retargeter + IK Rig, one retarget per *rig type* (Rigify, Genesis, Mixamo, VRM), not per model. Blender's free "Send to Unreal / UE to Rigify" workflow is the bridge from System 2.
- **Animation:** Lyra's animation blueprint / montage pattern (state machine + montages + motion warping for alignment) applied to our own clips. The clips themselves come from Western Heart (already in the repo) and Mixamo (free, separate download) — never from Lyra's shooter animations as if they were Jay's.
- **Physics:** Unreal Chaos as the *reference* solver for the Unreal lane. It is not the same solver as the PWA Verlet rope, so a profile only "locks" when the same impulse matches within ±20% frequency / ±25% amplitude / ±30% settle in both engines (the audit's own tolerance).
- **Life-sim brain:** built-in, free Unreal plugins — Mass (crowd/entity fragments + processors), StateTree (the decision tree: clock → need → pick activity → move → use), Smart Objects (slots on chairs/beds/stages: find → claim → use → release, always releasing on failure paths), World Partition + Level Instances + PCG for the town/houses layout. Mass is only worth it for many agents; for a handful of characters, StateTree + Smart Objects alone is the simpler, correct pattern.
- **World + packaging:** World Partition levels, plus the documented Android pipeline (Android NDK via Setup) and Windows packaging — as patterns, not as a built package yet.
- **Input/UI pattern:** Lyra's Enhanced Input mapping contexts and CommonUI widget pattern, re-implemented for tap/rotate-style controls on the Unreal side (the phone PWA keeps its own gesture layer in System 3).

Do NOT take: Lyra's shooter content (ShooterCore maps, weapons, bots, UI art), City Sample content, any Epic Marketplace paid content, or SchwarzerblitzEngine (Windows-only, DirectX `.x` meshes, non-redistributable assets — study only, already excluded in the audit).

## System 2 — Blender ecosystem: what to take, and what NOT to take

Take (all free/open, already local or freely downloadable):
- **MPFB (MakeHuman Plugin for Blender, CC0 core):** one-click humanoid mesh, parametric body sliders, automatic rigging with Rigify choice, IK + FK, asset library for clothes/body parts/materials. Fixed 13,380-vertex topology. This is the factory for every own-build character: rapper builds, body-type presets (slim-thick, bimbo/exaggerated, BBW, "thick in all the right places" under Jay's own names), tall/Amazonian builds, anthro variants (ears/tail chains on the MPFB base), and the Nicole-cat own-build alternative.
- **Blender Studio Human Base Meshes (CC0) + GoldenThumbs Feminine Humanoid (CC0):** the two other CC0 bases already downloaded. Add Rigify to both, same as MPFB.
- **Rigify (built into Blender):** metarig → generate rig → weight test. The universal bone map (System 3) is applied *after* Rigify, not instead of it.
- **Wiggle 2 / Wiggle Bones (free, GPL):** jiggle-bone physics. The repo's own verified recipe is the starting point: `blend-physics-playground/scripts/setup_jiggle_bones.py` — stiffness 800→60, damping 3.0→0.4 root→tip, base bone locked. The Blender bridge must pick ONE Wiggle implementation (audit item C13) — Wiggle 2 is the pick, and the duplicate is removed.
- **Diffeomorphic (free, GPL-2.0+, Blender 4.2+):** Daz Genesis 8/8.1 (first) and Genesis 9 (second lane) → Blender, morphs *before* Rigify. This is a bridge pattern only: it never creates a right to use Daz content Jay does not own, and a distributed game still needs a per-product Interactive Licence (audit T6).
- **Morphs / face:** MPFB shape keys + Blender shape-key system for the 52-slider face set (ARKit 52 as data), FACS A–E calibration (A=0.15, B=0.35, C=0.55, D=0.80, E=1.00), per-key clipping tests at 1.0/1.5/2.0, anime exaggeration 1.0–2.0 only on selected sculpted keys, never blindly past 1.0. MPFB sub-rigs for ponytail/hair/tail/appendage assets (documented MPFB pattern: single-bone sub-rig, child-of the head/main bone, vertex group `mhmask-subrig`).
- **Export + batch:** FBX to Unreal (IK Retargeter target) + GLB to web/phone (Meshopt only), from the same bone map, via Blender headless (`blender --background --python`) batch queue: convert → bake jiggle to keyframes → compress → phone version (hero ≤50k tris, 1K textures, same skeleton).
- **Measurement:** Blender MeasureIt for silhouette/proportion reading (part of the visual-eye-tools set) — qualitative proportions from a preview, numbers only if a page states them.

Do NOT take: Auto-Rig Pro (~$40–50, paid, check-later), FACEIT, FLIP Fluids, Marvelous Designer, GoE Base, Decimator (paid), or any paid creator's mesh/texture/animation. Daz content is per-product licence — the bridge is free, the content is not automatically free.

## System 3 — Physique Lab + Three.js / Rapier / VRM: what to take, and what NOT to take

Take (already in the repo or in its open stack — this is the system that *receives* the other two):
- **Labs already shipped:** jiggle (Verlet rope; categories breast, butt, thigh, belly, hair, tail, skirt; defaults stiffness 60, damping 1.4, gravity −9.8), softbody (XPBD: stiffness 12, damping 0.12, pressure 0.8, low-poly proxy cage with volume target), ragdoll, fluid, face, morph, rig, moveset, fight (deterministic 60 Hz, 2,079 Western Heart moves), funnel (funnel + rod, already in `lab/lab-funnel.js`), autonomic. Lab order and the claim rule are in `lab/lab.js`: a lab claims a gesture by returning true from `onPointerDown`; OrbitControls owns the camera.
- **Gesture engine (to merge, not to re-demo):** `lab/gesture-vr-demo.html` (26K, stand-in only) — 1-finger orbit (−20° to 70° elevation), pinch zoom (1.0–4.5), 2-finger pan, tap jiggle dot (within ~42 px), double-tap reset (320 ms / 25 px window), long-press menu (~550 ms, ≤12 px move), swipe pose (walk → dance → idle → jump; >80 px, <600 ms), flick impulse (>0.8 px/ms, >60 px), wheel zoom, gyro look-around, WebXR support check only, cardboard split-screen. Merge it into the real Three.js lab; fix cardboard tap zones per eye (currently computed for full-width view, not per eye).
- **Bone map:** `physique-lab-universal-skeleton.json` (schema `physique-lab.universal-skeleton/1`: 21 standard bone jobs; VRM 1.0 / Manny-Quinn / Mixamo maps; extra chains tail, ears, hair, breast, butt, thigh, belly) + Western Heart WH-Canonical-22 as data. VRM 1.0 humanoid is the web/phone map: 15 required bones (hips, spine, head, upper/lower legs, feet, upper/lower arms, hands), T-pose, `VRMC_vrm` extension on glTF 2.0.
- **VRM spring bones → jiggle:** VRM's `VRMC_springBone` extension (per-chain stiffness, drag, gravity power/direction, hit radius, sphere/capsule colliders; Verlet step, bone length kept, tails pushed out of colliders) maps directly onto Physique Lab's jiggle chains as *starting values only* — then measured (see Tests). Three.js side: `three-vrm`'s `VRMSpringBoneManager` is the public reference implementation; Physique Lab's own jiggle code stays its own code.
- **Rapier (vendored) + Three.js (vendored):** collision proxies (sphere/capsule only for the tests), ragdoll joints, funnel/rod bodies. Do not re-vendor or upgrade without a reason; the audit notes Rapier is precached despite a lazy-load comment — fix the comment or the loading, not the library.
- **Video viewer:** PWA `<video>` + canvas lab, `requestVideoFrameCallback`, schema `physique-lab.physics-notes/1`, analysis cap 120 fps in design, 60 Hz minimum in the brief. Watcher: yt-dlp + ffmpeg (both already on this VM: ffmpeg 8.1.2, yt-dlp 2026.10.26) as our own tool — paste a link → file → continuous playback → time-stamped motion notes, physics numbers only.
- **Save/load + tests + UX:** save/load as small versioned records (PWA first, mirrored in Unreal); the 5 visual tests (pendulum/free-decay, bounce/impact squash, stretch/recover to 120%, contact/no-clipping, multi-frequency chains; hard fails explosion/NaN, perpetual oscillation >5 s, clipping, volume loss; tolerances ±20% / ±25% / ±30%; measure by detrending primary motion: frequency, damping ratio, overshoot, settle to ±5%, FFT); UI fixes in audit order (root README, version stamp, size/tri/profile badges, defect flags visible, one Wiggle implementation, Western Heart entry unburied).
- **Haptics opt-in stub:** `fullstack-adult-10/haptics-optin.js` (NOT RUN, NOT landed) — optional, OFF by default, user-paired local devices only, hard intensity cap, no cloud control without explicit separate approval. Buttplug.io is the open library; Lovense is the vendor SDK. Neither is one of the 3 teardown systems, but the stub already exists in the project, so it is counted here as a project file, not as a teardown source.

Do NOT take: any paid/proprietary game code, any other repo's code verbatim (M-Hero's ~50 patch scripts, Godot code from Western Heart — concepts and data only), Prisma 3D code (public UX patterns only), or preview images into the repo.

## The full gap table — every audit row → system → status

Legend: **1** = Unreal 5.8 + Lyra, **2** = Blender ecosystem, **3** = Physique Lab + Three.js/Rapier/VRM. "Filler" is the route for the part the teardown does not fill.

### Models (M1–M22)

| Row | Gap | System | Module / file to study and re-implement | Status | Filler for the uncovered part |
|---|---|---|---|---|---|
| M1 | Western Heart 8: deploy-serving proof (GLBs are in `examples/`, live deploy returned HTML) | 3 | PWA deploy config + `sw.js` cache v18, `examples/*.glb` load test | COVERED | None — load each GLB from the live deploy and record HTTP/size. |
| M2 | SmutBase 13: 8 downloads still missing, plus Kiriko/Lily/Qhala size discrepancies | 2 + 3 | Intake machine (2: Blender check; 3: 6-step wiring) *after* download | NOT COVERED | The download itself. Free SmutBase downloads, one at a time, smallest first; verify sizes before wiring. |
| M3 | Primaries 10: #10 BlendSwap anthro blocked; MPFB generation not run | 2 | MPFB (sliders + anthro ears/tail chains) + Rigify | PARTIAL | BlendSwap sign-in by Jay, or accept the MPFB anthro own-build as an alternative (labelled as such). |
| M4 | Models 20: downloads not started | 2 + 3 | Intake machine, as M2 | NOT COVERED | The downloads. Free SmutBase, one at a time; verify Daldri size (36.32 vs 103.7 MB). |
| M5 | Diversity 15: downloads not started | 2 + 3 | Intake machine, as M2 | NOT COVERED | The downloads. Free SmutBase, no new research. |
| M6 | 5 extra Black/dark-skin models: downloads not started | 2 + 3 | Intake machine + look-rule preview check (3: viewer) | NOT COVERED | The downloads. Preview check cannot relabel a build as thick/curvy if the page did not say so. |
| M7 | 25 new: Batch 3 failed (CDN timeouts), Amethyst no file on disk | 2 + 3 | Intake machine, as M2 | NOT COVERED | CDN clearing + single-file retry, Videl first, Da'ree second. Reiko free file may be limited (paid-supporter physics) — verify, do not buy without approval. |
| M8 | Bulma + proportions 10: downloads queued, no result | 2 + 3 | Intake machine + shape study (2: MeasureIt) | NOT COVERED | The downloads. Shape study itself is PARTIAL (see M22). |
| M9 | Anime 5: no list yet | — | SmutBase search (not a teardown system) | NOT COVERED | Free SmutBase search, adult female only, no repeats. Do not invent names. |
| M10 | Overwatch 5: no list yet | — | As M9 | NOT COVERED | Free SmutBase search, no repeats. |
| M11 | Pop culture animated 5: no list yet, count assumed (confirm with Jay) | — | As M9 | NOT COVERED | Free SmutBase search + Jay confirms the count (5 was assumed, he did not state a number). |
| M12 | Nicole Watterson: existence on SmutBase unverified | 2 | MPFB anthro cat own-build (ears/tail/face sliders) | PARTIAL | SmutBase search first; if none exists, report plainly — the MPFB cat is an alternative, not "the Nicole model". |
| M13 | Angel-like, up to 3: tall/Amazonian, no list yet | 2 | MPFB tall/Amazonian slider targets (height, bust/hip/thigh proportions) | PARTIAL | SmutBase search first; if no tall model exists, report plainly, do not substitute a short model without flagging it as not tall. |
| M14 | Angel Fernandez: likeness/permission documentation | — | No system creates permission | NOT COVERED | Documented approval for that specific person/use before any publishing/selling. Private/local, code-named only until then. Jay's claim of contact is user-stated, not verified. |
| M15 | Sketchfab set 6 (incl. Wolf 1.1M tris, Nicki, Megan) | 2 + 3 | 2: phone version (decimate Wolf to ≤50k tris hero target); 3: intake | NOT COVERED | Sketchfab sign-in + captcha (Jay only). TeraBox Wolf zip (M20) is the alternative route for Wolf only, still login-gated. |
| M16 | Rapper models: GloRilla/Latto/Sexyy Red/Cardi/Beyonce/Kim/Ice Spice rigged game-ready = 0 | 2 | MPFB own-builds (face/body sliders, private refs only, never a photo as texture) | PARTIAL | Free Sketchfab Nicki + Megan when sign-in clears (M15); CGTrader $9.90 rigged Nicki is check-later, not bought now. |
| M17 | Body-type sets: slim-thick / bimbo / thick-in-all-right-places with those exact labels = 0 | 2 | MPFB slider presets under Jay's own names | PARTIAL | The labelled originals do not exist in free searches — the preset *is* the fill, and must be named as Jay's preset, not as a found model. Plus-size rigged route: free CGTrader toon (no textures in free version) + own textures. |
| M18 | Megan Fox (527 MB, low-priority fallback) | 2 + 3 | Intake machine, as M2 | NOT COVERED | The download, low priority. |
| M19 | TeraBox share 1: 4 files, 301.4 MB total | 2 + 3 | Intake machine, as M2 | NOT COVERED | TeraBox login (Jay only). Sizes/contents/rigs/licences unknown until downloaded — do not guess. |
| M20 | TeraBox share 2: 1 Wolf zip, size unknown | 2 + 3 | Intake machine + compare with Sketchfab Wolf (do NOT assume same file) | NOT COVERED | TeraBox Google sign-in (Jay authorised it; task running at audit time). |
| M21 | Areola / body-type research groups (up to 14): no lists yet | — | SmutBase search (not a teardown system) | NOT COVERED | Free SmutBase search, neutral labels only. Real-person measurements are references only, never likeness claims. |
| M22 | Whole-body shape study for proportions 10 + Angel Fernandez existence check | 2 + 3 | 2: MeasureIt; 3: viewer (front + side, qualitative proportions) | PARTIAL | Page-by-page reading of the M8 pages; numbers only if a page states them; Angel model reported only if one actually exists on SmutBase. |

### Props (P1–P5)

| Row | Gap | System | Module / file | Status | Filler |
|---|---|---|---|---|---|
| P1 | Props first 15: downloads + wiring not started | 2 + 3 | 3: prop pipeline (attach points, capsule/sphere collision proxy, jiggle where applicable) | NOT COVERED | The downloads (free SmutBase; de-duplicate against P2/P3 first). |
| P2 | Adult props 30: downloads + wiring not started | 2 + 3 | 2: make-own for the 5 easiest (Simple Dildo/Vibrator CC0, Hitachi Magic Wand, dildo bat, Just Handcuffs, Rigged IK/FK Dildo); 3: prop pipeline | PARTIAL | The 30 downloads (test a small file first). The 5 make-own props are COVERED on their own; the other 25 are not. |
| P3 | Anal/rectal props, 20 truly new: downloads + wiring not started | 2 + 3 | 3: prop pipeline, as P1 | NOT COVERED | The downloads (free SmutBase). |
| P4 | Dedicated gaping/stretching props: 0 projects found | 2 + 3 | 2: inflation shape keys on a P3 prop; 3: softbody lab (XPBD proxy cage + volume target) | PARTIAL | There is no dedicated project to download — the inflation-key system *is* the fill, and must be measured in the softbody lab, not claimed as a found prop. |
| P5 | Starter-kit placeholders: 3 script-made OBJs, not props | 2 | Blender rebuild: rig, materials, physics proxies, per `MAKE-OWN-GUIDE.md` | COVERED | None — rebuild them properly before any wiring; never wire placeholders as finished. |

### Environments (E1–E3)

| Row | Gap | System | Module / file | Status | Filler |
|---|---|---|---|---|---|
| E1 | Environments 10 (SmutBase): downloads + wiring not started | 3 | PWA backdrop + collision/lighting/phone-performance check | NOT COVERED | The downloads (free SmutBase). |
| E2 | Life-sim houses/town: plan only, no layout or files | 1 + 3 | 1: World Partition + Level Instances + PCG layouts + Smart Objects; 3: PWA backdrop | COVERED | None for the pattern — but the actual houses/town must still be built (own-build from public docs) and tested; COVERED means the pattern exists, not that the town exists. |
| E3 | Infected_Heart maps: only Boxing Ring / Concert Stage / Sandy Beach / Stony Beach files | 3 | PWA/phone conversion check | NOT COVERED | The 4 named downloads only. Do not pull the whole pack; Mucki's House is Cinema4D, excluded from the Blender lane. |

### Animations (AN1–AN5; audit section 4, A1–A5)

| Row | Gap | System | Module / file | Status | Filler |
|---|---|---|---|---|---|
| AN1 | Western Heart 2,079 moves: no named move shown on a new model yet | 1 + 3 | 3: universal bone map + moveset lab; 1: IK Retargeter pattern (once per rig type) | COVERED | None — pick one named move, retarget it, show it moving, document name + source. Never invent a move name. |
| AN2 | Mixamo library (~2,500 clips): not downloaded | 1 + 3 | 1: retarget pattern; 3: Mixamo map in the universal skeleton | PARTIAL | Adobe ID download (Jay's ID, free). Mixamo is the library; the teardown is only the retarget map. |
| AN3 | ~50 curated animations: no list, no files | 1 + 2 + 3 | 1 + 3: curation from Western Heart + Mixamo; 2: own keyframed loops for types neither covers | PARTIAL | The curation + downloads themselves. Paid animation packs are check-later only. |
| AN4 | Everyday/life-sim types (walk, idle, sit, talk, eat, sleep, work, hug, wave, dance, social): real clips missing except fight moves | 1 + 2 + 3 | 1: montage/state-machine pattern; 2: own keyframed loops; 3: schedule → activity → clip wiring | PARTIAL | Mixamo free clips first, own keyframes second. Dance/social are the thinnest sub-gap — prioritise them in the 50. |
| AN5 | Fight/interaction types (strikes, grapples, KOs, ragdoll falls, balance recovery) | 1 + 3 | 3: fight lab + ragdoll lab (already in repo); 1: Chaos reference | COVERED | None for the pattern — but the new-model retarget (AN1) and the ragdoll-helper test (C3) still have to be run. |

### Code (C1–C18)

| Row | Gap | System | Module / file | Status | Filler |
|---|---|---|---|---|---|
| C1 | Gesture merge into real Three.js lab + real phone test | 3 | `lab/lab.js` claim rule + `lab/gesture-vr-demo.html` engine → real lab; cardboard per-eye tap fix | COVERED | The phone test itself (Jay's list: drag, pinch, 2-finger pan, tap dot, double-tap, long-press, swipe, flick, gyro, WebXR line). Code merge is COVERED; the test is NOT. |
| C2 | Funnel/rod phone UI: in-lab only, controls not exposed on phone | 3 | `lab/lab-funnel.js` (SoftFunnel + HardCylinder rod) + phone UI | COVERED | None — expose spawn/gravity/aperture controls, verify rod + funnel move in that UI. Smallest code gap in the audit. |
| C3 | Ragdoll helpers: BalancePolish + FootPlantIK not written | 3 (+1 ref) | 3: new small PWA modules in ragdoll lab, re-implemented from concepts; 1: Chaos joint pattern as reference only | COVERED | Test against a KO/ragdoll fall on a real model (or the procedural ragdoll, stated plainly). Do NOT copy M-Hero's patch scripts or code verbatim. |
| C4 | Retarget map applied: design only, not on a real model file | 3 + 1 | 3: `physique-lab-universal-skeleton.json` + WH-Canonical-22 as data; 1: Manny/Quinn target | COVERED | One Mixamo + one Rigify-style map verified resolving to canonical bones on a real file. |
| C5 | Blender pipeline: not run (Blender extracted, `--version` not verified) | 2 | MPFB → Rigify → Wiggle 2 → bake → FBX + GLB (Meshopt) via headless batch | PARTIAL | Run `blender --version`, then the MPFB practice order (3 slider characters → rig one → 5 face + 5 body keys at 0/0.5/1.0 → one measured jiggle chain). The pipeline design is covered; the run is not. |
| C6 | Unreal pipeline: FBX → IK Retargeter → Manny/Quinn, zero hits in repo | 1 | IK Retargeter + IK Rig assets, once per rig type; FBX/GLB prep from System 2 | PARTIAL | A named game project + an editor (Windows machine, or a Linux source build — tight on 7.7 GB RAM, unattempted). Prep can be done now; the editor run cannot be faked. |
| C7 | Video viewer: design only, no code | 3 | PWA `<video>` + canvas lab, `requestVideoFrameCallback`, schema `physique-lab.physics-notes/1` | COVERED | Build the lab, wire it into the repo, bump cache v18→v19 when it lands. |
| C8 | Video watcher/downloader: design only; Facebook reel test failed (no file, no motion data) | 3 | Own yt-dlp + ffmpeg tool (both on this VM) + continuous-playback watcher | PARTIAL | A first real video: Jay's phone-saved file, a public non-gated clip, or a synthetic clip. Gated Facebook/TikTok/YouTube links are a known failure mode, not a bypass target. Never fake motion data from the failed reel. |
| C9 | Life-sim code: plan only (clock/schedule/needs/Smart Objects/dialogue/relationships/save/houses) | 1 + 3 | 1: Mass (only if many agents) + StateTree + Smart Objects + save records; 3: PWA mirror (clock/schedule/needs/activity/relationship/mood-face/save) | COVERED | Yarn Spinner (free, UE 5.4+) is the dialogue tool — it is a separate free tool, not one of the 3, and the plan already picks it over Ink (do not wire both). The code itself still has to be written, in wiring order. |
| C10 | Face system on a real model + capture: spectrum plan only, photo-to-fighter stubs only | 2 + 3 | 2: MPFB/Blender shape keys (ARKit 52 as data, FACS A–E); 3: `faceRig.js` driver (auto-blink, `setExpression`) + MediaPipe Face Landmarker pattern (on-device) | PARTIAL | A real model + per-key clipping tests (1.0/1.5/2.0) + a capture test. Honest limit: one photo = front-only likeness (back/ears/sides guessed, hair separate, baked lighting); a true scan needs 50–150 photos or a depth walk-around. |
| C11 | Photo-to-model: no test face received, no rebuilt character | 2 | MPFB rebuild path (AI mesh as reference only, rebuilt on MPFB/Daz Genesis) | PARTIAL | Jay's own test face, when ready. References stay private/local, code-named, never as texture, never as a training set, never uploaded to a third-party face service by default. Meshy/Rodin/Hyper3D are reference tools, not the pipeline. |
| C12 | Save/load projects: missing | 3 + 1 | 3: small versioned records (PWA first); 1: mirrored save records in Unreal | COVERED | None — build it, version it, test round-trip. |
| C13 | UX audit fixes (audit order): no README, no version stamp, no badges, defect flags invisible, two Wiggle implementations, Western Heart entry buried | 3 (+2) | 3: app shell + `models.json` badges/flags + version stamp; 2: pick ONE Wiggle implementation (Wiggle 2) | COVERED | Verify real phone runtime/FPS/touch, Blender playback, and Western Heart gameplay — the audit did not verify them, so do not assume them. |
| C14 | 5 visual tests: plan only, never run | 3 | Test harness in the PWA (pendulum, bounce, stretch 120%, contact, multi-frequency; tolerances ±20%/±25%/±30%) | COVERED | A real model + a reference trajectory to test against. Pendulum + bounce first, before/after profile. No test is "passed" until actually run. |
| C15 | Measured profiles: repo profiles are build defaults, not measurements; full-stack stubs NOT RUN, NOT landed | 3 | C14 tests → proposed profile → Jay preview confirmation per character | PARTIAL | Jay's per-character confirmation. Suggested patches are NEVER auto-applied. Landing the stubs to `local/fullstack/` needs Jay's confirmation by name; never into served `lab/`/`content/`, no `sw.js` bump for stubs. |
| C16 | Repo hygiene: no `.gitignore`, no landing workflow for private files | 3 | Own repo file: `.gitignore` (local models, videos, cookies, keys, private refs) + landing workflow | PARTIAL | Jay's plain-language decision once on the visibility question ("everything goes to the repo" vs private files staying local). Flag it, do not silently drop files he told to land, and do not silently publish private files. |
| C17 | Full-stack adult 10: doc landed, wiring beyond the doc missing | 1 + 2 + 3 | Wireable lanes via their own rows (C5, C10, T5–T7); reference-only lanes stay pattern notes | PARTIAL | Paid games (Virt-A-Mate, Koikatsu game, Honey Select 2, LoversLab/Nexus packs) are excluded — patterns only, never their code/assets. VaM prices in third-party guides are unverified. |
| C18 | Stub audit 28 items: list only, fixes not done | 1 + 2 + 3 | Work the 28 in UI-first order, one at a time, each with its own landing approval | PARTIAL | The fixes themselves — an audit is a list, not fixes. Landing the audit doc itself (`docs/`, verified back) is COVERED and was already done in the parent's landing step (commit `2487206` in the parent's report — verify, do not re-claim). |

### Tools (T1–T10)

| Row | Gap | System | Module / file | Status | Filler |
|---|---|---|---|---|---|
| T1 | Blender 5.2: extracted, version not verified, never run | 2 | Official Linux tarball (already extracted at `~/workspace/blender/blender-5.2.0-linux-x64/`) | PARTIAL | Run `blender --version` and one headless script. Extraction is not verification. |
| T2 | Unreal 5.8 + fork `mhvnsnt/UnrealEngine` (release branch): no editor build, no game project | 1 | Lyra project shape + fork README Linux steps (Setup.sh 18+ GiB, GenerateProjectFiles, native build) or official Linux binaries | PARTIAL | The build + the named game project (see C6). RAM caveat: 147 GB free disk, 7.7 GB RAM — possible on disk, tight on RAM, not promised to run well. |
| T3 | Aura AI 1.2.4: signed in, never used, no output | — | Aura is a Windows/macOS plugin, not one of the 3 systems | NOT COVERED | A Windows (or Apple Silicon Mac) machine + the Aura installer + a named Unreal project. No Linux installer exists. |
| T4 | Aura on Linux: no version/installer found | — | Official docs: Windows, Windows (Fab), macOS only; Autopilot is also Windows/macOS (its bubblewrap-on-Linux note is a sandbox detail, not a Linux app) | NOT COVERED | None available. Do not present Autopilot as "Aura for Linux". Do not confuse with other "Aura" products (Python AURA, Aurora voice assistant, IVAO Aurora). |
| T5 | MPFB generation: assets local, never generated a character | 2 | MPFB (one-click humanoid, sliders, Rigify choice, IK/FK) | COVERED | Run the practice order (C5). |
| T6 | Daz Studio + Genesis + Diffeomorphic: login rejected, no install | 2 | Diffeomorphic bridge pattern (Genesis 8/8.1 first, Genesis 9 second lane; morphs before Rigify) | PARTIAL | Jay's correct Daz login via Secure Vault (never in chat) or a new Daz account. Daz Studio shows email + password only, no Google button. Per-product Interactive Licence ($50 shown, not bought) is needed only for a distributed game, not a private test. Bridge price conflict (free vs Fab $39.99) must be verified at checkout, not paid on a stale listing. |
| T7 | Wiggle 2 run on a real character: recipe only, never run | 2 | Wiggle 2 + `setup_jiggle_bones.py` recipe (800→60, 3.0→0.4, base locked) | COVERED | Run it on a real character (C5) and pick it as the ONE Wiggle implementation (C13). |
| T8 | Visual eye tools top 10: research only, scores all NULL | 2 + 3 | 2: MeasureIt + Silhouette Viewer pattern ($2.24, check before buying, not required); 3: viewer for preview measurement | PARTIAL | The tools themselves (CLIP/OpenCLIP, SigLIP 2, DINOv2, MediaPipe Pose + Face, RTMPose, SAM 2/3, FAISS + Qdrant, PureRef/BeeRef) are separate free tools, not the 3 teardowns — wire them local-first, then measure the first preview and fill in the scores. Visual tools do not create consent; never copy preview images into a repo. |
| T9 | Haptics (Buttplug.io + Lovense): stub only, no device tested | 3 | Project stub `fullstack-adult-10/haptics-optin.js` (off by default, local pairing, hard cap) | PARTIAL | Jay's explicit separate approval + a user-paired device for the test. No cloud control without explicit approval. |
| T10 | Photo/mesh helpers (Tripo 3D, Meshy, Rodin/Hyper3D): reference only by design | 2 | MPFB/Daz rebuild (C11) | PARTIAL | They are reference tools, not the pipeline — the final character is always the MPFB/Daz rebuild. |

### Platforms (PL1–PL4; audit section 7, P1–P4)

| Row | Gap | System | Module / file | Status | Filler |
|---|---|---|---|---|---|
| PL1 | Phone PWA verification: never tested on a real phone | 3 | PWA install + offline cache + touch/FPS check | NOT COVERED | Jay's Android phone test (install, touch, FPS). No phone sensors on this VM. |
| PL2 | Unreal Android build: not built | 1 | Android NDK + packaging pattern (Setup downloads Android support if NDK installed) | PARTIAL | A named Unreal project (T2/C6) + a test on Jay's Android. |
| PL3 | Unreal Windows build/editor on a Windows machine: not built, machine not confirmed | 1 | Editor + Aura install steps (known, T3) | NOT COVERED | Jay confirms which Windows machine, and that he can run the Aura installer there. This is the single biggest platform blocker for Aura. |
| PL4 | Headset/WebXR real test: check only, no session | 3 | WebXR check (`navigator.xr.isSessionSupported()`) + cardboard toggle in the gesture demo | NOT COVERED | A real headset test, only after a real model is in the Three.js lab (C1). Cardboard per-eye tap fix is part of C1. |

### Access blocks (AC1–AC4; audit section 8, A1–A4)

| Row | Gap | System | Module / file | Status | Filler |
|---|---|---|---|---|---|
| AC1 | Sketchfab sign-in + captcha / restricted filter | — | No teardown bypasses a sign-in or a captcha | NOT COVERED | Jay signs in via the secure card or browser takeover (Google first, GitHub fallback, as authorised). Browser's own normal challenge workflow only; human takeover is legitimate; a site that refuses the browser is treated as blocked with an allowed alternative. |
| AC2 | TeraBox logins (share 1 + share 2) | — | No teardown bypasses a login | NOT COVERED | Jay's Google sign-in in the browser tab (authorised for share 2). No password in chat. |
| AC3 | Daz 3D login/account | — | No teardown creates an account | NOT COVERED | Jay's correct login via Secure Vault or a new account (see T6). Browser task is waiting on the user. |
| AC4 | BlendSwap sign-in (primaries #10) | 2 | MPFB anthro own-build alternative (M3) | NOT COVERED | Jay's sign-in, or accept the MPFB own-build alternative. The sign-in itself is not filled by any teardown. |

## What NO teardown can fill — say it plainly

1. **Paid games — patterns only, never code/assets.** Virt-A-Mate (paid/proprietary), Koikatsu Party/Sunshine (game paid; only BepInEx + KKAPI open tools are wireable), Honey Select 2 Libido/Unlimited (paid/proprietary), LoversLab/Nexus packs (per-pack licence check, patterns only). A teardown of these would be copying, so it is excluded by design. Their *patterns* (morph sliders, physics chains, tag-based animation packs) are already in the full-stack doc and are re-implementable through Systems 1–3.
2. **Aura on Windows.** No teardown, no Linux build, no Autopilot sandbox note creates a Linux Aura app or a Windows machine. Aura 1.2.4 stays blocked until Jay confirms a Windows (or Apple Silicon Mac) machine and runs the installer there.
3. **Any model file not actually downloaded.** A teardown cannot download SmutBase, Sketchfab, TeraBox, Daz, or BlendSwap files, cannot pass a CDN timeout, a sign-in, or a captcha, and cannot turn a list entry into a file. MPFB own-builds are *alternatives*, not the same files — label them as such, every time.
4. **Real tests and real confirmations.** Phone touch/FPS, headset/WebXR, Blender runs, measured profiles, and Jay's per-character preview confirmations are events, not knowledge. A teardown can write the test; only running it passes it.
5. **Permissions and licences.** A real person's likeness permission, a Daz per-product Interactive Licence for a distributed game, and a creator's licence on any specific model file are documents, not patterns. Private/local, code-named use is the holding position until a document exists for that person/use.
6. **Jay's decisions.** The Unreal *game* project name (engine fork `mhvnsnt/UnrealEngine` is known; the game `.uproject` is not), the Windows machine, the `.gitignore`/visibility decision, the Daz login-or-register choice, and the pop-culture count (5 assumed) are all Jay's to give. No teardown answers them.

## Build order from the teardowns (smallest first, UI-first)

1. **System 3 first, this week:** merge gestures into the real lab (C1), expose funnel/rod phone UI (C2), land the `.gitignore` + version stamp + badges (C13/C16), build the 5 visual tests (C14) and the video viewer (C7). All COVERED, all own code, no outside dependency except a real model.
2. **System 2 second, in parallel:** verify Blender (T1), generate the first MPFB character (T5), run Wiggle 2 on it (T7), bake one measured jiggle chain (C5/C15). This unblocks every model step that does not need a download.
3. **System 1 third, prep only:** create the empty Physique Lab game project shape from Lyra's pattern, write the IK Retargeter maps once per rig type (C4/C6), and the StateTree + Smart Object life-sim skeleton (C9/E2). Do not wait for an editor to write these — they are data and docs first.
4. **Then the NOT COVERED queue, in this order:** Videl single-file retry (M7) → TeraBox Google sign-in finish (M20/AC2) → Sketchfab sign-in (M15/AC1) → Daz decision (T6/AC3) → BlendSwap or MPFB anthro (M3/AC4) → Windows machine + Aura install (T3/PL3) → phone test (PL1/C1) → headset test (PL4). Each one is a Jay action or a download, not a teardown — track it as such and never mark it covered by a teardown.
5. **Last:** the own-build fill-ins that the teardowns *do* enable — MPFB rapper/body-type/tall/anthro presets (M12/M13/M16/M17), inflation-key stretch physics (P4), and own-keyframed dance/social clips (AN4) — measured, preview-confirmed, and labelled as own-builds.
