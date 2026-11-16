# GAP-FILL GAME CODE — report, 2026-11-04

Repo: mhvnsnt/physics-playground-pwa (PRIVATE). Base: main HEAD
`a7504c1`, cache v53, glass menus v6 over Live World v6. Prior reports
read first: `land-fold-work/REPORT.md` (Part 4), `merge-land-work/
REPORT.md`, `glass-rebase-100/REBASE-REPORT.md`. STAGED ONLY — nothing
pushed, nothing merged, nothing closed by this job. No verbatim
commercial-game code/models/art/audio/logos/dialogue copied in, no
leaked material. Patterns are rebuilt in our own code; open-licensed
bases are cited as patterns only, not pasted wholesale.

Stage: [stage/](sandbox://workspace/gap-fill-work/game-code/stage/) with
[stage/MANIFEST.md](sandbox://workspace/gap-fill-work/game-code/stage/MANIFEST.md)
(file list, change list, test result per file).

## Per-item verdicts

| Item | Verdict |
|---|---|
| 1. In-world neighbour switch | FIXED-STAGED (code-proven, NOT-PROVEN-LIVE) |
| 2. Building push-out | FIXED-STAGED (unit-proven, NOT-PROVEN-LIVE) |
| 3. True phone-sized proof | STAGED PROCEDURE ONLY (cannot run a live browser in this job) |
| 4. PR #41/#42/#43 reconciliation | STAGED RECONCILIATION (nothing merged; #42/#43 close-with-reason recommended) |
| 5. PR #19 vs #20 AGENTS.md pick | FIXED-STAGED (one reconciled AGENTS.md; conflicts flagged for Jay below) |

## 1. In-world neighbour switch — FIXED-STAGED, NOT-PROVEN-LIVE

Research (patterns, not copied code): GTA 5's character switch — a
labelled in-world selector, then a camera blend in the same world (the
"zoom out / pan / zoom in" switch, or a direct switch when characters
are close), with the world never reloading and the unselected
characters continuing their lives (sources:
https://www.gamepur.com/guides/how-to-switch-characters-in-gta-5,
https://beebom.com/gta-5-switch-characters/,
https://gta.fandom.com/wiki/Switch_Scenes). The v6 file already cited
the same pattern ("GTA camera bounce 900ms easeInOutCubic in the SAME
world") for `pickCharacter`, but never applied it to the switch.

Root cause found in the live v6 file (not a guess): `switchToCharacter`
already existed and `lab.js switchCharacter` already swaps the body in
the same scene — but (a) there was NO in-world control at all: the only
switch lived inside the Character Select window, labelled bare "Pick"
(the headed tester searched for a "Pick a neighbour in v6" control and
found none); (b) a 3D tap on a neighbour only poked them (and the
update loop only printed a "Near …" hint), so tapping changed Near
only, exactly as reported; (c) Relationships offered Talk/Poke only;
(d) a successful switch never moved the camera, so even a working
switch looked like nothing happened unless the tester read the HUD.

Staged fix (in `stage/lab/lab-menus-v6-world.js`, diff in stage):
- A labelled in-world switch bar over the world, `#v6SwitchBar`, always
  reading "Playing as … · Switch to …" with a button "Switch to
  <name>" (`#v6SwitchButton`) plus a "Character Select" button.
- Tap-to-select: a 3D tap still pokes (that pass is not regressed) but
  now also records `tappedNeighbour`, so the bar immediately offers
  "Switch to <that neighbour>". Chain a headed check can follow: tap
  neighbour → bar names them → tap Switch → body swaps.
- Character-card button relabelled "Switch to <name>"; Relationships
  cards gain "Switch to <name>" (Talk/Poke unchanged).
- `switchToCharacter` on success now also runs the existing 900 ms
  easeInOutCubic fly plan (`pickCharacter`), keeps player position and
  relationships untouched, and records `world.lastSwitch`
  (from/to/position/cameraBlendMs); a no-served-file result still
  leaves the body untouched and says so plainly.
- No `lab.js` change needed: its `switchCharacter` already does the
  served-file load + in-scene swap. Glass/D-pad/poke/save paths kept.

Tests run: `node --check` PASS; new `stage/tests/gap-fill.test.cjs`
20/20 PASS (mocked `PhysicsLab.switchCharacter` standing in for a
served GLB: tap-select → switch changes `selectedCharacter` to Qhala,
position preserved, fly plan 900 ms set, `lastSwitch` recorded,
relationships untouched, no-served-file leaves the player unchanged,
switch controls present in window data); existing
`lab/menus-v6.test.mjs` 67/67 PASS against the staged file.
NOT-PROVEN-LIVE: the real `lab.js` load path (served GLB → body swap)
and the bar's on-screen position still need the headed steps in §6
after this patch lands. Adri/Kiriko will still report no-served-file
until their GLBs land — that is honest, not a switch failure.

## 2. Building push-out — FIXED-STAGED, NOT-PROVEN-LIVE

Research: the standard pattern is depenetration by minimum
translation vector (MTV) — closest point on the static box, push along
that vector; if the centre is inside, push along the axis of least
penetration — as in Godot's `CharacterBody.move_and_slide()` (Jolt
solver, slide + depenetration) and classic AABB tutorials (sources:
https://gamedev-canon.alekseiprikhodko.com/m01-collision.html,
https://github.com/francisco-beltran-millalen/zelda-druid-godot/blob/HEAD/workflow/common-techniques/collision_resolution_physics_full.md).
The old v6 code already had a circle push-out, but it (a) could not
name a building, (b) did nothing when the player stood exactly on a
building centre (`d === 0` guard), and (c) was only ever demonstrated
as a world-edge clamp at X = −12.0 — which is not a building at all.

Staged fix (same staged v6 file): `BUILDINGS` AABBs matched to the
buildings' own main boxes in `buildTown` (House 1 and Cafe 3×3,
Concert Stage 5×3, Boxing Ring 4×4), player radius 0.35 (figure body
~0.34), `resolveBuildingCollision(x, z)` returning
`{x, z, pushed, building, buildingId, mtv}` with the centre-inside MTV
case handled, iterated against both the AABB and the kept circle
broad-phase so the final position is outside both. `movePlayer` now
returns `pushed`/`building`/`buildingId`/`mtv` and records
`world.lastPushOut`; a saved position inside a building is also pushed
out on load (via `movePlayer(0, 0)`). Tangential movement is kept, so
walking along a wall slides rather than sticking. This is push-out,
not a full NavMesh — that remains a later step, as the file already said.

Tests run (same runs as item 1): centre-inside each of the four
buildings pushes out with the building named —
House 1 (−8,−5) → (−10.20,−5.00), Cafe (8,−5) → (5.80,−5.00),
Concert Stage (0,10) → (0.00,7.40), Boxing Ring (0,−10) →
(−2.35,−10.00) — plus a walk-into-House-1 test ending outside it named,
and a free-space move untouched (20/20 total, 67/67 regression).
NOT-PROVEN-LIVE: no headed check has yet walked the staged patch into
a building and printed the building name on screen; that is step §6.

## 3. True phone-sized proof — STAGED PROCEDURE ONLY

Research: Playwright device emulation (viewport + `isMobile` +
`hasTouch` + device scale factor + user agent) is not the same as
resizing a desktop window, and a fresh browser context (no cookies,
storage, or previously registered service worker) is the repeatable
form of a cache clear (source:
https://playwright.dev/docs/api/class-testoptions). The repo's own
`e2e/smoke.mjs` already uses 390×844 with `isMobile: true, hasTouch:
true` — the v53 headed check simply did not use a phone viewport.

Staged: `stage/phone-proof/phone-proof.mjs` (syntax-checked, NOT run —
this job has no live browser) + `stage/phone-proof/
PHONE-PROOF-PROCEDURE.md`. Phone sizes: Pixel 7 (412×915), iPhone 14
(390×844), Galaxy S22 (360×740). The script checks the served `sw.js`
cache name FIRST (fresh context, no old worker), then the full
checklist (bright menu → glass over visible world → Lab auto-enters
v6 → Home/Pick/Fight/Studio/Close → Settings as glass panel → no STUB
SCENE, no pink Menus v3 button, no "Labs are still loading" front end
→ served models live, Adri/Kiriko honestly device-only until landed),
plus the new `#v6SwitchBar` check, and exits non-zero on any failure
with `phone-proof.json` + screenshots as the only evidence that counts.
The procedure also gives Jay's manual phone steps (fully close the
browser, clear site data if the old shell persists) and states plainly
that a phone screenshot alone cannot prove the service-worker version
— it must be paired with the sw.js check for the same deploy.

## 4. PR #41 / #42 / #43 — STAGED RECONCILIATION, NOTHING MERGED

Evidence (GitHub read API, main HEAD `a7504c1`): #41 head `060ebb06`
(5 files), #42 head `74195588` (14 files, base = #41 branch),
#43 head `6d8643d5` (13 files, base main `35cbabe1`). File-level diffs
were run for all five #41 files against main.

Reconciled version staged (text only, `stage/pr41-reconciled/`):
`ci.yml` (PR #41 verbatim — it only ADDS a `public-dist` job;
main's `test` + `e2e` jobs are byte-untouched by that diff, so no
v48–v53 regression in CI), `deploy.yml` (PR #41 verbatim — allowlist
build instead of rsync), `scripts/build-public-dist.sh` (PR #41
verbatim, new on main), `e2e/nav.mjs` + `e2e/smoke.mjs` (PR #41
verbatim — additive escape-hatch click on `#pl2-boot-app`, which still
exists in live `lab-mainmenu-v2.js`). Main's rsync already excluded
`.github`/`node_modules`/`e2e`/`tests`/`private/`/teardown paths, but
NOT `docs/`/`tools/`/`local/` — the allowlist closes that gap. Note:
the script's `lab/*.js` glob does not match `*.mjs`, so test files are
correctly not copied.

- SIZE WARNING (flagged, scope NOT changed silently): the allowlist
  copies `examples/` whole. The land-fold inventory counts 12 staged
  GLBs at ~510 MB not yet landed; once they land, the next Cloudflare
  deploy copies all of them. Accept that at merge time, or scope
  `examples/` deliberately as a separate reviewed change.
- #42/#43: recommend CLOSE WITH REASON (owner only — see §5a). Blind
  merge is rejected: both are v47 branches touching `lab.js`,
  `lab-mainmenu-v2.js`, `lab-menus-v6-world.js`, `index.html`, `sw.js`
  — all rewritten by v48–v53 (D-pad hold, 3D tap poke, 3-slot save,
  re-entry, glass entry, cache v53; staged v6 is 76,521 bytes vs
  #42's 62,156). Their still-valid ideas are already live on main
  (bright-menu entry, readiness-gated Play, held D-pad, camera modes,
  Lab registration retry, Library/Archive/About windows) except the
  mobile Playwright acceptance path, which is carried forward as the
  item-3 phone-proof script, and an architecture/coverage doc, which
  would be a new docs-only follow-up, not a reason to merge v47 code.
  Full per-idea table + suggested close text: `stage/pr41-reconciled/
  RECONCILIATION.md`.
- Before any merge: (a) Jay confirms the size warning; (b) parent
  re-runs both e2e files against a v53 build — at v53 the glass entry
  auto-enters v6, so the escape-hatch `:visible` wait may time out if
  the boot is already gone (flagged, not assumed passing); (c) CI must
  actually go green — #41's own body says it has not yet, and nothing
  here claims otherwise.

## 5. PR #19 vs #20 AGENTS.md — FIXED-STAGED, CONFLICTS FOR JAY

Both versions fetched at their branch heads (#20
`agents-md-anti-clobber-20261017`, 2,182 bytes; #19
`docs/no-data-loss-rules`, 518-byte pointer + 3,623-byte rules file +
997-byte guard workflow). Staged: one reconciled
`stage/pr19-20-reconciled/AGENTS.md` (PR #20's five anti-clobber laws
in full as §1; PR #19's eight no-data-loss rules as §2, full detail in
the staged `docs/NO-DATA-LOSS-RULES.md`; settled conflicts as §3) plus
the rules file and `.github/workflows/no-deletion-guard.yml` verbatim.
Also verified: this repo has NO `WORKLOG.md` on main, so the reconciled
file notes the first merge must create one rather than assuming it.

Genuine conflicts, by rule, with both wordings (Jay to confirm §3):
(a) Closing PRs — #19: "Never … close … another agent's branches,
PRs…"; #20: "A red, conflicting, or lossy PR stays open with a comment
naming the blocker." Settled: agents never close anyone else's PR;
only the owner may close a draft with a written reason (this is what
allows the #42/#43 recommendation — all authored by mhvnsnt).
(b) Clean status vs own the tree — #19: "Before stopping: `git status`
clean and `git log @{u}..` empty"; #20: "never `git add -A` … in a
working tree you did not fully populate yourself." Settled: the #20
check runs first, then the #19 push; clean status is never achieved
with `git add -A`.
(c) Catching up — #19: "Merge `origin/main` INTO the feature branch …
Never rebase"; #20: silent. Settled: #19 governs (merge, don't rebase).
(d) Merge gate — #20's gate (deletion list vs task) is a subset of
#19's (MERGEABLE CLEAN + green CI + empty D-filter or
`approved-deletion` label + gitleaks + build). Settled: the stricter
#19 gate governs.
(e) Form — #19's AGENTS.md was only a pointer, #20's was full text.
Settled: full text here, pointer kept as the §2 link. No intent lost.

## 6. What still needs a human (decisions / browser work only)

1. Jay: confirm the §5 conflict settlements (especially §3a, owner-only
   PR closes) and the §4 size warning.
2. Parent (browser job): land the staged v6 file (one cache bump, not
   stacked with the land-fold v54 bump blindly), then run the headed
   steps: (i) walk into House 1 / Cafe / Stage / Ring and screenshot
   the player outside with the building named (item 2); (ii) tap a
   neighbour in the world, screenshot the switch bar naming them, tap
   "Switch to …", screenshot the new player + "Now playing as …"
   (item 1, served model — Qhala first, since it is served); (iii)
   run `stage/phone-proof/phone-proof.mjs` at a phone viewport in a
   fresh context and keep `phone-proof.json` + screenshots (item 3).
3. Parent: re-run #41's e2e files against v53, get CI green on the
   reconciled set, then Jay posts the #42/#43 close reasons (item 4).
4. Nothing else needs Jay: no model, licence, or content decision is
   open in this stage. The running jobs (belly poke v3, Pond boots,
   all-models fix, 12-model push, 3-video Blender study) were not
   touched and are not blocked by this stage.

## Tests summary

- `node --check` staged v6 file: PASS. New gap-fill tests: 20/20 PASS.
  Existing v6 tests against staged file: 67/67 PASS.
- Phone-proof script + reconciled workflows: syntax/YAML checks PASS
  (`node --check`, `bash -n`, YAML jobs parsed); none of them were run
  against a live site, and none is claimed as live proof.
- NOT-PROVEN-LIVE (plainly): items 1–2 at the headed level, item 3 in
  full. Code-level proof is done; headed proof is the parent's next
  job, with the exact steps in §6.
