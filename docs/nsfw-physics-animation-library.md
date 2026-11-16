# NSFW Physics Animation Library — Research + Plan

Status: LIST ONLY. No animation was downloaded, retargeted, or wired in this
task. No paid or closed-game animation file, mesh, or texture was copied.
Personal, private, non-commercial, non-published use only. Licences below
are reported for information from prior verified manifests and public
search snippets; re-check the licence on the project page at download time.

What Jay actually asked for, in plain terms: not generic Mixamo walk/run
only, but animations that fit SmutBase adult models and behave like real
physics — an impulse arrives, the body reacts, soft chains bounce and
settle, a contact squashes and recovers, a pose change carries momentum.
This library therefore treats a "reaction" as a PHYSICS EVENT, not as a
hand-keyframed loop: trigger → primary body motion → secondary physics
motion → measurable settle. All descriptions below are physics only
(trigger, joints, chains, numbers). No erotic description is included,
and no clip is described by erotic content.

Shared rules for every clip in this file:
- Primary motion moves only the 21 canonical bone jobs
  (`physique-lab-universal-skeleton.json`, schema
  `physique-lab.universal-skeleton/1`): hips, spine, chest, neck, head,
  shoulder/upperArm/lowerArm/hand L+R, upperLeg/lowerLeg/foot/toes L+R.
  Maps: Mixamo (Spine+Spine1 → spine, Spine2 → chest, `mixamorig:`
  prefix stripped, world-space deltas not local-rotation copies),
  VRM 1.0, Unreal Manny/Quinn, Western Heart WH-Canonical-22.
- Secondary motion is physics afterwards, never baked into the clip:
  jiggle chains breast, butt, thigh, belly, hair, tail, skirt (Physique
  Lab jiggle lab categories), plus XPBD softbody proxy-cage squash.
  A clip with jiggle baked in will double up with the physics and
  must be rejected.
- Measurable test, every reaction clip, from
  `physique-lab-visual-tests.md`: detrend primary motion, measure the
  residual chain trace. Pass bands: frequency ±20%, amplitude ±25%,
  settling time ±30% (settle = stays within ±5% of rest).
  Hard fails, any test: explosion/NaN, oscillation still >5% of peak
  after 5 s, clipping through a collider, volume loss that never
  recovers, permanent elongation >5%.
- Rig check before a clip is called wired: required jobs present
  (hips, chest, head, arms, forearms, hands, upper legs, legs, feet);
  spine/neck/toes may hold at rest if missing, and that must be logged.
  Extra chains (tail, ears, hair, breast, butt, thigh, belly) are
  hand-mapped per character type — they are NOT Manny/Quinn bones.
- Phone check: the retargeted clip must play on the phone-size model
  (lighter mesh, 1K textures). Working only on the full-size model
  is NOT done.

## (A) Sourced animation list

### A1. SmutBase — animation-capable rigged models (12)

Important honesty note: SmutBase project pages could NOT be re-read
directly in this session (direct fetch of smutba.se was blocked by
policy, and that block was not retried or bypassed). The rows below
are therefore grounded in (a) the verified local manifest
`physique-lab-collection-manifest.md`, (b) prior verified SmutBase
checks recorded in the project, and (c) public search snippets.
"Animation-capable" means: rigged Blender model with a usable
armature, shape keys / morphs, and/or a pose library — it does NOT
mean an embedded animation clip list was verified on the page.
Every row still needs an in-file check after download: open the
.blend, list its Actions / NLA tracks / pose library, and only then
record actual animation names. Do NOT invent animation names for
these rows.

