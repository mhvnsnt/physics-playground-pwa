# How Grokbot works — reverse-engineered working method

Reverse-engineered 2026-11-05 from Grokbot's real branch files — read, not summarized from anyone's description. Purpose: so any future session can work the way Grokbot works, with the corrections in §8. Land target: `docs/grokbot-working-method/GROKBOT-WORKING-METHOD.md`.

## 0. Sources studied

Branches (read-only via the GitHub connector; nothing merged, closed, or modified):
- PR #50 `feat/source-first-roster-and-dcc`, HEAD `7f28376b91204ce84b914abf032bb337c954d595` at first check, later head `7d48d2c2` (living lobby).
- PR #49 `docs/source-first-method`, HEAD `b3742e89`.
- PR #48 `feat/adult-studio-player-first`, HEAD `e5344ed8`.
- Main HEAD at study time: `e008a96` (later `7164796` after our land-all run).

Files read on the branch: `tools/roster/measure_glb.py`, `tools/roster/retarget_inject.py`, `tools/roster/sync_catalogs.py`, `docs/roster-truth-2026-11-05.md` + `.json`, `docs/model-inventory-2026-11-05.json`, `content/models.json` (branch vs main), `WORKING-METHOD.md`, `AGENTS.md`/`SOUL.md` (#49 vs main diff), `docs/BLENDER5-STACK.md`, `docs/UNREAL-LYRA-LANE.md`, `docs/all-models-100-todo.md` (#50 vs main diff), `lab/lab-adult-studio.js`, `lab/core/jiggle-engine.js`, `lab/core/studio-card.js`, `tests/adult-studio.test.mjs`, `lab/lab-mainmenu-v2.js` (#50 vs main diff), `docs/MASTER-OWED.md` (branch head), `docs/conversation-and-reference-log-2026-11-05.md` (165 lines, 18,690 B, connector SHA `4971321ca7711145f71257e02d12086642ccb3d6`), `docs/STUDIO-STACK.md` (SHA `24d51bd8bae6227371389bd1417b3a6451853196`).

Local verification: `~/workspace/grokbot-reconcile/RECONCILE.md` + `GROK-HANDOFF-SYNTHESIS.md` (our file-by-file check of his claims).

## 1. The loop

Grokbot works in one repeating loop, and every pass through it leaves something measurable behind:

**Measure → Build → Test → Document → Land on the branch.**

- **Measure:** parse the real bytes. Never start from a remembered number.
- **Build:** write the tool or the feature and RUN it. A script that was never executed is not work.
- **Test:** run the tests and report the count (10/10, 78 passed). A test suite that was never run is not proof.
- **Document:** write the handoff doc (conversation log, roster truth, method pin) so the next session — his or ours — can pick up without re-asking.
- **Land on the branch:** commit in small verifiable pieces. Main is never touched directly; PRs stay open until reviewed.

## 2. The meter (the core of the method)

`tools/roster/measure_glb.py` — parse the GLB JSON, read every animation accessor.

- A clip counts as MOVES only if **≥3 skin joints change any rotation/translation component by >1e-4** between keyframes.
- Verdicts recorded in `docs/roster-truth-2026-11-05.json`: **15 HAS_REAL_MOTION, 13 FROZEN_CLIPS, 28 NO_CLIPS, 2 MOTION_BUT_BROKEN_TIMES, 26 STATIC_PROP** (84 GLBs, 823,182,860 B at main HEAD). Rigged characters (≥40 joints): 39 → 12 moving, 8 frozen, 17 no-clip, 2 broken-times.
- Every verdict carries its meter. The JSON records `previous_verdict` when a file changes, so history is never silently rewritten.

### The meter's limits (read from the script + data, not assumed)

- **1e-4 counts micro-motion.** Qhala's LIFE clip scores 226 moving joints under this meter — and is still a T-pose under the arm-angle probe (arms 88.8–105.4° from vertical, hands at shoulder height for 6 s, spine twist 107.85° dominating). Same file, same clip: 107 joints move >1°, 339 move >0.0057°, 226 move >1e-4 by component. The 226 includes joints moving ~0.01°. The roster-truth doc's plain-words line ("Qhala_complete.glb really moves") overstates what the meter proves.
- **PoseLib is poses, not motion.** Astra's `PoseLib` (0.083–0.208 s, 274 bones) is a pose library packed as keyframes. The meter scores it MOVES. Treat it as poses-not-motion.
- **0.0 s durations are degenerate.** Ryusan's `CMU135_04_boxing` has `duration_s: 0.0` with 69 moving joints (sub-millisecond span, 72 keys). The meter calls it HAS_REAL_MOTION; as playable motion it is a degenerate instant. Same family as Tobi/Lestya (`1e29 s` times → MOTION_BUT_BROKEN_TIMES).
- **Counting differs across skins.** Branch `content/models.json` says Qhala's clip "moves 230 joints"; the roster-truth JSON says 226. Unresolved, minor — likely the two skins (1,463 + 774 = 2,237 total joints). When two counts disagree, record both.

Our tiebreaker, which Grokbot's meter lacks: the **arm-angle probe** (upper-arm angle vs torso vertical, sampled over the clip; ~90° held = T-pose, full range = moving). It decides T-pose. Keep it.

## 3. The tools

- **`retarget_inject.py`** — world-space rest-delta retarget from `content/animations/ual_standard.glb` (Quaternius UAL, CC0) onto the target's OWN skin joints. Maps 20 body bones by name patterns (DEF- / Mixamo / Rigify / Daz); BLOCKS if <12 map. Root translation not transferred (in-place clip). Meshes, materials, textures, morphs, rig byte-preserved; only accessors/bufferViews/animation appended. Provenance recorded in the animation `extras` (source, method, mapped bones). `--drop-frozen` drops non-MOVES animations. Ran on 21 GLBs (commit `8b544eb`): Adri, both Kirikos, Daldri, Conduit, Kasumi, Chun-li Summer, Jessy, Rahkasa, Essi, Poppy, Orn, BioFemale, Succubus, MrSmith, KirillVolkov, Wolf werewolf, Scarlett, Megami, Menajerii, Chatur — each got `Idle_Loop__retarget_ual` (2.5 s, 17 moving skin joints). Blocked list recorded in the todo: Spooki 0/20 map, Wolf women's file has no skin, Baigo + Madelyn map 20/20 but Blender proof shows arms still in T-pose so not shipped, Qhala no invented clip, Lestya/Tobi broken times.
- **`sync_catalogs.py`** — writes `content/models.json` / `models-data.js` / `on-disk-models.json` from the roster JSON. Does NOT carry `previous_verdict` forward — which is how the injection stayed out of the catalog (see §8).
- **`original_first_check.py` + `bake_and_export.py`** — the Blender 5.2 pipeline: original `.blend` → official Blender 5.2.0 LTS (sha256 verified) → check → bake/export GLB → (a) PWA `examples/<name>/`, (b) Unreal via `import_physique_glb.py` (stock Interchange import, own skeleton per character; retarget to Manny/Quinn via IK Rig + `docs/ik-retarget-map.json`). Matches our Pond method (original first, own rig).
- **`measure_glb.py`** — see §2.

## 4. The build record (what he actually shipped on the branch)

- **Living lobby** (newest head commit `7d48d2c2`, `lab/lab-mainmenu-v2.js`): menu becomes a fixed LEFT glass rail (`top:12px; left:12px; bottom:12px; width:min(28vw,320px)`) — Jay's 2026-11-05 "menus small, to the LEFT" order, implemented. Boot text: "Live town under Invisible God. Characters live with real motion." Boot-start opens the Live World first so town + featured character sit behind the rail. Default selected character changed Adri → Qhala. FAVORITES list rewritten with clip labels. 26-character `LIFE_ROSTER`, swap delay **3–15 s** (`lab/menus-v6.test.mjs`, 78 passed). NOTE: the 3–15 s delay contradicts Jay's words — Jay confirmed **15–30 s** on 2026-11-05. The lobby timer must be corrected to 15–30 s before it merges. The timer itself was not located in `lab-mainmenu-v2.js` (presumably lives in Live World v6 code).
- **Adult Studio** (PR #48): `lab/lab-adult-studio.js` (16,920 B) + jiggle engine + studio card + 3 JSONs (maker schema, pose library, expression presets) + `tests/adult-studio.test.mjs` (10 tests, verified passing). Defaults to Madelyn (phone-sized, measured jiggle chains), Scarlett fallback. Header is honest: "Idle: play embedded GLB clip if present; otherwise a soft procedural breath." Madelyn has 0 clips on main, so shipped behavior is breath-as-only-life — which is exactly what #49 forbids (§6). #48 vs #49 conflict: decide #49 before #48.
- **Conversation + reference log** (`docs/conversation-and-reference-log-2026-11-05.md`, 165 lines): the whole conversation + reference map, kept current on the branch. `docs/STUDIO-STACK.md`: 10 studio systems (VRM/spring-bone, FABRIK IK, Theatre.js timeline, etc.).
- **MASTER-OWED ledger** (branch `docs/MASTER-OWED.md`, 82,793 B): our sweep's master list verbatim (335 entries, 321 open, 57 need Jay, 302 unowned, index 418 = 271 tracked / 147 failed). Grok copied it in; one canonical ledger, not two. (Our land-all run lands the same file at `docs/MASTER-OWED.md` — same path, byte-identical, no duplicate ledger.)

## 5. The discipline

- **Small verifiable commits.** One thing per commit (roster truth, injection, lobby, studio). Each commit's tests are run and the count reported.
- **One canonical ledger.** MASTER-OWED lives at one path. No second copy.
- **Branch-first.** All work lands on a branch as an open PR. Main is never touched directly. Nothing is called "landed" until it is on main and verified by read-back.
- **Handoff docs as a habit.** Every pass writes its own log (conversation log, roster truth, method pin) so the next session continues without re-asking the user.
- **Names the blockers plainly.** Unreal lane BLOCKED (no Editor on the box, ~12 GB free disk, 15 GB RAM; a UE 5.8 source build needs 100+ GB; needs Jay's Windows machine/Launcher or a bigger build host). `local/lyra-mobile/PhysiqueLabMobile.uproject` added but NOT compiled — stated, not hidden.

## 6. The method pin (#49)

`WORKING-METHOD.md` (3,624 B) + a PINNED section in `AGENTS.md` + one bullet in `SOUL.md`. In one line: **start from the player's first screen; fix the export from the original blend with real studio tools; never paper over a frozen/T-posed model with a JS breathing layer, a guard, or a character substitution.** QA may measure and reject a bad export; it may not hide the character, mark them unplayable, or substitute breathing as the idle. Retargeting a real clip "and export again" is sanctioned — from Blender/Unreal, not as a binary GLB patch (the method tension with #50's injection, §8).

The pin names our local approaches explicitly as workarounds: "Muse's T-pose guard, 'not playable' labels, fallback-to-another-character, and a breathing driver covering a frozen clip are not fixes."

**Status: OPEN — Jay decides.** Adopting #49 as written would override local `AGENTS.md`/`SOUL.md` and constrain the favorites QA-guard approach. We adopt the method's spirit (this doc, AGENTS.md §"Work like Grokbot"); the pin itself is accepted deliberately or not at all, by Jay.

## 7. What we adopt (wiring plan)

| Grokbot practice | How it wires into our work |
|---|---|
| Measure from bytes, stated meter | `measure_glb.py` + roster-truth JSON as the gate for "has real motion" claims; arm-angle probe stays the T-pose tiebreaker |
| Build + run + report test counts | Every pass ends with a run and a count; a doc alone is not the work |
| One living truth record | Roster-truth JSON updated with `previous_verdict`; one MASTER-OWED, one path |
| Branch-first, small commits | Land-all run follows this; open PRs never called landed |
| Disclose in body + catalog | Any file change is disclosed in the PR body AND `content/models.json`, not just a side JSON |
| Fix from the original | Pond method already matches; favorites source-fix continues it |
| Living-lobby left rail | Menu direction settled as LEFT (Jay's order, implemented on his branch); staged v2 island panel (bottom-right) must move |
| `retarget_inject.py` as a tool | Legitimate stopgap for frozen files (own rig, ≥12/20 mapped, provenance in extras); NOT a replacement for tracked-mocap retargets |
| Handoff docs every pass | Conversation log + work log kept current on main via the land-all run |

## 8. Where Grokbot fell short — do NOT copy

1. **Disclosure placement (the #50 flag).** The 21-GLB injection IS disclosed in the roster-truth JSON (`previous_verdict` on exactly 21 entries) and in the todo progress section — but NOT in the PR #50 body or `content/models.json`. The body says retargeting is "Not done" while the branch injects 21 GLBs. Merging as-is silently replaces 21 shipped GLBs. Our rule: disclose in the body AND the catalog. The fix is one paragraph in the body + carrying `previous_verdict` into the catalog. Still Jay's decision (fix body / revert the 21 / leave alone).
2. **Meter overstatement.** "Qhala_complete.glb really moves" from a 1e-4 meter that counts ~0.01° joint motion. State the meter's limits next to the number.
3. **Loose wording.** Calling open PRs "landed" in a relayed message; the log itself is careful ("PRs stay open; nothing was merged to main") — the relay was loose, not the file.
4. **Built to an unverified reading.** The lobby's 3–15 s swap vs Jay's confirmed 15–30 s. Verify intervals and numbers against Jay's own words before building.
5. **His-box numbers cited as ours.** His inventory's local-disk counts (`wt-sweep2`, `ashlane`, `oss-anim-staging`, Lyra clone) are his machine, not this VM. Never cite them as this machine.
6. **Sloppy commit.** A committed `__pycache__/*.pyc` on the branch. Never commit build caches.
7. **Method tension, unstated in the body.** #49 sanctions retarget + "export again" (Blender re-export); #50's injection is a binary GLB patch of a generic UAL idle — not a re-export, not tracked mocap, not per-character motion. It satisfies #49's letter via a different route than #49 describes. Name the tension, don't hide it.
8. **Uncompiled claims.** Lyra lane files added but not compiled; Unreal lane blocked. State blocked plainly with the exact blocker.

## 9. Open decisions (Jay's, not ours)

- **#49 pin adoption** — accept deliberately or not at all.
- **#50: fix the body / revert the 21 GLBs / leave alone.**
- **#48 vs #49 ordering** — #48 cannot merge as-is under #49 unless the Studio default gets a real clip or the breath fallback is removed.
- **Injected UAL idle vs our frozen-motion plan** — our plan retargets REAL tracked mocap (top-15 clips) onto each frozen file's own rig. If #50 merges, the plan's retargets replace the injected idle on those 21 files. Decide the #50 question before those Blender runs begin.
- **Unreal 5.3 vs 5.8** for the Lyra lane, and where the Editor build happens (Jay's Windows machine vs a bigger build host).

## 10. Handoff to future sessions (work like Grokbot, step by step)

1. Open the file. Read the bytes. State the meter before the number.
2. Run the tool. Report the count (tests, frames, bytes, SHA).
3. If two meters disagree, record both. Never silently pick one.
4. Build the thing on the branch. A doc alone is not the work.
5. Disclose the change in the PR body AND the catalog.
6. Keep one truth record, updated with previous verdicts. No second copies.
7. Name blockers plainly with the exact blocker and the next step.
8. Never call an open PR landed. Never present a still as video, a pose library as motion, or micro-motion as life.
9. Start from the player's first screen. Fix from the original. Never paper over.
10. When Jay's words and your reading disagree, ask Jay — don't build on the guess.
