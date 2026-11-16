# Grokbot reconcile — verified local findings (2026-11-05)

Work dir: `~/workspace/grokbot-reconcile/`
Scripts: `measure_glb_motion.py` (GLB clip measurement, no Blender), `top_movers.py`
Raw data: `motion-batch1.json`, `motion-batch2.json`, `motion-batch3.json`

Method: GLB JSON+BIN parse. Rotation channels measured as max quaternion angle
between any two keyframes (degrees); translation as max displacement (m).
"Over 1deg" = rotation channels changing >1°. Arm/leg/spine splits by node name.
Parent's Qhala probe (upper-arm angle vs torso vertical, sampled over the clip)
remains the decisive T-pose test — quaternion totals include axial twist.

## Local measurements (staged/workspace copies — NOT the repo; repo side pending)

### Qhala
- `integrated-rebuild/models/Qhala_complete.glb` (30,880,812 B, skins 1463+774):
  `QHala_AUTHORED_LIFE_v01`, 6.0 s, 4396 ch. 107/1463 rot ch >1deg, max 107.85deg.
  Top movers: DEF-bip_spine_0 107.85deg, DEF-bip_spine_1 87.46deg (SPINE TWIST),
  eye MCH/DEF 33.27deg, ORG-bip_UpperArm 29.22deg, IK poles 39.36deg.
  Parent probe: upper-arm angle 88.8-105.4deg from torso vertical at every sampled
  time (T-pose), hands at shoulder height 6 s. VERDICT: bones move (spine twist +
  eyes), but the pose stays T-posed — "real bone motion" as alive/idle motion: NO.
- "226 bones": NO local file has a 226-joint skin (seen: 1463, 774, 624, 246, ...).
  `base-build-slice/qhala.glb` is byte-identical to Qhala_complete.glb.
  Leading hypothesis: logical Rigify pose-bone count vs 1463 DEF joints — UNRESOLVED
  pending repo inventory (repo child). Pond's original rig is 224 bones — close to
  226 but a different model; do not conflate.
- Lighter Qhala files, NO CLIPS (Grokbot claim 4, lighter file: CONFIRMED locally):
  `land-push-work/repo/examples/qhala/Qhala.glb` (3,531,852 B, skins 1463x8, NO CLIPS),
  `missing-favorites-work/qhala/qhala_phone.glb` (67,346,196 B, NO CLIPS),
  `missing-favorites-work/qhala/qhala_phone_fixed.glb` (29,317,240 B, NO CLIPS).

### Adri
- `integrated-rebuild/models/Adri_phone.glb` (85,331,312 B, skin 727):
  `AUTHORED_idle_60`, 2.5 s, 2183 ch. 1/728 rot ch >1deg, max 2.29deg (rig root only).
  VERDICT: FROZEN — matches our audit and Grokbot claim 3. CONFIRMED.

### Kiriko
- `integrated-rebuild/models/Kiriko_phone.glb` (45,569,364 B, skin 624):
  `AUTHORED_idle_60`, 2.5 s, 1874 ch. 1/625 rot ch >1deg, max 2.29deg. FROZEN clip
  EXISTS — Grokbot "both Kiriko files have no clips" is FALSE for this file.
- But FIVE other local Kiriko files have NO clips (Grokbot TRUE for these):
  `kiriko-phone-local/kiriko_phone_baked.glb` (246), `kiriko_phone_textured.glb` (246),
  `land-push-work/repo/examples/kiriko/Kiriko.glb` (246),
  `land-push-work/repo/examples/kiriko/Kiriko_full.glb` (246),
  `no-regen-work/kiriko_phone_full.glb` (624, 140,996,100 B).
  If Grokbot looked at Kiriko.glb + Kiriko_full.glb (the repo examples pair), its
  claim is exactly right for those two. Repo inventory will say which Kiriko files
  are actually IN the repo.

### Real bone motion — Grokbot CONFIRMED (local files)
- Lae'zel `real-model-demo-v2/laezel_real.glb` (418 joints): `BG3 Female Rig.001|Scene`,
  5.0 s, 23/417 rot ch >1deg. Top: Shin 110.63deg, ForearmBend 90.89deg, Hand 82.60deg,
  ShldrBend 72.40deg, Foot 63.39deg, ThighBend 50.63deg. Genuine full-body action.
- Melanie `failed-unverified-2026-11-03/exports/melanie_phone.glb` (436 joints):
  `LBF RIGAction`, 4.25 s, 129/436 rot ch >1deg, max 123.21deg (hand IK). Real action.