| # | Model / project | Project URL | Licence (info) | Rig / Blender | File (prior check) | Animation status |
|---|-----------------|-------------|----------------|---------------|--------------------|------------------|
| 1 | Adri (custom thick) | https://smutba.se/project/e371196e-c8ac-4c48-b9ee-a73450bc474e/ | CC BY-NC-ND 4.0 | Diffeomorphic-based, Blender 4.2+, Dynamic Physics jiggle option, shape-key / Body Shape morph system | Adri5.1.rar 546.02 MB, Adri5.2.rar 324.12 MB | Animation-capable: morph + jiggle chains. Embedded clip list NOT verified. |
| 2 | Kiriko, original (SultryRenders) | https://smutba.se/project/7ab30c08-4df9-446f-a256-db30c6bfe71e/ | CC BY 4.0 on first check; CC BY-NC-ND 4.0 on second check — DISCREPANCY, re-check at download | Genesis 8 Female, Rigify, Diffeomorphic morphs, Blender 5.1 | .rar 198.97 MB on first check; 1.45 GB on second check — DISCREPANCY, verify before download | Animation-capable: Rigify + morphs. Embedded clip list NOT verified. Test-first model. |
| 3 | Lily (SultryRenders) | https://smutba.se/project/e81f0dce-95c0-48b1-a7c3-b1d3d4438799/ | CC BY 4.0 on first check; CC BY-NC-ND 4.0 on second check — DISCREPANCY | Genesis 8 Female, Rigify, Diffeomorphic morphs | 1.58 GB first check; 1.12 GB second check — verify | Animation-capable. Embedded clip list NOT verified. |
| 4 | Halloween Special (SultryRenders) | https://smutba.se/project/ead15e47-2bc7-4a25-8fd2-39fbc724cbba/ | CC BY 4.0 | Genesis 8 Female, Rigify, Diffeomorphic morphs | 202.07 MB | Animation-capable. Embedded clip list NOT verified. Themed base, not neutral skin. |
| 5 | Jessy 2.0 (SussyNSFW) | https://smutba.se/project/19f608d9-7740-4659-9043-8a2d323db8a5/ | CC BY-NC-ND 4.0 | Blender 4.5, original-character base credited to ItsLunaUwU | Jessy_v2.blend 26.31 MB — .blend verified on disk in a prior check (~27 MB) | Animation-capable. Embedded clip list NOT verified. Smallest pre-approved file: check this one first. |
| 6 | Nasira (Samzan on second check) | https://smutba.se/project/980f9590-6251-4f90-a5b7-639544b674b0/ | CC BY-NC-ND 4.0 | Rigify + Rig Generator, MustardUI, Blender 4.5, outfit variants | 385.39 MB | Animation-capable. Bare base must be checked in-file before physics work. Embedded clip list NOT verified. |
| 7 | Thicc Torin + IK Rig (dunkbutt) | https://smutba.se/project/678fb578-0c8e-4c37-935e-4ff38901d52f/ | CC BY-NC-ND 4.0 | Blender 3.2, IK rig variant, extra physics bones / vertex groups | 80.36 MB standard, 80.35 MB IK rig | Animation-capable, IK variant is the reaction-useful one. Bare base NOT explicitly confirmed on page. Embedded clip list NOT verified. |
| 8 | Qhala Blender Upgrade 1.1 (AnnoAD) | https://smutba.se/project/4c7cfba9-6c9e-47ac-a450-8bd7cda0a52e/ | CC BY-NC-SA 4.0 (public snippet; earlier check said CC BY-NC 4.0 — re-check) | Rigify (Sir Gynn base, upgraded), Blender 4.2 in the upgrade notes / 4.5 in a later check, face controls, material/eye/performance options | 1.32 GB rar + previews on second check; 111.65 MB .blend on first check — BOTH may be listed, verify before download | Animation-capable, anthro cobra: tail chain is the extra-chain test case. Embedded clip list NOT verified. |
| 9 | Kasumi (Arhoangel) | https://smutba.se/project/f608229b-c1c6-4ee5-bfdd-1181774fd04e/ | CC BY-NC 4.0 | Blender 2.9 original; a 4.4 update re-rigs to Auto-Rig Pro, adds MustardUI, and — per public notes — an Actions folder with facial-expression actions (Pose Library add-on) | 334.39 MB | Closest to a verified embedded action set in this list: facial-expression Actions are reported, full-body clips are NOT verified. Check the Actions folder in-file. |
| 10 | Female rig used in an animation loop (RuRu / RuRu3DX) | https://smutba.se/project/b5bfefd3-6bb1-4291-b2a9-4f68a8006ed4/ | Not stated in the snippet — check on page | Blender female model rig, used as the base for a full animation loop in a public animation credit list | Not stated in snippet | PROVENANCE ONLY: this rig has been used to produce a finished animation loop elsewhere. That loop itself was not downloaded or copied here. |
| 11 | Gadget base (Octostash Gwen Martin lineage) | https://smutba.se/project/9973a9da-c315-4695-aa1e-1a03a0bc5c59/ | Not stated in snippet — check on page | Blender model, used in a music-timed animation (timing to BPM) in public notes | Not stated in snippet | PROVENANCE ONLY: useful as a timing reference (beat-synced movement), not a clip to copy. |
| 12 | 2B (LeGuymelef, via public notes) | https://smutba.se/project/31290/ | CC BY-NC-ND 4.0 (per public notes) | Blender character, used in a rendered animation test | Not stated in snippet | PROVENANCE ONLY. Short numeric project ID format differs from UUID rows — verify the page still resolves before relying on it. |

Other SmutBase rows already in the collection that are animation-capable
on the same basis (rig + morphs, clip list NOT verified, include in the
next in-file pass, do not re-list as new): Helen Parr (JawSFM, CC BY,
Blender 2.79, 57.6 / 56.05 MB), Ultimate Kiriko curvy file only
(HentaicoreR18, CC BY-NC-ND, Blender 3.5+ MHX, 212.84 MB curvy —
NOT the 3.22 GB full file), Hilde (TheDirtDen, CC BY-NC-ND, Blender 3.5
MHX, 188.36 MB), Build-A-Bod female (Neroticus, CC BY, basic armature,
4.18 MB female file only), Daldri 2.0, Conduit, Melanie Hazelton,
Thicc Videl (Engimaniac, CC0, Blender 4.5, 102.15 MB — download FAILED
on CDN timeout, see §D), Da'ree (Samzan, CC BY-SA, Blender 4.5,
Rigify, MustardUI required, 278.27 MB — download FAILED, see §D).

