# W18 REPORT — NATIVE-PACKS CLEAN-ROOM SPEC + OPEN FINDINGS (CEILING Phase 3)

**Lane:** W18 · **Date:** 2026-11-16 · **Workdir:** `~/workspace/_ceiling-100-20261116/build/w18-native-packs/`
**Status:** SPECIFICATION + findings lane — no video proof owed for a spec; every claim grounded in a file read, paths cited.
**PR:** #211 — branch `w18-native-packs-20261116`, merged 2026-11-16T21:30:08Z, merge commit `a35c73c21a882a60ed0e698245704a676178e5cd`. All 4 payload files read back from main by sha256 — ALL MATCH (see checkpoint).

## D-MAP §7 per-item reporting (one block per item wired)

### Item: Native-packs clean-room spec → all models / NATIVE PACKS layer
**Pulled in:** nothing — this is a specification, not a pull. Public behaviour studied from the paid products' own store pages (read this lane, 2026-11-16 ~21:25 UTC): DAZ Genesis 3 & 8 Face Controls ($50.95, SKU 78485), DAZ Ultimate Natural Bend Morphs ($29.95, SKU 64807, 98 morphs), Superhive Auto-Rig Pro ($50.00 Full; Lite $25 carried from R6), RenderHub BG3D Riley ($19.99, 40 morphs / 23 JCMs), Mustard3D Diffeomorphic outfit guide, RenderHub intenzo Clothes/Hair/Softbody pages ($20.00 each, v1.1).
**Built ourselves:** `NATIVE-PACKS-CLEAN-ROOM-SPEC.md` — three buildable specs in original text: (A) own FACS drivers (AU inventory from the CMU table, per-model AU→bone driver table, 50-expression preset library, phoneme/viseme set, acceptance tests incl. AU 13/14 cheek-tent link); (B) own 98-morph-class corrective set (five public categories, staged knee drivers, keyed shins, manual hip/thigh corrections, BioGearZ3D per-character pattern); (C) own corrective-shape-key tooling (three original-code Blender tools: corrective-keys, secondary-controllers, joints-fans).
**Why this split:** the paid tools are methods reference only (owner order, program law). Their *public behaviour* — what controls exist, what categories they cover — is the spec input; their *values* (morph deltas, driver curves, add-on code) are never studied, because studying them would require the paid artefact. Our numbers are derived from our own models' measurement instead.
**PR:** #211 — branch `w18-native-packs-20261116`, merged 2026-11-16T21:30:08Z, merge commit `a35c73c21a882a60ed0e698245704a676178e5cd`.
**Proof video:** none owed — a spec has no rendered output. Proof is the spec's own testability: every acceptance test in the spec is checkable by the build lane (neutral/isolation/range tests for A; bend/knee-staging/clothing tests for B; round-trip/volume/export tests for C).
**Remaining gap:** the three specs are unimplemented — the build lanes (Spec A after W2, Spec B after Spec C Tool 1 + W12, Spec C startable now) own implementation + proof videos. FSMP decision still owed to the parent (not decided here).
**Licence note:** paid references proprietary DAZ store licence (Face Controls, Natural Bend) / "multiple licenses" per Superhive (Auto-Rig Pro — R6 recorded GPL; both logged, build lane to confirm at lucky3d.fr). Spec text is original; nothing paid is redistributed. Free references: CMU FACS table (public), OpenFACS MIT, ARKit-52 (spec), Blender/Rigify GPL, Diffeomorphic GPL-2.0-or-later.

