# Physics wiring — what is actually wired, per model

Plain words first: the app already has physics solvers that work on their
own (jiggle chains, softbody, Rapier). Wiring a model means hooking THAT
model's bones to those solvers, with numbers measured on that model.
Almost none of that per-model measuring has happened yet. This file says
so, model by model, instead of claiming it.

## The shared pieces (already in the app, not per-model)

- **Bone map:** `docs/ik-retarget-map.json` — 21 main jobs (hips, spine,
  chest, neck, head, shoulders, arms, hands, legs, feet) plus extra chains
  (breast, butt, thigh, belly, hair, tail, ears). One map per rig type
  (Rigify, Mixamo, VRM, Unreal Manny/Quinn) — the map itself is prep,
  not a measured run on each model.
- **Jiggle defaults:** stiffness 60, damping 1.4, gravity −9.8, size 0.5–2.5.
  Categories: breast, butt, thigh, belly, hair, tail, skirt.
- **Softbody defaults:** XPBD stiffness 12, damping 0.12, pressure 0.8,
  proxy cage + volume target. Softbody on a loaded character is NOT verified.
- **Rapier:** standalone solver + lab-integration code passes its own Node
  tests (poke claims within 42 px, poke tip moves 0 → 0.316, settles step 23).
  Real-model bone lookup was verified on Astra only
  (`breast.L/R`, `Butt.L/R` exist and are skinned). Rapier in the served
  lab is a bridge that starts OFF — see `docs/wireup-status.md`.
- **Fight profiles in the app:** Pond, Ryusan, Tobi, Menajerii, Megami,
  Chatur have profiles + movesets in `content/profiles/` and
  `content/movesets/`. Those profiles are build defaults, NOT measured
  on the models. Scarlett and Madelyn have no profile at all, and their
  skin textures are broken in the repo files.

## Per verified on-disk model — physics status

| Model | Bone map hooked? | Jiggle chains | Softbody | Moving test, measured? | Verdict |
|---|---|---|---|---|---|
| Lae'zel (BG3) | Map exists for BG3 rig type in prep only — NOT hooked to this file's bones | NOT MEASURED | NOT MEASURED | REAL clip excerpt (frames 1–150) shown in a demo page, clay, no textures — NOT a physics run | NOT WIRED. Closest to ready: real clip + phone-candidate body. Needs: bone lookup, phone version, jiggle profile, Jay preview. |
| Astra (Valorant) | Rapier bone lookup only (breast/butt bones exist) | NOT MEASURED — solver exists, no per-model numbers | NOT MEASURED | AUTHORED keyframes only, timed to Tobi move data — NOT original motion, NOT a physics run | NOT WIRED. Needs: real clip or authored reaction built + measured, phone render test. |
| Jessy 2.0 | NOT HOOKED | NOT MEASURED | NOT MEASURED | No clip at all (7 actions, all 0 frames) | NOT WIRED. Needs: clip, phone version, profile. |
| Adri v5.2 | NOT HOOKED | NOT MEASURED | NOT MEASURED | No clip at all | NOT WIRED. Heavy (204k polys) — phone version first, before any physics numbers mean anything on a phone. |
| Kiriko Blacked | NOT HOOKED | NOT MEASURED | NOT MEASURED | No clip at all | NOT WIRED. Heavy (184k polys) — phone version first. Note: this is NOT the original Kiriko Jay picked as test-first; that file is not on disk here. |
| Build-A-Bod Female 1.3 | NOT HOOKED | NOT MEASURED | NOT MEASURED | No clip at all | NOT WIRED. Best small candidate (21,556 polys) — rig is simple, good first phone + jiggle test subject, once a clip exists. |
| GoldenThumbs | NO BONES — nothing to hook | NOT POSSIBLE yet | NOT POSSIBLE yet | No clip | NOT WIRED. Rig it first (move Rigify joints to the mesh's real joints, then re-measure weights — the scale-only test failed). |
| Blender Studio bases | NO BONES — nothing to hook | NOT POSSIBLE yet | NOT POSSIBLE yet | No clip | NOT WIRED. Pick one female mesh, then rig it. |
| MPFB | NO CHARACTER — add-on not local | NOT POSSIBLE yet | NOT POSSIBLE yet | No clip | NOT WIRED. Get the add-on itself first. |
| All other on-disk files (props, textures, shaders, unreported-batch files) | NOT HOOKED | NOT APPLICABLE for props/textures/shaders | NOT MEASURED | NOT DONE | NOT WIRED. Props go to the Props & Scenes lab by physics class (rigid / soft / container / fracture) once their class is checked in-file — that check has not been done for these new props. |

## What "100% wired" needs, per model — the checklist Jay confirms

1. File verified on disk (size + opens in Blender) — DONE for the 25 files
   in `docs/batch-inventory.json`, and only for those.
2. Bare-skin base + rig checked in the file itself — DONE for none of the
   new models as a full check; partial rig counts exist for 8 models above.
3. Phone version (hero ≤ 50,000 triangles, 1K textures) — DONE for none.
   Closest: Lae'zel body (25,367 polys) and Build-A-Bod (21,556 polys),
   both still need their own phone render test.
4. Bone map + profile, with numbers measured on that model — DONE for none.
   Profiles in the app for the 6 fighters are defaults, not measurements.
5. Moving scene test, measured (frequency ±20%, amplitude ±25%,
   settle ±30% vs the reference; hard fail on explosion, endless wobble,
   clipping, volume loss, stretch over 5%) — DONE for none on a real model.
   Standalone solver tests pass on their own; they are not real-model runs.
6. Jay preview confirmation, per character — DONE for none of the new models.
   Suggested physics numbers are never auto-applied; Jay confirms them
   in a lab preview first.

## Bottom line

- **0 new models are 100% wired.** Saying otherwise would be fake.
- The solvers are real and tested on their own. The per-model wiring is
  the work still owed, and it starts with the phone version + a clip for
  Lae'zel (real clip) and Build-A-Bod (small, simple), then a measured
  jiggle run (reaction R01, tap poke, first) on one of those, with Jay
  previewing it before the numbers are kept.