Local work-in-progress, NOT a sourced clip: `real-model-demo/`
contains `astra.glb` (26 MB), `astra_animated.blend` (14 MB) and
`astra_animated.glb` (29 MB), dated 2026-11-02. Existence on disk is
verified; the animation's name, source, and retarget method were NOT
verified in this task. Do NOT cite Astra-animated as a sourced
reaction clip until its clip is inspected and logged separately.

### A2. Sketchfab — free animated models (8, LIST ONLY, download BLOCKED)

Sketchfab downloads are blocked on sign-in (see §D). Nothing below
was downloaded. These are generic / non-adult animation bases and
rigging references — they are NOT SmutBase adult models, and their
adult-suitability was NOT verified. Use them only as: (a) a rig +
animation-format reference, (b) a non-adult test dummy for a retarget
pipeline, or (c) a base mesh that still needs its own adult-model
check before any physics work. Do NOT present a generic Sketchfab
model as an adult model.

| # | Model | URL | Licence / notes | Animations reported on page | Retarget use |
|---|-------|-----|-----------------|----------------------------|--------------|
| 1 | Rosie Rigged Cartoon Girl | https://sketchfab.com/3d-models/rosie-rigged-cartoon-girl-character-2b9b5c9323b94476b40e8786c4730766 | Free to use, Blender, fully rigged | Running animation | Humanoid run base; test a run → jiggle overlay, not an adult clip. |
| 2 | Turtle Character | https://sketchfab.com/3d-models/turtle-character-5d4e98364547419a9a8f6dd350e9526f | Rigged and animated | Idle, walking (2 clips) | Idle/walk loop check: loop point, foot contact. |
| 3 | Cute Bunny | https://sketchfab.com/3d-models/cute-bunny-a44cfe6e2b0142a7b6425878b6b811bf | Blender 3.x, GLB/FBX, fully rigged + weight-painted | Loopable walk cycle / idle / custom action | Walk/idle loop reference for the 21-job map. |
| 4 | Posed & T-Pose Female Base Mesh, Mid Poly, Rigged | https://sketchfab.com/3d-models/posed-t-pose-female-base-mesh-mid-poly-rigged-bbff52a5a99c4abea2da5e4a54d9dbe1 | CC0, Mixamo rigging, T-pose + posed variants | Posed / T-pose (rigged, not a moving clip) | Adult female BASE MESH, not a clip: the closest Sketchfab row to a SmutBase-style base. Needs its own bare-base + adult check in-file. |
| 5 | White Tiger (rigged, animated) | https://sketchfab.com/3d-models/white-tiger-rigged-animated-9dd099d283e54f99b7cbd40b531b1a29 | Blender, fully rigged skeleton | Animated (clip names not listed on the snippet) | Anthro / quadruped reference only — Mixamo humanoid map does NOT apply. |
| 6 | Stonewisp — Mutant Stingray, Rigged and Animated | https://sketchfab.com/3d-models/stonewisp-mutant-stingray-rigged-and-animated-ca27ab932b21407ba30376340f4c4444 | Blender, ZBrush/Substance, retopologised + rigged | 8 base animations, including intimidate and death | Reaction-shape reference: intimidate = whole-body recoil, death = ragdoll fall shape. Not a humanoid clip. |
| 7 | Cobra Animation | https://sketchfab.com/3d-models/cobra-animation-184fc6fab4424605a0a29baacef9c7af | CC Attribution, rigged + textured | Slither, coil, strike (per page description) | Tail-chain reference for Qhala-style anthro tails: strike = fast impulse, coil = settle. |
| 8 | Animated Kelp | https://sketchfab.com:443/3d-models/animated-kelp-74c400fd4d81469199268ac27451d03f | Free, credit requested, damped-track rig, shape-key leaves driven by 4 base bones | Looping sway | Chain-damping reference only: damped-track + shape-key secondary motion. |

Sketchfab NSFW-filtered thick adult search is a separate, still-blocked
step (sign-in + email confirmation for the restricted filter). Do NOT
claim Sketchfab adult clips were found in this task.

### A3. Mixamo — free clips as REACTION BASES (not adult clips)

Mixamo is Adobe's free library (Adobe ID required, royalty-free per
Adobe's terms at download time — re-read them at download, do not
assume them from this list). Mixamo clips are generic, non-adult,
single-character, humanoid-only (no tails, wings, or quadrupeds).
They are useful ONLY as primary-motion bases: the clip moves the 21
jobs, then Physique Lab physics adds the secondary reaction. A Mixamo
clip by itself is NOT a physics reaction.

Clip names below are Mixamo search terms / clip types, grounded in
the project's own `extra3/A-mixamo-clip-types.md` starter pack
(27 types: 10 everyday, 7 social/dance, 10 work/play) and in public
Mixamo library descriptions. Mixamo renames and reorganises its
library, so treat these as search terms to verify on the Mixamo page,
not as guaranteed filenames. No Mixamo clip was downloaded here.

Reaction bases, in the order to fetch them:
1. Stagger — primary: hips + spine + chest recoil, arms trail, feet
   plant then step. Base for reaction clips R03/R12 below.
2. Hit / get-hit (front, side, back variants) — primary: chest/head
   snap, hips shift, arm flail. Base for R03.