### Item: R6 §7 O1 intenzo Clothes Simulation Plugin → defect 3 (DAZ-side collision) / clothing-fit
**Pulled in:** nothing (paid, $20.00, methods reference only).
**Built ourselves:** verification + ranking (this lane). Page read in full this lane.
**Why this split:** paid RenderHub product; its public behaviour (real-time inertial/pendulum cloth, hybrid full-surface Genesis mesh projection + anatomical capsule collision over pelvis/hips/glutes/thighs/chest, Bake Timeline / Bake Frame to Morph, 5 fabric presets, published slider defaults) is the methods reference for defect 3's collision model and for clothing-fit. Our own-build answer is already landed: W8/W9 XPBD core (PR #209) + Blender cloth.
**PR:** #211 (verification record in `OPEN-FINDINGS-W18.md`, finding W18-1).
**Proof video:** none (spec/findings lane).
**Remaining gap:** licence NOT STATED on the product page as fetched — verify RenderHub standard terms before any shipped use. No pull proposed.
**Licence note:** intenzo / RenderHub, proprietary, $20.00, v1.1, DAZ Studio 4/6/6.26+; licence not stated on page.

### Item: R6 §7 O2 intenzo Hair Simulation Plugin → hair physics (Kiriko/Megami hair)
**Pulled in:** nothing (paid, $20.00, methods reference only).
**Built ourselves:** verification + ranking (this lane). Page read in full this lane.
**Why this split:** paid RenderHub product; public behaviour (root-anchored pendulum hair, polygon/card + spline/strand support, Stay Outside head/neck/shoulders/chest, bake to morph, 5 presets, published defaults) is the methods reference for hair physics. Kiriko's hair is 84% of her file's verts; Megami v25 is 79% hair — hair sim is a W17 follow-up, not a pull.
**PR:** #211 (finding W18-2).
**Proof video:** none.
**Remaining gap:** licence NOT STATED on the product page as fetched. No pull proposed.
**Licence note:** intenzo / RenderHub, proprietary, $20.00, v1.1; licence not stated on page.

### Item: R6 §7 O3 SmutBase platform → per-model re-pull route
**Pulled in:** nothing.
**Built ourselves:** re-verification (this lane): web search for the three SmutBase models returned zero SmutBase results — per-model project pages remain NOT-LOCATED. No project UUIDs in repo records.
**Why this split:** the platform exists (FETCH-VERIFIED by R6); the per-model pages cannot be found by search. In-repo intake copies remain the pullable copies.
**PR:** #211 (finding W18-3).
**Proof video:** none.
**Remaining gap:** project UUIDs needed from the western-heart intake records before any re-pull can be attempted. Login requirement for downloads NOT established — not claimed.
**Licence note:** per-project licences (CC0 / CC BY / CC BY-NC-ND / CC BY-SA across our models).