- YeahGal `all-models-work/phone-glbs/yeahgal_phone.glb` (74 joints): `AnonRigAction`,
  1.0 s, 29/74 rot ch >1deg, max 156.06deg (Wrist/Elbow/Hand/Head). Real motion.
- YeahBoy: identical numbers to YeahGal (same action).

### Grokbot's "real motion" — CONTRADICTED by local files (repo versions may differ)
- Build-A-Bod `all-models-work/phone-glbs/buildabod_phone.glb` (174 joints): NO CLIPS.
- GoldenThumbs `hold-none-work/phone-glbs/goldenthumbs_phone.glb` (706 joints):
  `AUTHORED_idle_60`, 4.0 s, 1/707 rot ch >1deg, max 2.29deg — FROZEN (root only).
  `blender-top3-work/exports/golden-thumbs-rigified.glb`: NO CLIPS.
- Studio Female `hold-none-work/phone-glbs/studio_female_realistic_phone.glb`
  (706 joints): NO CLIPS.
- Astra `all-models-fix/astra/astra_fixed.glb`: `PoseLib` 0.208 s, 301/1099 rot ch
  >1deg, max 178.91deg, tr max 8.4183 m — but PoseLib is a POSE LIBRARY (poses packed
  as keyframes), NOT playable motion. `AUTHORED_idle_astra` 1.292 s: 63 ch >1deg,
  max 7.67deg (small sway). `Armature_Astra` / `.001`: 0 ch >1deg (static poses).
  Grokbot's "Astra's PoseLib clip" as real motion: MISLEADING — poses, not motion.
- Ann `hold-none-work/phone-glbs/ann_phone.glb` (485 joints): idle FROZEN (1 ch,
  2.29deg) BUT `rig_fist` 0.417 s, 36/485 rot ch >1deg, max 95.52deg — a real short
  fist action. Ann HAS real motion in one clip.

### Frozen / no clip — Grokbot CONFIRMED (local files)
- Kasumi, Conduit, Chun-li Summer, Daldri (static), Jessy (4 clips, all 0.0 s,
  1 ch each — empty), Rahkasa, Spooki phone: NO clips (or empty).
- Spooki `all-models-fix/spooki/spooki_fixed_idle.glb`: `AUTHORED_idle_spooki`
  1.292 s, 0 rot ch >1deg (max 0.05deg), 1 tr ch 0.4973 m — root bob only. Frozen.
- Madelyn `cleanui-test/examples/madelyn/Madelyn.glb`: `Control RigAction` 0.0 s,
  0 ch >1deg — empty action. Scarlett: NO CLIPS. Pond (shipped 52-bone): NO CLIPS.

### Names with NO files on this machine
- Piranha Plant: no files (no .glb/.blend/.md record outside transcript noise).
- Essi: no files. Poppy: no files.
- Lily / Nasira / Torin: no files of any kind.
- Ann: EXISTS — `browser_downloads/sess-1454347494/...-15-Ann_v1.11_Public.blend`
  + `hold-none-work/held-back/ann_v111_repaired.blend` + `ann_phone.glb`.
  Grokbot "Ann not on this machine": WRONG for this machine (may mean its clone).

### Original blends on this machine
- 272 .blend files (excl. Blender install + kiriko-here-work Blender 4.2.3).
  Originals present: Qhala (117 MB), Adri (355 MB), Kiriko (28 MB), Daldri (108 MB),
  Kasumi (350 MB), Melanie (355 MB), Chun-li (.rar), Conduit (.rar), Lae'zel (675 MB
  blend + FUTA zip), Ann (45 MB), YeahGal/YeahBoy, Rahkasa, HTST, milking machines,
  + Toybox originals + work blends. Grokbot "Original blends ... not on this machine":
  WRONG for this machine (may mean its clone / the repo, which holds no .blends).

### 10 SmutBase environments
- CONFIRMED absent: 0 of 10 downloaded, 0 URLs recovered
  (`finish-everything/props/environments-manifest.json`,
  `toys-environments-queue-2026-11-03/queue.json`: environment_downloaded 0,
  environment_not_downloaded 10, environment_urls_recovered 0).
  5 named: Infected_Heart Boxing Ring / Concert Stage / Sandy Beach / Stony Beach,
  Mucki's House (C4D). 5 unnamed slots. Grokbot claim 6 (environments): CONFIRMED.

## URL-todo (claim 9) — what it actually says
- File: `~/workspace/hold-none-work/url-audit/all-urls-todo.md` (372 lines; identical
  copy at `all-downloads-100-push/docs/all-urls-todo.md`).