3. Fall / knockdown + get-up — primary: hips drop, limbs trail,
   ground contact, recovery to stand. Base for R04. Check floor
   contact and no sinking.
4. Jump + land — primary: hips rise/fall, knees bend on landing.
   Base for R05 (landing squash + bounce).
5. Idle (standing, sitting, lying) — primary: breathing, weight
   shifts, loops cleanly. Base for R09/R13 transitions and for
   measuring a chain at rest before any impulse.
6. Walk, walk-start, walk-stop — primary: hips travel, foot contact,
   arm swing. Base for transitions; foot sliding FAILS the check.
7. Dance — simple / social, dance-in-place groove — primary: hips,
   chest, legs, arms in a loop. Base for R11 (dance secondary motion).
   Fast / floor-work dances are later, not first.
8. Sit down / stand up, sit-to-talk, standing talk / gesture talk —
   primary: hips + legs for the transition, head/arms for talk.
   Base for R13 and for life-sim Smart Object use.
9. Wave, point, nod / shake head, laugh, clap, bow — primary: one
   arm or head/chest only, other arm at rest. Base for small,
   low-risk reaction tests (single chain, single job group).
10. Hug-in-place (single-character fallback) — Mixamo has no true
    two-person hug; the fallback is one character in a hold pose
    while the other stands in the hold, timed together. Do NOT claim
    a Mixamo clip by itself is a two-person hug.
11. Push-ups / sit-ups / crawl / sit-floor / lie-down / lie-stand-up
    — primary: hips + spine + limbs under load. Base for contact /
    ground-reaction tests (R04/R10) without a fight clip.
12. Happy jump / hop, stretch, yawn / tired idle — primary: small
    vertical or slow full-body motion. Base for low-amplitude chain
    tests (soft profile: 1–2 visible oscillations, not 4).
13. Death / collapse (generic) — primary: full-body drop. Use ONLY
    as a ragdoll-fall SHAPE reference; the real version is a physics
    ragdoll (R04), not a keyframed death.
14. Zombie / survival-style stagger, limp, shamble (from the
    Mixamo-compatible open datasets, e.g. the 100STYLE dataset,
    CC BY 4.0, as retargeted in public Mixamo-compatible packs) —
    primary: off-balance gait. Base for sustained stagger / balance
    recovery (R12). Licence is the dataset's CC BY 4.0, not Mixamo's;
    check the pack's own licence before use. Paid packs that reuse
    these clips are check-later only, not listed as free here.

What Mixamo does NOT give, and must be own-built (§C): any
adult-model-specific reaction, any tail/ear chain, any jiggle or
softbody secondary motion, any contact squash, any poke/tap response,
and any two-person interaction. Those are physics overlays, not clips.

### A4. Other free / open animation sources (for the reaction pipeline)

- Western Heart moveset (already in the repo, §B) — the only
  already-owned large clip set. Fight moves only.
- Blender Studio / GoldenThumbs bases — rigging bases, not clips.
  GoldenThumbs base measured in this project: 623 verts / 1,218 tris,
  0 bones — base mesh only, NOT rigged. It needs a rig before it can
  carry any clip.
- MPFB — character generation, not clips. Its value here is
  generating a test character with known proportions, then running
  the §C reactions on it and measuring them.
- VRM spring bones — VRM 1.0 humanoid + spring-bone data map to
  jiggle chains as starting values only (see full-stack doc). They
  are not animation clips; they are the secondary-motion settings.
- MediaPipe Pose / Face (on-device) — capture path, not a clip
  library. It can turn a reference video into a trajectory to
  calibrate a reaction against (frequency/damping/amplitude), never
  a clip to copy frame-for-frame.

## (B) Prototype → real version table (Jay's own repos)

"Prototype" = exists as a drill, a port, a concept, or a stand-in.
"Real version" = measured, retargeted to a real model via the
canonical map, tested on the phone-size model, and logged with numbers.
Nothing in the right-hand column is claimed done until that test log
exists.

