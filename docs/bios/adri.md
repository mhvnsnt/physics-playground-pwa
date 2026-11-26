# Adri — measurements from the model itself

Plain note: this character is fictional. These numbers are measured from the 3D model's own geometry, for simulation realism in Physique Lab. They are not real-person medical data, and the weight is an estimate from mesh volume, not a weighed scale reading.

Measured from: `/home/hatch/workspace/bare-base-work/adri/adri_bare.blend`
Bare-base variant used for measurement; original is Adrii_v5.2.blend
Note: the body mesh list for this run also included small accessory meshes (Necklace, Pantie, Pastie). They may add a small amount to bust/hip, so treat those two numbers as upper estimates.
Scale note: Units treated as metres.
Body mesh used: Adri Mesh, Bottom, Bottom.001, Necklace, Pantie, Pastie

## Measurements (American units first)

- Height: 5 ft 11.4 in (181.3 cm for reference only)
- Bust: 30.6 inches
- Waist: 30.4 inches
- Hip: 54.5 inches
- Thigh: 33.8 inches
- Hip to ankle length (rig distance, not a tape inseam): 38.8 inches

## Ratios

- Bust-waist ratio: 1.01 (bust divided by waist)
- Waist-hip ratio: 0.56 (waist divided by hip)

## Weight estimate

- About 131 pounds (59.6 kg). Density range gives 127-140 pounds (57.5-63.5 kg).
- Method: body volume measured from mesh cross-section slices, times a standard human body density range of 950 to 1050 kilograms per cubic metre (central value 985). Allow about plus or minus 20 percent on top of that for the mesh method itself, because stylised meshes, multi-layer body meshes, and arms in some slices all shift the volume. This is not a scale reading.
- Mesh volume used: 0.0605 cubic metres.

## Not measurable from this mesh

- neck circumference: Neck slice did not give a clean loop in this mesh. Not guessed.
- shoulder width: Shoulder bone heads in this file sit near the spine, so bone distance is not shoulder width, and the shoulder slice merges with the arms. Not guessed.

## How these numbers were measured, in plain language

- Bust: the widest cross-section around the chest, at the chest bone height, measured as a loop around the body mesh only, arms left out.
- Waist: the narrowest cross-section between the chest and the hips, found by checking slices across that whole band and taking the smallest clean loop.
- Hip: the widest cross-section around the hips and buttocks, found by checking slices across the hip band and taking the largest clean loop.
- Height: feet to top of head on the body mesh, in a standing rest pose.
- Hip to ankle length: hip bone height minus ankle bone height, from the model's own rig. This is a rig distance, not a fashion tape inseam (which starts at the crotch, below the hip bone), so it reads longer than a tape inseam.
- Research basis, summarised: standard body measurement points (bust at the fullest chest point, waist at the natural waistline, hip at the widest buttock point) as used in standard anthropometry guides; waist-hip ratio is waist divided by hip, with lower ratios generally in the commonly cited healthy range for women (around 0.85 or below in World Health Organization guidance) — that range is a general health reference for real people, not a target for a fictional model; body volume and density estimation follows the standard approach of volume times density, with human body density near that of water (about 985 kilograms per cubic metre on average, ranging roughly 950 to 1050 depending on body fat and muscle). Sources named, not copied at length: World Health Organization waist circumference and waist-hip ratio guidance, standard anthropometry measurement practice, and standard body density references.

## Source blend — loss, correction, recovery (2026-11-26)