- Counts: 200 tracked entries; 28 downloaded; 172 not yet downloaded (13 failed +
  159 not started); 49 URLs recovered verbatim, 151 URL NOT RECOVERED; 77 unnamed
  batch slots (Batch I 11 + L 60 + M 6) not counted in the 200.
- "GLBs repo-landed: **0** — every phone GLB is device-only" + "The only repo GLB
  files are the 8 already-in-repo models in `examples/`" + GLB rule: binary GLBs
  cannot go through the repo's UTF-8 snapshot push, so phone GLBs stay device-only.
- Update to this file waits on the repo-side count (repo child): only correct it
  with verified numbers.

## Repo side — DONE (child agent a9077561, 2026-11-05 ~14:06 UTC)
- HEAD re-verified: main `e008a96` — matches parent record. Nothing pushed/merged/closed.
- **GLB count CONFIRMED: 84 files, 823,182,860 B (~785 MB)** at HEAD, by full
  recursive tree walk (1,491 files). `search_code extension:glb` returns 0
  (code search doesn't index binaries). Full list:
  `repo-glb-inventory.md` in this dir.
  Breakdown: 40 named characters, 16 content/props, 13 examples/toys,
  8 examples/props, 3 animation-library rigs (business_man, kaykit_knight,
  ual_standard), 3 scene pieces, 1 environment (town-square-lot).
  21 of the 40 character entries explicitly cite SmutBase in their licence
  field; the rest name a SmutBase creator, another licence, or "licence not
  recorded" — per-file SmutBase provenance NOT re-proven for all 40.
- **Essi, Poppy, Piranha Plant EXIST in the repo** (NOT on this machine):
  `examples/essi/Essi.glb` 12,701,728 B; `examples/poppy/Poppy.glb`
  11,290,196 B; `examples/piranha-plant/PiranhaPlant.glb` 20,382,992 B.
  Grokbot CORRECT that these exist in its clone; our "no files on this
  machine" stands — the files live in the repo, not on this VM.
- **Ann is NOT in the repo** (no examples/ann in the 84). Ann exists only on
  this machine (blend + phone GLB). Lily / Nasira / Torin: in NEITHER the repo
  NOR this machine.
- **Kiriko "0 animations" — RESOLVED, Grokbot CORRECT for the repo files.**
  Repo Kiriko files are `examples/kiriko/Kiriko.glb` (27,063,092 B) and
  `Kiriko_full.glb` (39,333,284 B) — both measured NO CLIPS locally from
  byte-identical copies, and PR #50's md says 0 animations on main bytes.
  Our audit's "1 frozen clip" was `Kiriko_phone.glb` (624-joint, staged,
  NOT in the repo). Different files, both verdicts true.