| Prototype (where it exists) | What it is today | REAL version (what to build) | Test that proves it |
|------------------------------|------------------|------------------------------|---------------------|
| Western Heart 2,079 moves, Physique Lab v18 moveset lab, deterministic 60 Hz fight sim | Fight moves converted from Western Heart's Godot move table; per-fighter profiles exist but are build-derived defaults, NOT measured. Types: strikes, grapples, KOs, fight states. Missing: dance, social, everyday, adult reactions, pose transitions with physics overlay. | Retarget ONE named move (name + source recorded, never invented) to a new model (Kiriko test-first, then Adri, Qhala) via the 21-job map; add a physics overlay (jiggle chains + ragdoll stagger) on top of the keyframed move; log the move on that model. | Move plays on the new model with no twisted arms / backwards knees; chain trace measured (freq ±20%, amp ±25%, settle ±30%); phone-size model plays it too. |
| ragdoll-wrestler: `buildRagdoll()` (Matter.js bodies + constraints), "Jiggle Tower" scene, drills 02 (Wiggle 2 spring), 03/07 (cloth/softbody), 04 (ragdoll lab) | Drills and a demo scene, not shipped lab code. Touch: Hammer.js tap / double-tap / press-hold / drag / pinch / 2-finger pan / swipe + OrbitControls. | Port the drill logic as real PWA modules: jiggle-tower → jiggle lab test scene; ragdoll drill → ragdoll lab with BalancePolish + FootPlantIK (already re-implemented as `local/pullin/lab-ragdoll-helpers.js`, procedural test only); touch layer → `local/pullin/lab-touch.js` merged into `lab/lab.js` following the claim rule. | Procedural test replaced by a real-model test: tap = poke, hold = grab, pinch = zoom, all firing on a real model; ragdoll fall + balance recovery logged, not just a drill page. |
| M-Hero-Simulator: `applyActiveRagdoll()` (spring system, not rigid joints), BalancePolish, FootPlantIK, GrappleMatrix (Rapier spherical slam joint, removed after 600 ms), JointMotors, PoseTuneEngine | Small ragdoll concept in a large game file; ~50 root patch/fix scripts are NOT to be copied. Touch: twin joysticks (nipplejs). | Re-implemented helpers only (already done for BalancePolish + FootPlantIK in pull-in 1–6, procedural test). Real version: grapple hold = a timed joint (600 ms pattern) + release with momentum; joint motors drive a recovery pose; balance polish runs every frame during a stagger, not just on idle. | Stagger test: COM drift 0.5 triggers stagger with pelvis impulse and torque (already the procedural pass values); real-model test: drift → stagger → foot plant → recover, with no foot sliding. |
| Funnel / rod: Physique Lab `lab/lab-funnel.js` (SoftFunnel mass-spring funnel, HardCylinder rod: gravity fall, floor bounce −0.4, friction 0.8, aperture ring, spawn/gravity controls) + `lab/lab-softbody.js` (XPBD port) | Full port, already in the repo — NOT a separate repo to pull. Phone UI for it is a new panel (`local/pullin/funnel-rod-sim.js`, Node sim only: rod falls, bounces 3 times, settles at y=0.350). Real finding: repo funnel spring is heavily damped (vertex 1.0 → 0.677 over 100 s at defaults). | Rendered phone funnel scene with the panel wired to the real lab controls; rod as a CONTACT IMPULSE source for reaction clips (rod hits body → chain response, R02/R06); funnel spring retuned only with Jay's confirmation (physics patches are never auto-applied). | Rod bounce count + settle height logged in the rendered lab, not just Node; rod-contact reaction trace measured on a real model. |
| Physique Lab jiggle lab (Verlet rope, chains breast/butt/thigh/belly/hair/tail/skirt, defaults stiffness 60, damping 1.4, gravity −9.8) + softbody lab (XPBD, stiffness 12, damping 0.12, pressure 0.8, low-poly proxy cage) | Labs exist; softbody on a loaded character is NOT verified (lab is a standalone blob); profiles are defaults; morph targets stripped from shipped GLBs (face falls back to bone-scale only). | Per-character measured profiles: run Tests 1–5 from `physique-lab-visual-tests.md` on one real model, store stiffness_base/tip, damping_base/tip, mass, stretch, angle limit, collider radius, volume target, substeps, drive coupling — not one "softness" slider. Softbody cage applied to a loaded character, volume change logged. | Test 1 (pendulum) + Test 2 (bounce) logs on a real model, before/after profile, with numbers panel visible; volume change at max squash within ±10% (volumetric) / ±5% (firm). |
| Blender lane: `blend-physics-playground/scripts/setup_jiggle_bones.py` (Wiggle 2 recipe: stiffness 800→60, damping 3.0→0.4 root→tip, base bone locked) + Gravity Collider | Recipe verified on a 5-bone test armature in Blender 5.2 (values read back exactly). Wiggle 2 simulation NOT verified in 5.2: the addon (bl_info: Blender 4.0) printed KeyError traces for wiggle_gravity / wiggle_chain on enable. Gravity Collider: documented step only. | Scrub/bake ONE chain in Blender 5.2 and measure its swing; if the tip does not swing, fall back to Blender 4.x for Wiggle 2 and record that as the working version. Bake the measured chain to keyframes so the exported GLB/FBX carries finished movement. | Baked chain trace: 2–4 visible oscillations (soft) / 1–2 (firm), settle ±30%, no drift after settling. A values-only run is NOT a simulation pass. |
| Physique Lab gesture demo (`lab/gesture-vr-demo.html`, landed) | 2D canvas stand-in figure, drag orbit, pinch, swipe pose cycle walk → dance → idle → jump, tap jiggle dot, long-press menu, gyro, WebXR check, cardboard. NOT a real model, never phone-tested. | Merge the gesture engine into the real Three.js lab (claim rule in `lab/lab.js`), replace the stand-in with a real loaded model, then run Jay's phone test list (drag, pinch, 2-finger pan, tap dot, double-tap reset, long-press menu, swipe pose, flick impulse, gyro, WebXR status). | Phone test log: every gesture fires on a real model on Android; tap zones in cardboard mode re-measured per eye (current tap map is full-width only, approximate in cardboard). |
| Western Heart face: 20-param face-morph manifest + presets, runtime 10-morph driver (`faceRig.js`, auto-blink, `setExpression`), photo-to-fighter STUB backends only | Face research/specs, not a live service. Spectrum plan exists (FACS 46 AUs A–E, ARKit 52 shared sliders, calibration A=0.15, B=0.35, C=0.55, D=0.80, E=1.00, anime exaggeration 1.0–2.0 on selected sculpted keys only). | Apply the spectrum to a real model: per-key clipping tests at 1.0/1.5/2.0, recorded safe maximum per key; MediaPipe Face Landmarker (on-device) as capture path A; one dominant expression at a time, stepped decay, never snap to neutral. | Face clip plays on a real model with no broken keys; reaction clips R14 (breath/laugh secondary) drive face sliders + body reaction together, logged as (type, placement, intensity, duration, sudden, count). |
| Life-sim prototype: clock → schedule → needs → Smart Object → relationship → mood/face → save (plan + `local/life-sim/clock-needs.js`, tests passed, web-lab only) | Clock/needs core tested (4 schedule blocks, 5 needs 0–100 clamped, critical <25 overrides schedule). Steps 1, 3–8 remain plan-only; no Unreal town. | Schedule calls real clips: clock → activity → walk to Smart Object (Mixamo walk + walk-stop) → use it (sit/stand/eat/work clip) → needs change → face/mood change → save record. Yarn Spinner dialogue only, not Ink. | A full in-game day runs in the web lab: every schedule block plays a real clip, needs move as logged, no clip pops at transitions (R09/R13). |

