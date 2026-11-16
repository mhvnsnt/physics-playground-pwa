# Grok handoff synthesis — read from the real branch files (2026-11-05)

Read directly from PR branches via the GitHub connector (read-only; nothing
merged, closed, or modified). Branches: #50 `feat/source-first-roster-and-dcc`
(HEAD `7d48d2c2`, stacked on #49), #49 `docs/source-first-method` (HEAD
`b3742e89`), #48 `feat/adult-studio-player-first` (HEAD `e5344ed8`).
Repo main HEAD re-verified: `e008a96`.

Source docs read: `tools/roster/measure_glb.py`, `tools/roster/retarget_inject.py`,
`tools/roster/sync_catalogs.py`, `docs/roster-truth-2026-11-05.md` +
`.json`, `docs/model-inventory-2026-11-05.json`, `content/models.json`
(branch vs main), `WORKING-METHOD.md`, `AGENTS.md`/`SOUL.md` (#49 vs main
diff), `docs/BLENDER5-STACK.md`, `docs/UNREAL-LYRA-LANE.md`,
`docs/all-models-100-todo.md` (#50 vs main diff), `lab/lab-adult-studio.js`,
`lab/core/jiggle-engine.js`, `lab/core/studio-card.js`,
`tests/adult-studio.test.mjs`, `lab/lab-mainmenu-v2.js` (#50 vs main diff),
`docs/MASTER-OWED.md` (branch head). Prior reconcile: `RECONCILE.md`.

## 1. What Grok's work establishes

### Measured roster (the solid part)
- **84 GLBs, 823,182,860 B** at main HEAD, measured from real bytes by
  `tools/roster/measure_glb.py`. Method: parse GLB JSON + read every animation
  accessor; a clip counts as MOVES only if **>=3 skin joints change any
  rotation/translation component by >1e-4** between keyframes.
- Pre-injection verdicts (recorded in `docs/roster-truth-2026-11-05.md`):
  **15 HAS_REAL_MOTION, 13 FROZEN_CLIPS, 28 NO_CLIPS, 2
  MOTION_BUT_BROKEN_TIMES, 26 STATIC_PROP**. Rigged characters (>=40 joints):
  39 -> 12 moving, 8 frozen, 17 no-clip, 2 broken-times.
- Inventory: `docs/model-inventory-2026-11-05.json` — repo 84 GLB + 6 FBX +
  2 BVH; catalog 52 -> 84 entries (32 props/toys added). Local-disk counts
  in that file (`wt-sweep2`, `ashlane`, `oss-anim-staging`, Lyra clone) are
  Grok's box, not this VM — do not cite as our machine.
- **Corrections to our reconcile record (from Grok's own roster-truth doc):**
  the three `_clip` files ARE real motion — `buildabod_phone_clip.glb`,
  `goldenthumbs_phone_clip.glb`, `studio_female_clip.glb` all carry
  `AUTHORED_step_sway_loop` (2.833 s; 17 / 85 / 85 bones move). Grokbot was
  RIGHT on those three; the reconcile's "unresolved" is resolved.
  Piranha Plant has real clips already (`FlipMocap` 21.375 s, `UAL_Idle`,
  `UAL_Walk`). Essi/Poppy frozen (0 s actions).

### The meter's limits (read from the script + data, not assumed)
- The 1e-4 threshold counts **micro-motion**: Qhala's LIFE clip scores 226
  moving joints, but our arm-angle probe (88.8–105.4 deg from vertical,
  hands at shoulder height for 6 s, spine twist 107.85 deg dominating)
  still says T-pose. Both numbers are true under different definitions.
  The roster-truth doc's plain-words line ("Qhala_complete.glb really
  moves") overstates what the meter proves.
- **Ryusan edge case:** `CMU135_04_boxing` has `duration_s: 0.0` with
  `time_ok: true` and 69 moving joints — the unrounded duration is >0 but
  rounds to 0.0 (sub-millisecond span, 72 keys). The meter calls it
  HAS_REAL_MOTION; as playable motion it is a degenerate instant. Same
  family as Tobi/Lestya (`1e29 s` times -> MOTION_BUT_BROKEN_TIMES).
- **PoseLib counted as motion:** Astra's `PoseLib` (0.083–0.208 s, 274
  bones) is a pose library packed as keyframes, not playable motion, yet
  the meter scores it MOVES. Treat Astra's HAS_REAL_MOTION as
  poses-not-motion.
- **Small mismatch:** `content/models.json` (branch) select_note says
  Qhala's LIFE clip "moves 230 joints"; the roster-truth JSON says 226.
  Unresolved, minor — likely a counting difference across the two skins
  (1463 + 774 = 2237 total joints).

### Retarget injection (the method is sound; the disclosure placement is the issue)
- `tools/roster/retarget_inject.py`: world-space rest-delta retarget from
  `content/animations/ual_standard.glb` (Quaternius UAL, CC0) onto the
  target's OWN skin joints. Maps 20 body bones by name patterns
  (DEF- / Mixamo / Rigify / Daz); BLOCKS if <12 map. Root translation not
  transferred (in-place clip). Meshes, materials, textures, morphs, rig
  byte-preserved; only accessors/bufferViews/animation appended.
  Provenance recorded in the animation `extras` (source, method, mapped
  bones). `--drop-frozen` drops non-MOVES animations.
- **21 GLBs injected** with `Idle_Loop__retarget_ual` (2.5 s, 17 moving
  skin joints each): Adri, both Kirikos, Daldri, Conduit, Kasumi,
  Chun-li Summer, Jessy, Rahkasa, Essi, Poppy, Orn, BioFemale, Succubus,
  MrSmith, KirillVolkov, Wolf werewolf, Scarlett, Megami, Menajerii,
  Chatur (14 NO_CLIPS + 7 FROZEN before).
- **Disclosure EXISTS in two places on the branch:** `docs/roster-truth-2026-11-05.json`
  (each injected entry carries `previous_verdict`, `remeasured:
  "2026-11-05 after retarget_inject (UAL Idle_Loop)"`, `all_skin_joints`)
  and `docs/all-models-100-todo.md` (new "Progress 2026-11-05" section
  naming all 21 + the blocked list: Spooki 0/20 map, Wolf women's no skin,
  Baigo + Madelyn map 20/20 but Blender proof shows arms still in T-pose
  so not shipped, Qhala no invented clip, Lestya/Tobi broken times).
- **Disclosure does NOT exist in:** the PR #50 body, `content/models.json`,
  or `content/models-data.js`. The catalog a dev/player reads shows Adri
  as HAS_REAL_MOTION with no indication the clip was binary-patched this
  pass. `sync_catalogs.py` (which writes the catalog from the JSON) does
  not carry `previous_verdict` forward. That is the whole #50 flag,
  precisely stated.

### Source-first method pin (#49)
- `WORKING-METHOD.md` (new, 3,624 B) + a PINNED section in `AGENTS.md` +
  one bullet in `SOUL.md`. In one line: start from the player's first
  screen; fix the export from the original blend with real studio tools;
  never paper over a frozen/T-posed model with a JS breathing layer, a
  guard, or a character substitution. QA may measure and reject a bad
  export; it may not hide the character, mark them unplayable, or
  substitute breathing as the idle. Retargeting a real clip "and export
  again" is sanctioned — from Blender/Unreal, not as a binary GLB patch
  (that is the method tension with #50's injection).
- The pin names our local approaches explicitly as workarounds: "Muse's
  T-pose guard, 'not playable' labels, fallback-to-another-character, and
  a breathing driver covering a frozen clip are not fixes."

### Blender 5.2 + Unreal/Lyra lane
- `docs/BLENDER5-STACK.md` is the 10-piece funnel/soft-body stack
  (Blender 5 Geometry Nodes, glTF, Three.js WebGPU path, Rapier, Jolt,
  XPBD, meshoptimizer, KTX2, workers/WASM, WebGPU compute) — mostly
  pre-existing wiring, not a new 5.2 lane doc.
- The actual 5.2 pipeline is in `docs/UNREAL-LYRA-LANE.md`: original
  `.blend` -> official Blender 5.2.0 LTS (sha256 `96f6c181...c48`
  verified) -> `original_first_check.py` -> `bake_and_export.py` GLB ->
  (a) PWA `examples/<name>/` + `content/models.json`, (b) Unreal via
  `import_physique_glb.py` (stock Interchange import, own skeleton per
  character; retarget to Manny/Quinn via IK Rig + `docs/ik-retarget-map.json`).
- Unreal facts (verified via GitHub API per the doc): `mhvnsnt/UnrealEngine`
  private fork, branch `release`, 5.8.2; `mhvnsnt/Lyra` public fork,
  EngineAssociation 5.3, with Content; cloned for Unreal-only use to
  `/workspace/unreal/Lyra-5.3-UE-only` (2,816 .uasset + 3 .umap) **on
  Grok's box, not this VM**. `local/lyra-mobile/PhysiqueLabMobile.uproject`
  (EngineAssociation 5.8) + Target/Build.cs + module `.cpp` added this
  pass — **not compiled**. BLOCKED: no Unreal Editor on the box, ~12 GB
  free disk, 15 GB RAM; a UE 5.8 source build needs 100+ GB. Needs Jay's
  Windows machine/Launcher or a bigger build host. Open decision: run
  Lyra on 5.3, or upgrade a copy to 5.8.

### Adult Studio (#48)
- `lab/lab-adult-studio.js` (16,920 B) + `lab/core/jiggle-engine.js`
  (8,686 B) + `lab/core/studio-card.js` (6,806 B) + 3 JSONs
  (`content/studio/maker-schema.json`, `pose-library.json`,
  `expression-presets.json`) + `tests/adult-studio.test.mjs` (10 tests,
  verified passing by the reconcile run). Modifies `sw.js` (v56->v57),
  `lab-boot.js`, `lab-mainmenu-v2.js`, `lab-perf-boot.js`,
  `docs/fullstack-adult-10-wiring.md`, plus `lab/lab.js` (unlisted in the
  PR body — adds `adultstudio` to load order, exposes
  `ensureModel/selectModel/findModelByName`).
- Defaults to Madelyn (phone-sized, measured jiggle chains), Scarlett
  fallback. Header is honest: "Idle: play embedded GLB clip if present;
  otherwise a soft procedural breath" and "Procedural breath / sway when
  no clip — drives jiggle roots" (line ~393). Madelyn has 0 clips on
  main, so shipped behavior is breath-as-only-life. NOT DONE list in the
  header: clothing cross-combine UI, softbody XPBD auto-cage, full
  AnimationRuntime port, device-only favorites still need GLBs on disk.
- The 10-system wiring doc (`docs/fullstack-adult-10-wiring.md`, dated
  2026-11-02) is older context, not new #48 work: VaM/Koikatsu/HS2
  reference-only or partly wireable; contract = one bone map per rig type,
  jiggle chains breast/butt/thigh/belly/hair/tail/skirt, Verlet 60/1.4/-9.8,
  XPBD 12/0.12/0.8, phone hero <=50k tris.

### Living lobby (new head commit `7d48d2c2` on the #50 branch)
- `lab/lab-mainmenu-v2.js` diff (main -> branch): menu becomes a fixed
  LEFT glass rail (`top:12px; left:12px; bottom:12px; width:min(28vw,320px)`)
  — this is Jay's 2026-11-05 "menus small, to the LEFT" order,
  implemented. Boot text: "Live town under Invisible God. Characters
  live with real motion." Menu hint: "World stays visible. Default:
  Invisible God." Boot-start opens the Live World first (`openLabWorld`)
  so town + featured character sit behind the rail. Default selected
  character changed Adri -> Qhala. FAVORITES list rewritten with clip
  labels ("In the app · Idle_Loop__retarget_ual", etc.) — this replaces
  main's stale RESTORE-GLASS note claiming Adri/Kiriko are "NOT in the
  repo" (they ARE in the repo at HEAD per the 84-GLB inventory; the note
  was wrong about web-upload vs direct push).
- Studio button now opens Adult Studio with Madelyn when available, with
  a fallback to `openLabWorld()` — so the #50 branch already wires #48's
  entry point without #48 being merged (graceful fallback exists).
- The "3–15s real-GLB life cycle" timer itself was NOT located in
  `lab-mainmenu-v2.js` — it presumably lives in Live World v6 code, not
  verified in this pass.

### MASTER-OWED ledger (branch)
- `docs/MASTER-OWED.md` (82,793 B) on the #50 branch is our sweep's master
  list verbatim (335 entries, 321 open, 57 need Jay, 302 unowned, index
  418 = 271 tracked / 147 failed). Grok copied it in; it is not new
  Grok work.
- `docs/HANDOFF.md` and `docs/STUDIO-STACK.md` are on main too — not
  Grok's. `tools/roster/__pycache__/*.pyc` is committed on the branch
  (should not be).

## 2. Conflicts (all verified from the files above)

1. **#50 body vs branch (disclosure placement).** Body says retargeting
   is "Not done"; branch injects 21 GLBs. Disclosure exists in the JSON
   and the todo progress section, not in the body or the catalog. Merging
   as-is silently replaces 21 shipped GLBs with binary-patched versions
   in the eyes of anyone reading the PR or `content/models.json`.
2. **#48 vs #49 (breath-as-only-life).** #48 ships procedural breath as
   the idle for Madelyn (0 clips). #49 forbids exactly that. Decide #49
   before #48, or #48 must gate the Studio default behind a real clip.
   Note #50's todo already records Madelyn as deliberately NOT injected
   ("maps 20/20 but Blender proof shows arms still in T-pose").
3. **#49 pin vs our staged work.** Adopting #49 as written forbids the
   `pickIdleClip` T-pose guard, the Qhala `playable: false` roster row,
   and the select fallback to Adri. Our favorites-source-fix QA-guard
   approach would have to be reworked into "fix the export" only. This
   is Jay's decision, not ours to take alone.
4. **Method tension #49 vs #50.** #49 sanctions retarget + "export
   again" (Blender/Unreal re-export). #50's injection is a binary GLB
   patch of a generic UAL idle — not a re-export, not tracked mocap, not
   per-character motion. It satisfies #49's letter (a real clip on the
   rig) via a different route than #49 describes.
5. **File overlaps with staged local work.** #50 regenerates
   `content/models.json` / `models-data.js` / `on-disk-models.json`
   (conflicts with staged island/lust/favorites edits to those files);
   #48 touches `lab.js`, `lab-mainmenu-v2.js`, `lab-boot.js`,
   `lab-perf-boot.js`, `sw.js`; the #50 branch's `lab-mainmenu-v2.js`
   already contains living-lobby + Adult Studio wiring. #50 is stacked
   on #49 (cannot merge without #49). #48 is based on main `e008a96`.
6. **God-mode doc vs branch (resolved in the branch's favor).** Our
   god-mode design doc flags C1 (menu side: LEFT per Jay vs staged v2
   island UI bottom-right). Grok's branch implements LEFT. If #50's
   living-lobby approach is adopted, C1 is settled as LEFT and the
   staged v2 panel needs moving, not the other way round.

## 3. Adopt vs open decision

**ADOPT (no Jay decision needed; consistent with our standing rules):**
- `measure_glb.py` + roster-truth JSON as the measurement standard —
  with the meter's limits recorded alongside (1e-4 counts micro-motion;
  PoseLib is not motion; 0.0 s durations are degenerate). Keep the
  arm-angle probe as the tiebreaker for T-pose (it already decided Qhala).
- `retarget_inject.py` as a tool — method is sound, provenance-recorded,
  own-rig, blocked below 12/20 mapped bones. It is a legitimate
  stopgap for frozen files, not a replacement for tracked-mocap retargets.
- The Blender 5.2 pipeline path (original blend -> check -> bake/export
  -> GLB) — matches our Pond method.
- The inventory + roster-truth JSON as the roster source of truth.
- The living-lobby left rail as the menu direction (it implements Jay's
  latest order verbatim).

**OPEN — Jay decides (do not take these alone):**
- **#49 pin adoption.** It would override local `AGENTS.md`/`SOUL.md`
  and constrain the favorites QA-guard approach. Accept deliberately or
  not at all.
- **#50: fix the body / revert the 21 GLBs / leave alone.** The
  disclosure fix is one paragraph in the PR body + carrying
  `previous_verdict` into `content/models.json`. The revert option
  means doing the 21 as proper Blender re-exports instead.
- **#48 vs #49 ordering.** #48 cannot merge as-is under #49 unless the
  Studio default gets a real clip or the breath fallback is removed.
- **Injected UAL idle vs our frozen-motion plan.** Our plan retargets
  REAL tracked mocap (top-15 clips) onto each frozen file's own rig.
  The UAL idle is a generic idle, not a substitute. If #50 merges, the
  plan's retargets replace the injected idle on those 21 files — decide
  the #50 question before those Blender runs begin, or the work
  duplicates.
- **Unreal 5.3 vs 5.8** for the Lyra lane, and where the Editor build
  happens (Jay's Windows machine vs a bigger build host).

## 4. What our staged work should do next (from Grok's work)
- Keep the frozen-motion plan (FROZEN-MOTION-PLAN.md): real tracked
  mocap retargets, own rigs, Blender 5.2 — it is the #49-sanctioned path
  and it supersedes the UAL idle where it lands.
- Use `measure_glb.py` verdicts (with caveats) as the gate for "has real
  motion" claims going forward; keep arm-angle probing for T-pose.
- Land our god-mode design doc (it is the source of truth for Jay's
  words; the branch's living lobby implements part of it, the doc
  records the rest + the open questions).
- Do NOT land a second copy of MASTER-OWED at a different path — the
  branch already carries it at `docs/MASTER-OWED.md`; one canonical
  ledger, not two (see the land log for the path decision).