- **ADRI SOURCE BLEND — DELETION RECORD CORRECTED (2026-11-26, parent-verified):** Adrii_v5.2.blend (355,696,902 B, 557 shape keys, 727-bone rig) was verified on disk 2026-11-05 (`docs/favorites-source-fix/AUDIT.md`, size match) and first noted gone 2026-11-08. The Nov 8 note's "removed in past cleanups" was a lane's ASSUMPTION, not a logged fact — corrected: no lane, worker, or person is named in any record. The disk-cleanup-log has NO entries Oct 21–Nov 23, so the Nov 5–8 deletion window is entirely unlogged. Probable cause (not proven): disk-pressure cleanups. The guard that blocks unstored deletes landed Nov 17 — AFTER the loss. Verified 2026-11-26: no Adrii file anywhere on disk; surviving squishyfx adri.blend + adri-3b.blend carry ZERO shape keys (Blender parse).
- **GIT HISTORY CHECKED, NOT A RECOVERY ROUTE (2026-11-26 ~09:26 CST, parent-verified):** GitHub commits API for `real-model-demo-v2/_adri/Adrii_v5.2.blend`: 0 commits ever touched that path; the blend was NEVER in the git tree. Correction (owner 2026-11-26 ~09:30 CST): the 100MB limit was NEVER the reason it couldn't be saved — files bigger than 100MB go in as SPLIT PIECES in releases (the standard pattern: AT chunks, tools archive, Megami source release). A 355MB file can't be committed as one tree file, but it could absolutely have been staged as split release pieces, and nobody did it. THE REAL CAUSE (owner correction): the intake pipeline landed served GLBs but NEVER staged source blends — the team KNEW on Nov 9 (PR #107) the 557 keys lived ONLY in that blend and still nobody staged it. Cause-fix: stage ALL source blends (S2 Tier 0 batch-2/3 + 21 missing variants) into repo releases with the game-loads-from-repo done-state.
- **ADRI — RECOVERED (2026-11-26 ~10:12 CST, parent-verified by Blender parse):** adri_bare.blend in clouddog-storage release `ppw-work-bare-base-work-20261115` — 355,690,613 B, sha256 `b84e5690431723b6fc1825171e21236c54d919143ad8542b795d2b069da24ebc`. Adri Mesh 556 named shape keys (source audit said 557; names file has no Basis, so the 1-key gap is almost certainly the audit counting Basis). All 146 face keys from `work/adri-face-keys/keys.json` present, 0 missing. 234 facs_ keys; TOTAL 1,458 keys across meshes (Bottom 70, Dress 150, Eyelashes 66, Necklace 60, Pastie 556). Full name list: `~/workspace/_adri-recovery-20261126/adri_bare.blend.keys.txt`. Remaining work: stage as the Adri source in a PP release + wire morphs into the shipped Adri build so the game loads them from the repo (owner's corrected done-state). TeraBox sweep / SmutBase re-pull / face-keys parts hunt now backup-only.
- **OWNER RESTATEMENT (2026-11-26 ~09:24 CST, on the Adri loss):** "I always tell u to get everything into the repo and game and so it loads on game without needing the file outside the repo multiple times." Recovery done-state CORRECTED per this: not just "file found in a release" — Adri's 557 morphs must be wired into the shipped Adri build so the game loads them from the repo with no outside file. (A 355MB blend cannot live in the git tree — GitHub 100MB limit — so the repo's store for it is a GitHub Release on the repo, same as the Megami source release; the served GLB with morphs baked in is what the game loads.)

- **ADRI — RECOVERY COMPLETE EXCEPT THE MERGE (2026-11-26 ~12:54 CST, coordinator-verified by independent parse of the PR-branch file):** adri_bare.blend is the source of record — all 5 candidates parsed (adri_walk, v454, v301: Adri Mesh 556, TOTAL 1458, FACS 234, byte-identical name lists; adri_work/motion: Adri Mesh 136 / Pastie 556). The audit's "557" counted Basis — proven across five files (556 named + Basis = 557 blocks). Served build: Adri-final.glb 16,141,532 B, 556 named morphs on Adri Mesh = 10,008 morph targets (556 × 18 prims), targetNames byte-identical to source key list, 727 bones, 3 clips exact vs old build, 19 images, 15 materials, POSITION count unchanged (no decimation), Khronos validator 0 errors (old build fails on clearcoatRoughnessFactor 1.45; this build clamps to 1.0). Source release adri-source-20261126 on PP repo (blend + MANIFEST + SHA256SUMS, pull-back sha verified, licence UNRECORDED). PR #305 OPEN, mergeable, branch adri-morphs-20261126, commit 81751d0d, 3 files (Adri.glb, models.json, models-data.js). CI never ran (runner oracle-ppp OFFLINE) — judgement merge, not green. NOT PROVEN: live in-game morph driving (Chromium dead VM-wide, runner offline) — needs owner's eye/playtest after merge. Flags: served build is Adri-Mesh-only (other 5 keyed meshes are hidden wardrobe pieces; all 1,458 keys preserved in source release); 3 clips merged back by name from old GLB (0 actions in source blend); 4 materials rewired in-memory to source node-graph images; materials 18→15 (dedup); GoldenPalace_WetMap orphan not carried (unreferenced in HEAD too). Owed: owner's #305 merge call, then playtest; after merge, full readback of every payload file from main. Cause-fix follow-up (stage ALL source blends, S2 Tier 0 + 21 missing variants) queued as a separate program, not started. Checkpoint: ~/workspace/_adri-recovery-20261126/CHECKPOINT.md; disk 80.1% → 76%.