## (C) Own-build reaction spec — 15 physics reaction clips

Build these ourselves, on a real model, from the 21-job map + physics
chains. No clip below is a copy of a game animation, and no clip below
is claimed built until its test log exists. Order: R01–R05 first
(smallest, most testable), then R06–R10, then R11–R15.

Format per clip: Trigger → Primary motion (21 jobs) → Secondary
physics motion (chains / softbody) → Measurable test → Rig / map note.

- R01 — Single-chain tap poke. Trigger: tap on one jiggle dot
  (pointer, in the jiggle lab). Primary: no bone-job travel; the
  tapped chain's root job holds, neighbouring jobs hold at rest.
  Secondary: that one chain (breast / butt / thigh / belly / hair /
  tail, per dot) displaces and settles as a damped spring.
  Test: Test 1 pendulum on that chain only; 2–4 oscillations (soft),
  settle ±30%, other chains move <10% of the tapped chain's peak.
  Rig: any Rigify / MHX / Genesis / VRM model with that chain mapped;
  chain root = the job it hangs from (e.g. chest → breast chain).
- R02 — Firm poke / double-tap impulse. Trigger: double-tap or a
  rod/prop contact at moderate speed. Primary: hips + chest shift
  away from the contact by a small, fixed amount, then return; arms
  trail by one frame group. Secondary: all chains on the contact side
  overshoot together, then settle out of phase (Test 5: two distinct
  FFT peaks, not lockstep). Test: amplitude ±25%, settle ±30%, no
  clipping into the body proxy (Test 4: 0 frames beyond 1–2 mm margin).
  Rig: canonical 21 + extra chains; contact proxy = sphere/capsule
  on the contacted job, never the render mesh.
- R03 — Side impact stagger. Trigger: Mixamo stagger / hit base +
  a physics impulse from the side. Primary: hips shift, spine/chest
  recoil, head trails, feet plant then take one recovery step
  (FootPlantIK: slow slide grips, fast slide left alone).
  Secondary: chains lag the recoil by phase, then settle; softbody
  proxy squashes on the impact side and recovers. Test: stagger
  triggers at COM drift ≥0.5 (procedural pass values: pelvis impulse
  and torque logged); drift <0.3 does NOT stagger; settle ±30%.
  Rig: Mixamo stagger retargeted via the 21-job map, then physics
  overlay — the overlay is the reaction, the clip alone is not.
- R04 — Knockdown, ragdoll fall, and get-up. Trigger: large impulse
  or a fight KO move. Primary: hips drop to the floor, limbs trail
  under gravity, body rests, then a get-up clip (Mixamo get-up base)
  returns to stand. Secondary: during the fall, chains are driven
  by the ragdoll (active-ragdoll spring, not rigid joints); on
  landing, softbody squash + rebound (Test 2). Test: volume change
  at max squash ±10% (volumetric) / ±5% (firm); rebound ratio in the
  profile band; rest height within ±5%; zero floor penetration.
  Rig: ragdoll helpers (BalancePolish + FootPlantIK) + GrappleMatrix
  timing pattern (joint held, then released with momentum).
- R05 — Jump landing squash + bounce. Trigger: jump base clip
  landing (Mixamo jump + land). Primary: hips fall, knees/ankles
  bend on landing, feet land flat, no sliding. Secondary: chains
  continue downward after the body stops, then rebound upward and
  settle; softbody squashes on impact, bulges sideways, rebounds.
  Test: Test 2 numbers (squash ratio, rebound ratio, contact time,
  bounce count); feet flat at landing, no sinking through the floor.
  Rig: 21 jobs + chains; landing is the test, the jump itself is
  just the setup.
