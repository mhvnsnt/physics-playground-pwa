# STAGE MANIFEST — gap-fill GAME CODE work, 2026-11-04

Repo: mhvnsnt/physics-playground-pwa (PRIVATE). Base: main HEAD
`a7504c1`, cache v53. STAGED ONLY — nothing pushed, nothing merged,
nothing closed by this job. Apply the v6 patch by replacing
`lab/lab-menus-v6-world.js` with the staged file (and bumping the sw
cache, as the land-fold v54 patch already does for its own change —
do NOT stack two cache bumps blindly; the parent picks one next
version). No other repo file is touched by this stage.

## Files

| Staged file | Repo path on landing | What changed | Test result |
|---|---|---|---|
| `lab/lab-menus-v6-world.js` (SHA-256 `698bb423e6b122c6ea6e1b4547fcb0b988a4cd32bd415e445358803b009441a4`) | `lab/lab-menus-v6-world.js` | Item 1: in-world switch bar `#v6SwitchBar` + `#v6SwitchLabel`/`#v6SwitchButton` ("Playing as … · Switch to …"), 3D tap records `tappedNeighbour`, character-card button relabelled "Switch to <name>", Relationships cards gain "Switch to <name>", `switchToCharacter` now runs the 900 ms easeInOutCubic camera blend (`pickCharacter` fly plan) and records `world.lastSwitch`, exports `nearestNeighbour`/`switchTargetName`/`currentPlayerName`. Item 2: `BUILDINGS` AABBs (House 1, Cafe, Concert Stage, Boxing Ring, from buildTown geometry), `PLAYER_RADIUS` 0.35, `resolveBuildingCollision` (MTV push-out, centre-inside case handled), `movePlayer` returns `pushed`/`building`/`buildingId`/`mtv` and records `world.lastPushOut`. No change to glass/D-pad/poke/save behaviour (all existing paths kept). | `node --check` PASS; new `tests/gap-fill.test.cjs` 20/20 PASS; existing `lab/menus-v6.test.mjs` 67/67 PASS against the staged file |
| `lab/lab-menus-v6-world.diff` | — (review aid only, do not land) | Unified diff live v53 → staged file: 171 added lines, 14 removed | — |
| `tests/gap-fill.test.cjs` | — (test only, do not land in `lab/`) | Node tests for items 1–2 (mocked `PhysicsLab.switchCharacter`; real lab.js load path is NOT mocked away in the headed steps) | 20/20 PASS (run: `node stage/tests/gap-fill.test.cjs`) |
| `phone-proof/phone-proof.mjs` | — (parent headed job only) | Item 3: fresh-context Playwright phone proof (Pixel 7 / iPhone 14 / Galaxy S22), sw.js cache-name check first, full checklist, JSON + screenshots, non-zero exit on any fail | `node --check` PASS; NOT RUN (no live browser in this job) |
| `phone-proof/PHONE-PROOF-PROCEDURE.md` | — (procedure only) | Item 3: automated + Jay's-phone manual procedures, viewport sizes, cache-clear steps, what counts as proof | — |
| `pr41-reconciled/.github/workflows/ci.yml` | `.github/workflows/ci.yml` | Item 4: PR #41's CI file verbatim (adds `public-dist` job; `test` + `e2e` untouched) | YAML parses; jobs `public-dist, test, e2e`; CI itself NOT run — PR #41 body says CI has not passed |
| `pr41-reconciled/.github/workflows/deploy.yml` | `.github/workflows/deploy.yml` | Item 4: PR #41's deploy file verbatim (allowlist build instead of rsync) | YAML parses; job `deploy` |
| `pr41-reconciled/scripts/build-public-dist.sh` | `scripts/build-public-dist.sh` | Item 4: PR #41's allowlist script verbatim (new file on main) | `bash -n` PASS |
| `pr41-reconciled/e2e/nav.mjs`, `pr41-reconciled/e2e/smoke.mjs` | `e2e/nav.mjs`, `e2e/smoke.mjs` | Item 4: PR #41's e2e files verbatim (additive escape-hatch step) | NOT RUN — re-run against v53 required (escape-hatch race, see RECONCILIATION.md) |
| `pr41-reconciled/RECONCILIATION.md` | — (note only) | Item 4: file-level reconciliation + #42/#43 close-with-reason recommendation + size warning | — |
| `pr19-20-reconciled/AGENTS.md` | `AGENTS.md` | Item 5: one reconciled AGENTS.md (PR #20 laws in full §1 + PR #19 rules §2 + settled conflicts §3) | Text only; no test applies |
| `pr19-20-reconciled/docs/NO-DATA-LOSS-RULES.md` | `docs/NO-DATA-LOSS-RULES.md` | Item 5: PR #19's rules file verbatim (the §2 detail) | — |
| `pr19-20-reconciled/.github/workflows/no-deletion-guard.yml` | `.github/workflows/no-deletion-guard.yml` | Item 5: PR #19's deletion-guard workflow verbatim | YAML parses; job `guard` |

## Files deliberately NOT touched

Belly poke v3, Pond boots, all-models fix, 12-model git push,
3-video Blender study — none of their files were read for editing or
changed. `lab/lab.js`, `lab/lab-glass-entry.js`, `sw.js`,
`content/models.json` / `content/models-data.js` are unchanged in this
stage (the v6 patch needs no lab.js change: `lab.js switchCharacter`
already loads a served file and swaps the body in the same scene).