- **Qhala "226 bones" — RESOLVED, threshold artifact, NOT alive motion.**
  Re-ran the measurement on the local byte-identical `Qhala_complete.glb`
  with PR #50's exact metric (skin joints only, any quaternion component
  changing >1e-4 between any two keyframes): **226 — reproduced exactly.**
  Same metric on Adri: **0 — reproduced exactly** ("Adri's only clip moves
  0 bones"). So Grokbot's 226 is what PR #50's meter reports, and it is
  consistent with our numbers: 107 joints move >1deg, 339 joints move
  >0.0057deg, 226 joints move >1e-4 by component. The 226 includes joints
  moving ~0.01deg — micro-motion, not life. The tiebreaker stands: parent's
  arm-angle probe (88.8-105.4deg from vertical, hands at shoulder height
  6 s) + top movers (spine twist 107.85deg dominates) = T-POSE clip with a
  moving label. "Real bone motion" as alive/idle motion: NO.
- **Build-A-Bod / GoldenThumbs / Studio Female "real motion" — UNRESOLVED,
  likely a different-file effect.** Repo holds DIFFERENT files from the ones
  I measured locally: `examples/buildabod/buildabod_phone_clip.glb`
  (1,682,040 B), `examples/goldenthumbs/goldenthumbs_phone_clip.glb`
  (876,948 B), `examples/studio-female/studio_female_clip.glb` (3,531,488 B)
  — note the `_clip` suffix. My local measurements were on
  `buildabod_phone.glb` (NO CLIPS), `goldenthumbs_phone.glb` (frozen idle),
  `studio_female_realistic_phone.glb` (NO CLIPS). The connector cannot read
  GLB bytes, so the `_clip` files' clips were NOT independently verified.
  PR #50's roster-truth JSON (15 HAS_REAL_MOTION on main bytes) was read by
  the child but its per-file list was not enumerated in the handoff. NEXT
  STEP: byte-level read of the 3 `_clip` files (gh CLI with connector auth,
  or a download route) through `measure_glb_motion.py` before citing either
  way. Do NOT claim Grokbot right or wrong on these three yet.
- **PR #50's body contradicts its own branch — the big flag.** Body says
  "Not done: retargeting real clips onto Adri, Kiriko…" — but the branch
  contains 21 GLBs with a retargeted UAL `Idle_Loop` clip injected
  (`Idle_Loop__retarget_ual`, 2.5 s, 17 skin joints moving): Adri, both
  Kirikos, Daldri, Conduit, Kasumi, Chun-li Summer, Jessy, Rahkasa, Essi,
  Poppy, Orn, BioFemale, Succubus, MrSmith, KirillVolkov, Wolf werewolf,
  Scarlett, Megami, Menajerii, Chatur (14 NO_CLIPS + 7 FROZEN before;
  original frozen clips dropped via `--drop-frozen`). The 15/13/28/2/26
  split is the PRE-injection verdict set; the JSON records it as
  `previous_verdict`. Merging #50 would silently replace 21 shipped GLBs
  with binary-patched versions — a change the PR body never discloses
  (the todo update in the same PR does disclose it). Method tension: #49
  sanctions retargeting a real clip onto a rig "and export again" (re-export
  from Blender); #50's injection is a binary GLB patch of a generic UAL
  idle, not a re-export from the original blends. Parent decision, not
  something the repo resolves.
- **PR #48 vs #49 direct conflict if both merge:** #48's Adult Studio
  defaults to Madelyn with "embedded GLB clip if present, else procedural
  breath/sway". Madelyn has 0 clips on main (NO_CLIPS), so shipped behavior
  is exactly the breathing-as-only-life #49's pin forbids. #50's todo notes
  Madelyn was deliberately NOT injected ("maps 20/20 but Blender proof
  shows arms still in T-pose, so not shipped").
- **PR #50 unlisted items:** `retarget_inject.py`, `sync_catalogs.py`, a
  committed `__pycache__/*.pyc`, the all-models-100-todo progress section,
  the 21 GLB replacements. Stale notes: branch models.json still says Adri
  "85,331,312 B" / Kiriko "27,063,092 B" (main sizes) while `measured.bytes`
  holds branch sizes.
- **Overlap with staged local work:** #48 touches `lab.js`,
  `lab-mainmenu-v2.js`, `lab-boot.js`; #50 regenerates `content/models.json`
  / `models-data.js` / `on-disk-models.json` — expect merge conflicts with
  staged island/lust/favorites edits to those files. #50's Blender lane
  overlaps favorites-source-fix (Adri/Pond clean, Qhala_complete crashes
  stock importer on shape-key weight anim, Kiriko meshopt-blocked) but ships
  Blender-check files only for Adri + Pond. Top-100: no conflict (additive).
  #49's pin would override local AGENTS.md/SOUL.md and constrain the
  favorites-source-fix QA-guard approach — accept deliberately or not at all.
- **Stacking:** #50's base is #49's branch (cannot merge without #49);
  #48 and #49 both based on main HEAD e008a96. #48's tests pass (verified
  by running, 10/10). #50's other-repo/local-disk claims (UnrealEngine
  5.8.2, Lyra 5.3, Blender sha256, wt-sweep2/ashlane/oss-anim-staging
  counts) NOT verified in this pass.

## URL-todo correction — DONE 2026-11-05
- File `~/workspace/hold-none-work/url-audit/all-urls-todo.md`: counts line
  now reads 84 GLBs at HEAD e008a96 (823,182,860 B), with the route caveat
  (direct git/API push, NOT snapshot push — the snapshot-push limit still
  stands); GLB-rule section carries a dated correction noting the "8
  already-in-repo models" line is stale and listing the 40 characters.
  The staging copy at `all-downloads-100-push/docs/all-urls-todo.md` was
  NOT edited (push snapshot — sync it when that package next moves).
- Repo copy `docs/all-models-100-todo.md` on main: all model boxes still
  unchecked despite 40 character GLBs landed; SmutBase-toys box ("1 of 14
  downloaded, 13 remaining") stale — 13 toy GLBs + AnalHook are in the repo.
  PR #50 modifies that file (3,782→4,874 B) with a progress section.