- R06 — Bounce / rebound loop. Trigger: a body or prop dropped onto
  a floor collider at a fixed height, or a funnel/rod bounce.
  Primary: hips bounce with decreasing height. Secondary: chains
  bounce out of phase with the body; each bounce is smaller than
  the last. Test: rebound height ratio logged per bounce; bounce
  count matches the profile band; body returns to rest height
  ±5%; no tunneling at 60 fps. Rig: any model; this is the
  calibration clip for a profile's damping (more damping = fewer
  bounces).
- R07 — Stretch and recover. Trigger: pull a chain tip to 120% of
  rest length, hold 0.25 s, release (Test 3 setup). Primary: the
  pulled job holds while stretched, then returns. Secondary: the
  chain snaps back, overshoots slightly, settles at rest length.
  Test: max stretch 120%, final length within ±5% of rest,
  overshoot <15% (firm) / <30% (soft), recovery time ±30%.
  Permanent elongation >5% FAILS. Rig: chain tip job + its chain;
  stretch must never be left at 1.0 with no restoring stiffness.
- R08 — Flick / spin impulse with decay. Trigger: flick gesture
  (>0.8 px/ms, >60 px, from the gesture demo) or a spin input.
  Primary: hips/chest rotate with a decaying spin; feet plant.
  Secondary: hair/tail chains swing outward with the spin, then
  decay slower than the body (different frequency = Test 5 pass).
  Test: spin decays to rest with no perpetual motion (>5 s FAILS);
  chain FFT peak differs from body rotation frequency; amplitude
  capped by the chain angle limit near resonance (no blow-up).
  Rig: 21 jobs for the spin; hair/tail extra chains are the test.
- R09 — Pose transition with momentum (walk → idle → dance →
  jump cycle, but REAL). Trigger: swipe pose change in the lab.
  Primary: the current clip crossfades to the next with hips
  travel and foot placement preserved — no pop at the cut, no
  foot sliding, no hips teleport. Secondary: chains carry momentum
  across the transition (they do not reset to rest at the cut).
  Test: last frame → first frame continuity logged (hips, feet,
  hands); chain trace is continuous across the cut; loop check
  passes. Rig: every clip in the cycle retargeted to the same
  21 jobs first; a transition between two unretargeted clips
  is NOT a pass. (The gesture demo's swipe cycle is the stand-in
  version of this clip — same cycle, real model, real clips.)
- R10 — Contact slide / press, no clipping. Trigger: drag a soft
  body slowly across a body proxy, then press and slide (Test 4).
  Primary: hips/spine shift to follow the drag, hands/arms follow
  the contact point. Secondary: the surface deforms around the
  proxy, slides without sinking, separates cleanly. Test: 0 frames
  with penetration beyond the 1–2 mm margin; no self-intersection
  persisting after separation; push-out distance logged.
  Rig: proxy spheres/capsules on the contacted jobs, visible in
  debug view; render mesh is never its own collider.
- R11 — Dance groove secondary motion. Trigger: a simple social
  dance loop (Mixamo dance base, in-place). Primary: hips, chest,
  legs, arms loop cleanly, feet touch the floor, no sliding.
  Secondary: chains move at the dance beat but lag it (phase
  difference, not lockstep), with amplitude following the profile
  ratio (Test 5: amplitude ratio ±25% of profile ratio).
  Test: two distinct FFT peaks (body beat vs chain response);
  loop point has no pop in hips/feet/hands. Rig: dance base
  retargeted to 21 jobs; chains added by physics only.
- R12 — Sustained stagger / balance recovery. Trigger: repeated
  small impulses or an off-balance gait (zombie/shamble base).
  Primary: hips sway, feet step to recover, arms counter-swing,
  balance polish runs every frame (not just on idle). Secondary:
  chains oscillate continuously but never grow unbounded near
  resonance (angle-limit cap). Test: balance recovery logged per
  step (COM drift → stagger → foot plant → recover); amplitude
  stays bounded; no resonance blow-up. Rig: BalancePolish +
  FootPlantIK on a real model, tested against a KO/ragdoll fall,
  not just idle.
- R13 — Sit / stand transitions with weight shift. Trigger:
  schedule activity change (life-sim: walk → sit → eat → stand).
  Primary: hips lower/raise, knees/ankles fold/unfold, spine/chest
  lean to keep balance, feet stay planted. Secondary: chains
  settle into the new pose (sitting chains compress, then settle;
  standing chains rebound). Test: feet do not slide or sink
  through the chair/bed; hips travel is smooth, no teleport;
  chain trace settles ±30% after the transition. Rig: chair-height
  match logged per Smart Object; a chair clip reused on a bed
  without re-matching FAILS.