### Item: R6 §7 O4 Mustard3D Diffeomorphic outfit guide → clothing-fit (Adri/Kiriko/Megami)
**Pulled in:** nothing (free docs).
**Built ourselves:** re-verification (this lane): guide re-read in full — Diffeomorphic workflow confirmed (Morph Loader Pro → Easy Import → MHX/Rigify conversion → Transfer Shape Keys with search terms `pJCM`, `FBM`, `PBM`, `Glut`, `Breast`, `SCR`, `SG`; Blender 4.5+; DAZ Studio 6 free registration).
**Why this split:** the guide is free public documentation — it is the procedure, not a product. It is READY TO WIRE: the clothing-fit procedure for W12/W14.
**PR:** #211 (finding W18-4).
**Proof video:** none.
**Remaining gap:** none on the guide; the gate is the DAZ base .duf (LOGIN-GATED, same as W0's remaining gap).
**Licence note:** guide text, free docs (mustard3d.eu).

### Item: R6 §7 O5 Diffeomorphic 5.2.0 → Adri/Kiriko/Megami
**Pulled in:** already landed — W0, PR #200 (GPL-2.0-or-later, LICENSE verified at pull).
**Built ourselves:** nothing further in W18.
**Why this split:** closed by W0. No W18 action.
**PR:** #200 (merged 2026-11-16T16:54:01Z).
**Proof video:** n/a (W0's record).
**Remaining gap:** live G8F import counts blocked — no G8F .duf/.dsf on disk; free base ships only with a DAZ Studio install (LOGIN-GATED). Same gap as W0's report.
**Licence note:** GPL-2.0-or-later (LICENSE file read; GitHub metadata NOASSERTION — both logged).

### Item: R6 §7 O6 Genesis 8.1/9 FACS out of the box → migration consideration
**Pulled in:** nothing.
**Built ourselves:** carried verdict (R6, FETCH-VERIFIED as a forum statement, second-hand — not DAZ's own page).
**Why this split:** G8.1/G9 carry FACS built in; G8 needs Face Controls (P5). No migration proposed; recorded so a later round can weigh G8-vs-G9 for new pulls.
**PR:** #211 (finding W18-6).
**Proof video:** none.
**Remaining gap:** none — a consideration, not a gap.
**Licence note:** n/a (finding).

### Item: R6 §7 O7 BioGearZ3D per-character-JCM method pattern → Spec B method
**Pulled in:** nothing (paid RenderHub characters, methods reference only).
**Built ourselves:** re-verification (this lane): BG3D Riley listing re-read — 40 total morphs, 23 specialised JCMs, keyed shins, 2 manual hip/thigh corrections, centerline smoother, projection morph, feet correction, hairline morph, flex control; "carefully sculpted in zBrush and are never duplicated"; $19.99. Pattern adopted into Spec B §B.2 (per-character sculpt, keyed shins, manual corrections).
**Why this split:** the method (per-character JCM set, sculpted per body) is public on the listing; the morphs themselves are paid and never pulled.
**PR:** #211 (finding W18-7).
**Proof video:** none.
**Remaining gap:** none — the pattern is folded into Spec B.
**Licence note:** BioGearZ3D / RenderHub, proprietary, $19.99 (Riley).

### Item: R6 §7 O8 Ryselle-Chan free OW2 Kiriko outfit → mis-pull guardrail + clothing-fit method
**Pulled in:** nothing.
**Built ourselves:** carried verdict (R6, FETCH-VERIFIED listing text) + durable guardrail in `MIS-PULL-GUARDRAILS.md`.
**Why this split:** free DeviantArt download, but for the WRONG character (Overwatch Kiriko). Its only legitimate use is as a clothing-fit method reference (Transfer Utility) and as proof of the name collision. Never apply its morphs/shape to our Kiriko.
**PR:** #211 (finding W18-8 + guardrail G-1).
**Proof video:** none.
**Remaining gap:** none — a guardrail, not a gap.
**Licence note:** free download (DeviantArt, Ryselle-Chan); not a pack for our Kiriko.

### Item: R6 §7 O9 DAZ Studio 6 + Genesis 9 → later-round consideration
**Pulled in:** nothing.
**Built ourselves:** carried verdict (R6, FETCH-VERIFIED, June 2026 review).
**Why this split:** DAZ Studio 6.25 ships Genesis 9 unified base mesh, bundled dForce, bridges to Blender/Unreal/Unity. The G8 platform is previous-generation; no G9 migration is proposed here.
**PR:** #211 (finding W18-9).
**Proof video:** none.
**Remaining gap:** none — recorded for a later round.
**Licence note:** proprietary DAZ; app free.

### Item: NEW O10 intenzo Softbody Simulation Plugin → defects 1+3 (flesh-region authoring)
**Pulled in:** nothing (paid, $20.00, methods reference only). Found by this lane while verifying O1/O2 — NOT in R6.
**Built ourselves:** verification + ranking (this lane). RenderHub page read in full: v1.1, $20.00, user-marked soft-tissue regions (belly/chest/hips/glutes/any part), lag/spring/sag, Stay Outside, clothing follow, Bake Timeline / Bake Frame to Morph, presets Light/Soft/Heavy/Firm, published defaults (Soft, stiffness 0.25, damping 0.50, sag 1.00 cm, max offset 10 cm, region weight 0.50, edge blend 0.50, skin gap 1.00 cm). Collision with floor/props/other objects is NOT part of this version (page states it).
**Why this split:** its region-mask + edge-blend + bake-to-morph design is the DAZ-side statement of the same architecture our preset schema v1 + W7/W8-W9 already build. It is the methods reference for the flesh-region authoring UI in W17. No pull.
**PR:** #211 (finding W18-10).
**Proof video:** none.
**Remaining gap:** licence NOT STATED on the product page as fetched. No pull proposed.
**Licence note:** intenzo / RenderHub, proprietary, $20.00, v1.1; licence not stated on page.

### Item: R6 §0.2 P8 101 Expression Library + P10 Big Girl Morphs → prices closed
**Pulled in:** nothing (paid, methods reference only).
**Built ourselves:** verification (this lane). P8: DAZ store page read in full — **$20.95**, 101 expressions in 10 categories + 30 mouth partials + 15 eye partials, one-click + dials. P10: DAZ store page read in full — **$20.95**, SKU 51269, KASY, corrective JCMs for thighs/arms on heavy morphs, cellulite/stretch-mark presets, shape presets.
**Why this split:** both were NOT-RANKABLE in R6 for price only; both prices are now FETCH-VERIFIED. They remain methods reference only (expression-library architecture for Spec A; heavy-body corrective reference for Spec B).
**PR:** #211 (findings W18-11, W18-12).
**Proof video:** none.
**Remaining gap:** none on price/contents. P9 (IG 100 Useful Expressions) and P11 (anatomical elements/Pro bundles) remain NOT-RANKABLE with exact reasons (see OPEN-FINDINGS-W18.md W18-13, W18-14) — Renderosity original price/licence not established (reposts login-gated); Pro-bundle price not established (mechanism verified).
**Licence note:** proprietary DAZ store licence, $20.95 each.

### Item: D-MAP §8 open findings → status roll-up (this lane)
**Pulled in:** nothing.
**Built ourselves:** status update per item (see OPEN-FINDINGS-W18.md §2): SmoothNet checkpoints — RESOLVED as run-contract by W5 (PR #203: checkpoint AIST-VIBE-3D verified by the lane, 11,103,523 B; weights NOT in repo). Rapier JS soft bodies past 0.21.0 — still 0.21.0 per W8/W9 (PR #209); re-check owed, no change. Jolt head-to-head — Phase 3, W9 follow-up, unchanged. Blender 5.3 self-collision — UNCONFIRMED, unchanged. HuMoR (404), HMP (unfetched), GVHMR (NOASSERTION), CBP LICENSE (to confirm), FSMP `btSoftBody` sub-claim (UNVERIFIED), fTetWild licence (UNVERIFIED — not re-verified by this lane), Move.ai / RADiCAL-Flow Studio / Kinetix / MotionGPT3 / Plask ToS / DeepMotion $ amounts — all carried unchanged, browser-gated, exact reasons in D-MAP §8.
**Why this split:** W18 closes what it verified and carries the rest with exact reasons — no verdict upgraded without a fresh read.
**PR:** #211 (OPEN-FINDINGS-W18.md §2).
**Proof video:** none.
**Remaining gap:** the carried items above — each names its own gate (browser check, licence read, or version re-check).
**Licence note:** as recorded per item in D-MAP §8.

### Item: Mis-pull guardrails → durable record
**Pulled in:** nothing.
**Built ourselves:** `MIS-PULL-GUARDRAILS.md` — Overwatch Kiriko ≠ our Kiriko; Outer Worlds Parvati ≠ our Megami/Parvati; plus same-name traps (Mae Okyra $10 STL, Ryselle OW2 outfit, DAZcharm OW2 morphs, CP DAZ Parvati Holcomb, Face Transfer v1-vs-v2, GFC-numbering trap, Big Girl / 101 Expression Library identity).
**Why this split:** R6 flagged the two collisions; this lane makes them a durable record with the identity check every future pull lane must run (character → author → base → source file, in that order).
**PR:** #211.
**Proof video:** none.
**Remaining gap:** none — a guardrail, not a gap. Enforcement is a lane-briefing job (parent/coordinator), not a code gate.
**Licence note:** n/a.

## Decisions owed to the parent (NOT decided by this lane)

1. **FSMP GPL-3.0-vs-clean-room** (Option A accept GPL-3.0 for the physics module vs B clean-room reimplement, reusing only the XML format + loop contract) — gate BEFORE W10. This spec records both options wherever FSMP is touched and marks the decision owed. (STACK-RANKED §5 A4; program CHECKPOINT.)
2. **Living-log fold-in PR coordination** (REALISM-STACK.md §11, v1.3→v1.4) with the queue chat's coordinator — `OPEN-FINDINGS-W18.md` is paste-ready in the living-log format, but this lane opens NO fold-in PR. (Program CHECKPOINT; task brief.)
3. **#5 spot record discrepancy** — already RESOLVED by measurement (TOP-FIVE-RANKING.md, PR #204: Megami #5, Da'Ree alternate #5). Carried here only so no lane re-opens it: the MEMORY.md entry ranking Da'Ree 5th is superseded; parent owns MEMORY.md.

## Verification log (this lane's own reads, 2026-11-16 ~21:25 UTC)

| # | Source | Verdict |
|---|---|---|
| V1 | renderhub.com/intenzo/clothes-simulation-plugin-for-daz | FETCH-VERIFIED (full page; $20.00 v1.1) |
| V2 | renderhub.com/intenzo/hair-simulator-plugin-for-daz | FETCH-VERIFIED (full page; $20.00 v1.1) |
| V3 | renderhub.com/intenzo/softbody-simulation-plugin | FETCH-VERIFIED (full page; $20.00 v1.1; NEW find) |
| V4 | mustard3d.eu/docs/import-daz-outfits/ | FETCH-VERIFIED (full guide re-read) |
| V5 | renderhub.com/biogearz3d/bg3d-riley-for-genesis-8-and-8-1-female | FETCH-VERIFIED as method ($19.99; 40 morphs / 23 JCMs) |
| V6 | daz3d.com/genesis-3--8-face-controls | FETCH-VERIFIED (full page; $50.95 SKU 78485) |
| V7 | daz3d.com/ultimate-natural-bend-morphs-for-genesis-8-female | FETCH-VERIFIED (full page; $29.95 SKU 64807; 98 morphs) |
| V8 | superhivemarket.com/products/auto-rig-pro | FETCH-VERIFIED (full page; $50.00 Full) |
| V9 | daz3d.com/big-girl-morphs-for-genesis-8-female | FETCH-VERIFIED (full page; $20.95 SKU 51269) |
| V10 | daz3d.com/101-expression-library-with-dials-for-the-genesis-8-female | FETCH-VERIFIED (full page; $20.95) |
| V11 | SmutBase per-model search (Vielra / Mae Okyra / Da'Ree on smutba.se) | NOT-LOCATED re-confirmed (zero SmutBase results) |

Carried verdicts (not re-fetched): CMU FACS table + OpenFACS (R8); Rigify faces + glTF export rules (R6/D-MAP); Diffeomorphic v5.2.0 (W0 PR #200); W5/W6/W7/W8-W9 reports (PRs #203/#207/#206/#209); TOP-FIVE-RANKING (PR #204).

## Files in this PR (additive only, new files under `docs/build-a-bitch/ceiling/w18/`)

- `NATIVE-PACKS-CLEAN-ROOM-SPEC.md` — Specs A (FACS drivers), B (98-morph-class correctives), C (corrective-shape-key tooling) + shared clean-room rules.
- `W18-REPORT.md` — this file (D-MAP §7 format).
- `OPEN-FINDINGS-W18.md` — ranked open-findings list in living-log format (W18-1…W18-14 + D-MAP §8 roll-up), paste-ready for REALISM-STACK.md §11. NO fold-in PR opened by this lane.
- `MIS-PULL-GUARDRAILS.md` — durable mis-pull record.

## Sources

- Program: `research/R6-per-model-packs.md` (§0.2 P5/P6/P12, §7, §9.6, §10), `research/STACK-RANKED.md` (§5 A2, §6, §7), `research/DRIVER-MAP.md` (§7, §8, §9, §10), program `CHECKPOINT.md`, `docs/build-a-bitch/TOP-FIVE-RANKING.md` (PR #204).
- This lane's reads: V1–V11 above.