- R14 — Breath / laugh secondary motion. Trigger: idle breathing
  or a laugh base (Mixamo laugh: chest/head do the work, hips/legs
  still). Primary: chest/spine/head move in a small, slow loop.
  Secondary: chains follow the chest at low amplitude, in phase
  with breathing, never amplified by retarget. Face: FACS/ARKit
  sliders move with the same event (one dominant expression,
  stepped decay, never snap to neutral). Test: chain amplitude
  stays small and stable over a long loop; face sliders logged
  with the body event as (type, placement, intensity, duration,
  sudden, count). Rig: chest job drives chains; face keys are
  per-model clipping-tested (see §B face row).
- R15 — Grapple hold and release. Trigger: a hold input (M-Hero
  GrappleMatrix pattern: Rapier spherical slam joint, removed
  after 600 ms). Primary: two bodies (or body + prop) are held
  together for the timed window, then released with momentum;
  arms/hands hold the contact point during the window.
  Secondary: chains compress during the hold, then rebound on
  release. Test: hold duration logged (600 ms pattern, not
  indefinite); release velocity matches the hold momentum;
  no joint left attached after release; no clipping during the
  hold. Rig: joint motors + balance helpers; single-character
  fallback (hold-in-place) is logged as a fallback, not as a
  two-person clip.

Top 10 reaction clips, in build order (the first 10 of the 15):
R01 tap poke, R02 firm poke, R03 side stagger, R04 knockdown +
get-up, R05 landing squash, R06 bounce loop, R07 stretch-recover,
R08 flick spin decay, R09 pose transition with momentum, R10
contact slide no-clip. (R11–R15 follow once R01–R10 pass on one model.)

## (D) What is still missing / blocked

- SmutBase downloads: Batch 3 retry FAILED 2026-11-02 17:00 CST
  (45 min): Videl 102.15 MB — North America free server timed out,
  Europe said currently unavailable / overwhelmed; Da'ree 278.27 MB
  — CDN timeouts (ams4/na2.files.open3dlab.com). Remaining 8 batch-3
  models not attempted. Next step: retry single-file, one at a time,
  after the CDN clears, Videl first — NOT in parallel.
- SmutBase page re-read: blocked in this session (direct fetch
  policy). Embedded animation lists for §A1 are therefore NOT
  verified and must be checked in-file after download. Do not
  present a SmutBase row as "has clip X" until its .blend Actions /
  NLA tracks are listed.
- Sketchfab: sign-in blocked (all approved Sketchfab downloads),
  plus email confirmation needed for the restricted / NSFW filter.
  Sketchfab rows in §A2 are list-only from public search snippets.
- TeraBox: first and second shares blocked on login. Second share
  (single Wolf zip) was sent a Google sign-in instruction; its
  outcome is still pending in this task's parent thread.
- Daz 3D: login rejected for the saved account; Daz lane needs
  either the correct Daz login or a new Daz account — never a
  password in chat. Daz content is per-product licence in any case.
- BlendSwap: sign-in required for primaries #10 (anthro).
- Mixamo: Adobe ID sign-in is the user's step. No Mixamo clip was
  downloaded, no Adobe credential was collected, stored, or used
  here. Mixamo terms at download time govern each clip.
- Licence discrepancies to re-check at download: Kiriko and Lily
  (CC BY vs CC BY-NC-ND across checks), Qhala (CC BY-NC vs
  CC BY-NC-SA, file size 111.65 MB vs 1.32 GB), Kiriko file size
  (198.97 MB vs 1.45 GB), Lily file size (1.58 GB vs 1.12 GB).
  Do NOT resolve a discrepancy by picking the friendlier licence.
- Blender: Wiggle 2 simulation not verified in Blender 5.2
  (KeyError on enable); fallback is Blender 4.x, to be recorded
  when tested. MPFB addon is NOT local (only the 268 MB system
  assets zip); MPFB generation is NOT done.
- Unreal / Aura: no .uproject game project, no Editor run, no Aura
  output. Aura is Windows/macOS only; Lyra Content is not in
  GitHub (see the Lyra fix note in the parent thread).
- Real-model proof: no §C reaction clip has a test log on a real
  model yet. Astra's animated GLB on disk (see §A1 note) is not a
  substitute for that log.
- Paid / closed animations: Virt-A-Mate, Koikatsu game files,
  Honey Select 2, LoversLab/Nexus packs — PATTERNS ONLY, never
  their files. A "teardown" of those would be copying, so it is
  excluded by design. Their patterns (morph sliders, physics
  chains, tag-based animation packs) are already documented in
  the full-stack doc and are re-implementable through Blender /
  Physique Lab only.

## Next steps, in order

1. In-file check, smallest first: Jessy .blend (already on disk)
   → list Actions / NLA / pose library → record real animation
   names, or record "none" honestly.
2. Retarget ONE Mixamo base (stagger) to Kiriko test-first via the
   21-job map; add R03 physics overlay; log the test.
3. Build R01 + R02 on that same model (tap poke, firm poke) —
   smallest reactions, most testable, phone test follows.
4. Single-file SmutBase retry (Videl first) after CDN clears;
   in-file animation check on arrival, before any profile change.
5. Sketchfab / TeraBox / Daz / BlendSwap sign-ins, only when Jay
   provides them through the normal sign-in flow — never bypassed.
6. R04–R10 in order, each with a test log, each confirmed by Jay
   in a lab preview before its profile is applied to any other model.
